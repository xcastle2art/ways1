#!/usr/bin/env python3
"""OpenAPI 계약정보·계약과정통합공개 — 2026-12-30 16:00 회차 (12-30 09:00 ~ 12-30 16:00)."""
import os, json, time, urllib.parse, urllib.request, pathlib
from concurrent.futures import ThreadPoolExecutor

KEY = os.environ["DATA_GO_KR_SERVICE_KEY"]
BASE = "https://apis.data.go.kr/1230000"
TMP = pathlib.Path(__file__).parent / "tmp"
BGN, END = "202612300900", "202612301600"


def total_of(path, params, nrows=1):
    p = dict(params); p.update({"serviceKey": KEY, "type": "json", "pageNo": "1", "numOfRows": str(nrows)})
    url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
    for a in range(4):
        try:
            j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace"))
            hdr = j["response"].get("header", {})
            if hdr.get("resultCode") != "00":
                print("  hdr", path.split("/")[-1], hdr); return -1
            return int(j["response"]["body"].get("totalCount", 0) or 0)
        except Exception as e:
            print("  retry total", path.split("/")[-1], getattr(e, "code", type(e).__name__)); time.sleep(2 + a * 2)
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


def call(path, params, nrows=50, maxpage=3):
    out, total, page = [], 0, 1
    while page <= maxpage:
        p = dict(params); p.update({"serviceKey": KEY, "type": "json", "pageNo": str(page), "numOfRows": str(nrows)})
        url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
        j = None
        for a in range(4):
            try:
                j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace")); break
            except Exception:
                time.sleep(2)
        if not j or "response" not in j: break
        b = j["response"]["body"]; total = int(b.get("totalCount", 0) or 0)
        it = b.get("items") or []
        if isinstance(it, dict): it = it.get("item", [])
        if isinstance(it, dict): it = [it]
        if not it: break
        out.extend(it)
        if len(out) >= total: break
        page += 1
    return out, total


KW = ("공간정보", "토지적성", "도로대장", "GIS", "공원관리", "공원녹지", "자율주행", "측량", "지적", "드론", "항공",
      "플랫폼", "디지털", "스마트", "지도", "KLIP", "지하시설물", "재난", "국토이용정보", "부동산종합공부", "위성", "라이다")

# D. 계약정보 스윕
allc = {}
for k, op in (("servc", "/ao/CntrctInfoService/getCntrctInfoListServc"),
              ("thng", "/ao/CntrctInfoService/getCntrctInfoListThng"),
              ("cnstwk", "/ao/CntrctInfoService/getCntrctInfoListCnstwk")):
    rows, tot = big_call(op, {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END})
    allc[k] = rows
    print(f"[D] cntrct sweep {k}: {len(rows)}/{tot}")
    json.dump(rows, open(TMP / f"cntrct_sweep_{k}_20261230_1600.json", "w"), ensure_ascii=False)
    dhit = [r for r in rows if any(s in (r.get("cntrctNm") or "") for s in KW)]
    seenk = set()
    for r in dhit:
        key = (r.get("bidNtceNo"), r.get("cntrctNo"), r.get("cntrctNm"))
        if key in seenk: continue
        seenk.add(key)
        print("   D-hit", k, "|", r.get("bidNtceNo"), "|", (r.get("cntrctNm") or "")[:60], "|", r.get("cntrctrCorpNm"), "|", r.get("cntrctAmt"), "|", r.get("cntrctDt") or r.get("regDt"), "|", r.get("cntrctNo"), "|", r.get("cntrctDivNm") or r.get("cntrctCnclsMthdNm"))

# E. 계약과정통합공개 — 추적 건
pr = {}
tnos = ["R26BK01885777", "R26BK01924812", "R26BK01903963", "R26BK01869019", "R26BK01899518", "R26BK01892011",
        "R26BK01900414", "R26BK01912691", "R26BK01923489", "R26BK01843660", "R26BK01924941", "R26BK01925445",
        "R26BK01924783", "R26BK01925774", "R26BK01925219", "R26BK01926691", "R26BK01927063", "R26BK01927212",
        "R26BK01916582", "R26BK01913641", "R26BK01903722", "R26BK01903775", "R26BK01920769", "R26BK01915000",
        "R26BK01915297", "R26BK01928571", "R26BK01926357", "R26BK01914889", "R26BK01923150", "R26BK01923155",
        "R26BK01922793", "R26BK01919407", "R26BK01928669", "R26BK01923150", "R26BK01923155", "R26BK01922793"]
for no in dict.fromkeys(tnos):
    rows, tot = call("/ao/CntrctProcssIntgOpenService/getCntrctProcssIntgOpenServc", {"inqryDiv": "1", "bidNtceNo": no}, nrows=50, maxpage=2)
    pr[no] = rows
    if rows:
        for r in rows[:3]:
            print(f"[E] {no} | {r.get('cntrctNo')} | {r.get('cntrctrCorpNm')} | {r.get('cntrctAmt')} | {r.get('cntrctDt') or r.get('regDt')} | ord {r.get('bidNtceOrd')}")
json.dump(pr, open(TMP / "procss_tracked_20261230_1600.json", "w"), ensure_ascii=False)
