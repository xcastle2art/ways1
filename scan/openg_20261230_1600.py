#!/usr/bin/env python3
"""OpenAPI 낙찰정보 — 2026-12-30 16:00 회차 (12-30 09:00 ~ 12-30 16:00)."""
import os, json, time, urllib.parse, urllib.request, pathlib
from concurrent.futures import ThreadPoolExecutor

KEY = os.environ["DATA_GO_KR_SERVICE_KEY"]
BASE = "https://apis.data.go.kr/1230000"
TMP = pathlib.Path(__file__).parent / "tmp"
BGN, END = "202612300900", "202612301600"


def call(path, params, nrows=100, maxpage=70):
    out, total, page = [], 0, 1
    while page <= maxpage:
        p = dict(params)
        p.update({"serviceKey": KEY, "type": "json", "pageNo": str(page), "numOfRows": str(nrows)})
        url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
        j = None
        for a in range(4):
            try:
                j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace"))
                break
            except Exception as e:
                print("  retry", path.split("/")[-1], page, getattr(e, "code", type(e).__name__))
                time.sleep(2 + a * 2)
        if not j or "response" not in j:
            print("  bad", str(j)[:200]); break
        hdr = j["response"].get("header", {})
        if hdr.get("resultCode") != "00":
            print("  hdr", hdr); break
        b = j["response"]["body"]
        total = int(b.get("totalCount", 0) or 0)
        it = b.get("items") or []
        if isinstance(it, dict): it = it.get("item", [])
        if isinstance(it, dict): it = [it]
        if not it: break
        out.extend(it)
        if len(out) >= total: break
        page += 1
    return out, total


def total_of(path, params, nrows=1):
    p = dict(params); p.update({"serviceKey": KEY, "type": "json", "pageNo": "1", "numOfRows": str(nrows)})
    url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
    for a in range(4):
        try:
            j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace"))
            return int(j["response"]["body"].get("totalCount", 0) or 0)
        except Exception:
            time.sleep(2 + a * 2)
    return -1


def call_page(path, params, page, nrows=999):
    p = dict(params); p.update({"serviceKey": KEY, "type": "json", "pageNo": str(page), "numOfRows": str(nrows)})
    url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
    for a in range(4):
        try:
            j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace"))
            it = j["response"]["body"].get("items") or []
            if isinstance(it, dict): it = it.get("item", [])
            if isinstance(it, dict): it = [it]
            return it
        except Exception:
            time.sleep(2 + a * 2)
    return []


def big_call(path, params, nrows=999):
    tot = total_of(path, params)
    if tot <= 0: return [], tot
    pages = (tot + nrows - 1) // nrows
    out = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for it in ex.map(lambda pg: call_page(path, params, pg, nrows), range(1, pages + 1)):
            out.extend(it)
    return out, tot


