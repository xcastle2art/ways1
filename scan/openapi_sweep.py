#!/usr/bin/env python3
"""OpenAPI 전수 스윕 — 지정 기간(공고일시) 게시분 전체를 받아 관련어 필터로 대조."""
import os, sys, json, time, urllib.parse, urllib.request

KEY = os.environ.get("DATA_GO_KR_SERVICE_KEY", "")
BASE = "https://apis.data.go.kr/1230000"
OPS = {
    "servc": "/ad/BidPublicInfoService02/getBidPblancListInfoServc02",
    "cnstwk": "/ad/BidPublicInfoService02/getBidPblancListInfoCnstwk02",
    "thng": "/ad/BidPublicInfoService02/getBidPblancListInfoThng02",
}

TERMS = ["토지적성", "재해취약", "재해최약", "연속도면", "용도지역", "자율주행", "정밀지도", "공원", "도보",
         "도로대장", "GIS", "공간정보", "라이다", "지적", "KLIP", "디지털트윈", "지리정보", "측량", "지도",
         "항공", "드론", "3차원", "수치지도", "맵", "국토이용정보", "바른땅", "오픈플랫폼", "상수도", "지하시설물",
         "부동산종합공부", "강릉", "토지적성평가", "스마트", "플랫폼"]


def get(op_key, params):
    p = dict(params)
    p.update({"serviceKey": KEY, "type": "json", "numOfRows": "200"})
    url = BASE + OPS[op_key] + "?" + urllib.parse.urlencode(p, safe="")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=50) as r:
                j = json.loads(r.read().decode("utf-8", "replace"))
            return j
        except Exception as e:
            print("  retry", op_key, getattr(e, "code", type(e).__name__))
            time.sleep(2 + attempt * 3)
    return None


def items_of(j):
    if not j:
        return [], 0
    resp = j.get("response", {})
    hdr = resp.get("header", {})
    if hdr.get("resultCode") != "00":
        print("  hdr", hdr)
        return [], 0
    b = resp.get("body", {})
    it = b.get("items") or []
    if isinstance(it, dict):
        it = it.get("item", [])
    if isinstance(it, dict):
        it = [it]
    return it, int(b.get("totalCount", 0) or 0)


def sweep(op_key, bgn, end):
    out = []
    page = 1
    while True:
        j = get(op_key, {"inqryDiv": "1", "inqryBgnDt": bgn, "inqryEndDt": end, "pageNo": str(page)})
        it, total = items_of(j)
        if not it:
            break
        out.extend(it)
        if len(out) >= total:
            break
        page += 1
        if page > 40:
            break
    return out, total


def rel(title):
    t = (title or "").replace(" ", "")
    return [x for x in TERMS if x.replace(" ", "") in t]


if __name__ == "__main__":
    bgn, end = sys.argv[1], sys.argv[2]
    show_all = len(sys.argv) > 3 and sys.argv[3] == "all"
    grand = 0
    for opk in ("servc", "cnstwk", "thng"):
        rows, total = sweep(opk, bgn, end)
        grand += len(rows)
        print(f"## {opk}: fetched {len(rows)} / total {total}")
        for r in rows:
            t = r.get("bidNtceNm", "")
            hits = rel(t)
            if hits or show_all:
                print(f"{r.get('bidNtceNo')}-{r.get('bidNtceOrd')} | {r.get('bidNtceDt')} | {t[:70]} | {r.get('ntceInsttNm','')[:22]} | {r.get('bidClseDt','')} | hits={','.join(hits)}")
    print("GRAND", grand)
