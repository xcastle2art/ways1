#!/usr/bin/env python3
"""입찰공고 전수 스윕 (202612300900~202612301600) + 키워드/보완어 히트 + 상세 저장."""
import os, sys, json, time, urllib.parse, urllib.request, pathlib

KEY = os.environ.get("DATA_GO_KR_SERVICE_KEY", "")
BASE = "https://apis.data.go.kr/1230000"
TMP = pathlib.Path(__file__).parent / "tmp"
BGN, END = "202612300900", "202612301600"
OPS = {
    "servc": "/ad/BidPublicInfoService02/getBidPblancListInfoServc02",
    "cnstwk": "/ad/BidPublicInfoService02/getBidPblancListInfoCnstwk02",
    "thng": "/ad/BidPublicInfoService02/getBidPblancListInfoThng02",
}
KW14 = ["토지적성평가", "재해취약성", "연속도면", "용도지역지구", "자율주행", "정밀지도", "공원관리", "공원녹지",
        "도보뷰", "도보네트워크", "도로대장", "GIS DB", "공간정보", "라이다"]
KW_LOOSE = ["토지적성", "재해취약", "연속도면", "용도지역", "자율주행", "정밀지도", "공원관리", "공원녹지", "도보뷰",
            "도보네트워크", "도로대장", "GIS", "공간정보", "라이다"]
EXTRA = ["KLIP", "국토이용정보", "지하시설물", "디지털트윈", "디지털 트윈", "바른땅", "오픈플랫폼", "부동산종합공부",
         "지적", "측량", "수치지도", "드론", "항공", "3차원", "강릉", "지도", "공원", "스마트시티", "공간데이터"]


def get(op, params):
    p = dict(params)
    p.update({"serviceKey": KEY, "type": "json", "numOfRows": "200", "pageNo": str(params.get("pageNo", 1))})
    url = BASE + op + "?" + urllib.parse.urlencode(p, safe="")
    for a in range(4):
        try:
            j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace"))
            return j
        except Exception as e:
            print("  retry", op.split("/")[-1], getattr(e, "code", type(e).__name__))
            time.sleep(2 + a * 2)
    return None


def sweep(op, bgn, end):
    out, page, total = [], 1, 0
    while page <= 60:
        j = get(op, {"inqryDiv": "1", "inqryBgnDt": bgn, "inqryEndDt": end, "pageNo": page})
        if not j or "response" not in j:
            break
        b = j["response"]["body"]
        total = int(b.get("totalCount", 0) or 0)
        it = b.get("items") or []
        if isinstance(it, dict):
            it = it.get("item", [])
        if isinstance(it, dict):
            it = [it]
        if not it:
            break
        out.extend(it)
        if len(out) >= total:
            break
        page += 1
    return out, total


if __name__ == "__main__":
    allrows = {}
    grand = 0
    for k, op in OPS.items():
        rows, tot = sweep(op, BGN, END)
        allrows[k] = rows
        grand += len(rows)
        print(f"## {k}: fetched {len(rows)} / total {tot}")
    json.dump(allrows, open(TMP / "sweep_raw_20261230_1600.json", "w"), ensure_ascii=False)
    print("GRAND", grand)
    seen = set()
    for k, rows in allrows.items():
        for r in rows:
            t = r.get("bidNtceNm") or ""
            tt = t.replace(" ", "")
            hits = [x for x in KW14 if x.replace(" ", "") in tt] + [x for x in KW_LOOSE if x.replace(" ", "") in tt and x.replace(" ", "") not in [h.replace(" ", "") for h in KW14]]
            ex = [x for x in EXTRA if x in t]
            key = (r.get("bidNtceNo"), r.get("bidNtceOrd"))
            if hits or ex:
                if key in seen:
                    continue
                seen.add(key)
                print(f"{r.get('bidNtceNo')}-{r.get('bidNtceOrd')} | {r.get('bidNtceDt')} | {t[:75]} | {r.get('ntceInsttNm','')[:24]} | {r.get('bidClseDt','')} | {r.get('bidNtceSttNm','')} | hits={','.join(hits)} extra={','.join(ex)}")