# B. 개찰결과 inqryDiv=4 — 추적 건
tracked = [
    # 오늘(12-30) 마감 6건
    ("R26BK01914889", "000", "servc"), ("R26BK01923150", "000", "servc"), ("R26BK01923155", "000", "servc"),
    ("R26BK01922793", "000", "servc"), ("R26BK01919407", "000", "servc"), ("R26BK01928669", "000", "servc"),
    # 기존 미등록
    ("R26BK01913641", "000", "servc"), ("R26BK01915000", "001", "servc"), ("R26BK01909453", "000", "servc"),
    ("R26BK01892011", "000", "servc"), ("R26BK01903193", "000", "servc"),
    # 기타 추적
    ("R26BK01915297", "000", "servc"), ("R26BK01903722", "000", "servc"), ("R26BK01903775", "000", "servc"),
    ("R26BK01926691", "000", "servc"), ("R26BK01926700", "000", "servc"), ("R26BK01925534", "000", "servc"),
    ("R26BK01924596", "000", "servc"), ("R26BK01926357", "000", "thng"), ("R26BK01925445", "000", "servc"),
    ("R26BK01925219", "000", "servc"), ("R26BK01924783", "000", "servc"), ("R26BK01918849", "000", "servc"),
    ("R26BK01920769", "000", "servc"), ("R26BK01910058", "000", "servc"), ("R26BK01912691", "000", "servc"),
    ("R26BK01917909", "000", "servc"), ("R26BK01917874", "000", "servc"), ("R26BK01917790", "000", "servc"),
    ("R26BK01924812", "000", "servc"), ("R26BK01924812", "001", "servc"), ("R26BK01924941", "000", "servc"),
    ("R26BK01925774", "000", "servc"), ("R26BK01927063", "000", "servc"), ("R26BK01927212", "000", "servc"),
    ("R26BK01916582", "000", "servc"), ("R26BK01916582", "001", "servc"), ("R26BK01840743", "000", "servc"),
    ("R26BK01842043", "000", "servc"), ("R26BK01913897", "000", "servc"), ("R26BK01917934", "000", "servc"),
    ("R26BK01909456", "000", "servc"), ("R26BK01922244", "000", "servc"), ("R26BK01918268", "000", "servc"),
    ("R26BK01924298", "000", "servc"), ("R26BK01928571", "000", "servc"), ("R26BK01928023", "000", "servc"),
    ("R26BK01928279", "000", "servc"), ("R26BK01924067", "000", "servc"), ("R26BK01892776", "000", "servc"),
    ("R26BK01908817", "000", "cnstwk"), ("R26BK01908817", "001", "cnstwk"),
]
OP = {"servc": "/as/ScsbidInfoService/getOpengResultListInfoServc",
      "thng": "/as/ScsbidInfoService/getOpengResultListInfoThng",
      "cnstwk": "/as/ScsbidInfoService/getOpengResultListInfoCnstwk"}
opg = {}
for no, ord_, k in tracked:
    rows, tot = call(OP[k], {"inqryDiv": "4", "bidNtceNo": no, "bidNtceOrd": ord_}, nrows=50, maxpage=3)
    opg[f"{k}:{no}-{ord_}"] = rows
    if rows:
        for r in rows[:3]:
            print(f"[B] {no}-{ord_} ({k}) | {r.get('progrsDivCdNm')} | {r.get('opengRsltNtcCntnts')} | 참가 {r.get('prtcptCnum')} | {str(r.get('opengCorpInfo'))[:120]} | {(r.get('bidNtceNm') or '')[:40]} | {r.get('inptDt')}")
    else:
        print(f"[B] {no}-{ord_} ({k}) — 없음")
json.dump(opg, open(TMP / "openg_tracked_20261230_1600.json", "w"), ensure_ascii=False)

# C. 개찰일시 스윕
for k in ("servc", "thng"):
    rows, tot = big_call(OP[k], {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END})
    print(f"[C] openg sweep {k}: {len(rows)}/{tot}")
    json.dump(rows, open(TMP / f"openg_sweep_{k}_20261230_1600.json", "w"), ensure_ascii=False)
    hits = [r for r in rows if any(s in (r.get("bidNtceNm") or "") for s in ("공간정보", "토지적성", "토지", "도로대장", "도시계획", "GIS", "공원관리", "공원녹지", "자율주행", "측량", "지도", "지적", "드론", "위성", "항공", "플랫폼", "디지털", "스마트", "재난", "교통", "연속도면", "용도지역", "정밀지도", "도보", "라이다", "KLIP"))]
    for r in hits[:120]:
        print("   C-hit", k, r.get("bidNtceNo"), r.get("bidNtceOrd"), r.get("bidNtceDt"), "|", (r.get("bidNtceNm") or "")[:60], "|", r.get("progrsDivCdNm"), r.get("opengRsltNtcCntnts"), r.get("prtcptCnum"), r.get("opengCorpInfo"), r.get("inptDt"))
