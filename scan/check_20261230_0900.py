#!/usr/bin/env python3
"""OpenAPI 5종 대조 — 2026-12-30 09:00 회차 (12-29 16:00 ~ 12-30 09:00)."""
import os, sys, json, time, urllib.parse, urllib.request, pathlib
from concurrent.futures import ThreadPoolExecutor

KEY = os.environ.get("DATA_GO_KR_SERVICE_KEY", "")
BASE = "https://apis.data.go.kr/1230000"
TMP = pathlib.Path(__file__).parent / "tmp"
TMP.mkdir(exist_ok=True)
BGN, END = "202612291600", "202612300900"


def call(path, params, nrows=200, maxpage=60):
    out = []
    total = 0
    page = 1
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
            print("  bad", str(j)[:200])
            break
        b = j["response"]["body"]
        hdr = j["response"].get("header", {})
        if hdr.get("resultCode") != "00":
            print("  hdr", hdr)
            break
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


def total_of(path, params, nrows=1):
    p = dict(params)
    p.update({"serviceKey": KEY, "type": "json", "pageNo": "1", "numOfRows": str(nrows)})
    url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
    for a in range(4):
        try:
            j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace"))
            return int(j["response"]["body"].get("totalCount", 0) or 0)
        except Exception as e:
            time.sleep(2 + a * 2)
    return -1


def call_page(path, params, page, nrows=999):
    p = dict(params)
    p.update({"serviceKey": KEY, "type": "json", "pageNo": str(page), "numOfRows": str(nrows)})
    url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
    for a in range(4):
        try:
            j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace"))
            it = j["response"]["body"].get("items") or []
            if isinstance(it, dict):
                it = it.get("item", [])
            if isinstance(it, dict):
                it = [it]
            return it
        except Exception as e:
            time.sleep(2 + a * 2)
    return []


def big_call(path, params, nrows=999):
    tot = total_of(path, params)
    if tot <= 0:
        return [], tot
    pages = (tot + nrows - 1) // nrows
    out = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        for it in ex.map(lambda pg: call_page(path, params, pg, nrows), range(1, pages + 1)):
            out.extend(it)
    return out, tot


def save(name, obj):
    json.dump(obj, open(TMP / name, "w"), ensure_ascii=False)


KW14 = ["토지적성평가", "재해취약성", "연속도면", "용도지역지구", "자율주행", "정밀지도", "공원관리", "공원녹지",
        "도보뷰", "도보네트워크", "도로대장", "GIS DB", "공간정보", "라이다"]
KW_LOOSE = ["토지적성", "재해취약", "연속도면", "용도지역", "자율주행", "정밀지도", "공원관리", "공원녹지", "도보뷰",
            "도보네트워크", "도로대장", "GIS", "공간정보", "라이다"]
EXTRA = ["KLIP", "국토이용정보", "지하시설물", "디지털트윈", "디지털 트윈", "바른땅", "오픈플랫폼", "부동산종합공부",
         "지적", "측량", "수치지도", "드론", "항공", "3차원", "강릉", "토지적성평가", "스마트"]

# A. 변경공고 이력 (ChgHstry) — 12-28 16:00 ~ 12-29 16:00
chg = {}
for k, op in (("servc", "/ad/BidPublicInfoService02/getBidPblancListInfoChgHstryServc02"),
              ("cnstwk", "/ad/BidPublicInfoService02/getBidPblancListInfoChgHstryCnstwk02"),
              ("thng", "/ad/BidPublicInfoService02/getBidPblancListInfoChgHstryThng02")):
    rows, tot = call(op, {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=100)
    chg[k] = rows
    print(f"[A] chg {k}: {len(rows)}/{tot}")
    for r in rows[:60]:
        print("   ", r.get("bidNtceNo"), r.get("bidNtceOrd"), r.get("bidNtceDt"), "|", (r.get("bidNtceNm") or "")[:60], "|", r.get("ntceInsttNm", "")[:20])
save("chg_20261230_0900.json", chg)

# B. 개찰결과 inqryDiv=4 — 추적 건
tracked = [("R26BK01892011", "000"), ("R26BK01912691", "000"), ("R26BK01903193", "000"), ("R26BK01917909", "000"),
           ("R26BK01917874", "000"), ("R26BK01917790", "000"), ("R26BK01925219", "000"), ("R26BK01925445", "000"),
           ("R26BK01924783", "000"), ("R26BK01924812", "000"), ("R26BK01924812", "001"), ("R26BK01924941", "000"),
           ("R26BK01925774", "000"), ("R26BK01926691", "000"), ("R26BK01927063", "000"), ("R26BK01927212", "000"),
           ("R26BK01916582", "000"), ("R26BK01916582", "001"), ("R26BK01840743", "000"), ("R26BK01842043", "000"),
           ("R26BK01913897", "000"), ("R26BK01917934", "000"), ("R26BK01913641", "000"), ("R26BK01903722", "000"),
           ("R26BK01903775", "000"), ("R26BK01920769", "000"), ("R26BK01915000", "001"), ("R26BK01915297", "000"),
           ("R26BK01910058", "000"), ("R26BK01918849", "000"), ("R26BK01909453", "000"), ("R26BK01909456", "000"),
           ("R26BK01922244", "000"), ("R26BK01918268", "000"), ("R26BK01924298", "000")]
opg = {}
for no, ord_ in tracked:
    rows, tot = call("/as/ScsbidInfoService/getOpengResultListInfoServc",
                     {"inqryDiv": "4", "bidNtceNo": no, "bidNtceOrd": ord_}, nrows=50, maxpage=3)
    opg[f"{no}-{ord_}"] = rows
    print(f"[B] openg {no}-{ord_}: {len(rows)}/{tot}")
    for r in rows[:8]:
        print("    ", r.get("progrsDivCdNm"), "|", r.get("opengRsltNtcCntnts"), "|", r.get("prtcptCnum"), "|", r.get("opengCorpInfo"), "|", r.get("bidNtceNm", "")[:40], "|", r.get("inptDt"))
save("openg_tracked_20261230_0900.json", opg)

# C. 개찰일시 스윕 — 12-28 16:00 ~ 12-29 16:00
rows, tot = big_call("/as/ScsbidInfoService/getOpengResultListInfoServc",
                     {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END})
print(f"[C] openg sweep 12-28 16:00~12-29 16:00: {len(rows)}/{tot}")
save("openg_sweep_20261230_0900.json", rows)
hits = [r for r in rows if any(s in (r.get("bidNtceNm") or "") for s in ("공간정보", "토지적성", "토지", "도로대장", "도시계획", "GIS", "공원관리", "공원녹지", "자율주행", "측량", "지도", "지적", "드론", "위성", "항공", "플랫폼", "디지털", "스마트", "재난", "교통", "연속도면", "용도지역", "정밀지도", "도보", "라이다", "KLIP"))]
for r in hits[:80]:
    print("   C-hit", r.get("bidNtceNo"), r.get("bidNtceOrd"), r.get("bidNtceDt"), "|", (r.get("bidNtceNm") or "")[:60], "|", r.get("progrsDivCdNm"), r.get("opengRsltNtcCntnts"), r.get("prtcptCnum"), r.get("opengCorpInfo"), r.get("inptDt"))

# D. 계약정보 스윕 — 12-28 16:00 ~ 12-29 16:00
rows, tot = big_call("/ao/CntrctInfoService/getCntrctInfoListServc",
                     {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END})
print(f"[D] cntrct sweep 12-28 16:00~12-29 16:00: {len(rows)}/{tot}")
save("cntrct_sweep_20261230_0900.json", rows)
dhit = [r for r in rows if any(s in (r.get("cntrctNm") or "") for s in ("공간정보", "토지적성", "도로대장", "GIS", "공원관리", "공원녹지", "자율주행", "측량", "지적", "드론", "항공", "플랫폼", "디지털", "스마트", "지도", "KLIP", "지하시설물", "재난"))]
seenk = set()
for r in dhit[:120]:
    key = (r.get("bidNtceNo"), r.get("cntrctNo"))
    if key in seenk:
        continue
    seenk.add(key)
    print("   D-hit", r.get("bidNtceNo"), "|", (r.get("cntrctNm") or "")[:60], "|", r.get("cntrctrCorpNm"), "|", r.get("cntrctAmt"), "|", r.get("cntrctDt") or r.get("regDt"), "|", r.get("cntrctNo"))

# E. 계약과정통합공개 — 추적 건
pr = {}
for no in ("R26BK01885777", "R26BK01924812", "R26BK01903963", "R26BK01869019", "R26BK01899518",
           "R26BK01892011", "R26BK01900414", "R26BK01912691", "R26BK01923489", "R26BK01843660",
           "R26BK01924941", "R26BK01925445", "R26BK01924783", "R26BK01925774", "R26BK01925219",
           "R26BK01926691", "R26BK01927063", "R26BK01927212", "R26BK01916582", "R26BK01913641",
           "R26BK01903722", "R26BK01903775", "R26BK01920769", "R26BK01915000", "R26BK01915297", "R26BK01928571", "R26BK01926357", "R26BK01914889", "R26BK01923150", "R26BK01923155", "R26BK01922793", "R26BK01919407", "R26BK01928669"):
    rows, tot = call("/ao/CntrctProcssIntgOpenService/getCntrctProcssIntgOpenServc",
                     {"inqryDiv": "1", "bidNtceNo": no}, nrows=50, maxpage=2)
    pr[no] = rows
    print(f"[E] procss {no}: {len(rows)}")
    for r in rows[:4]:
        print("    ", r.get("cntrctNo"), r.get("cntrctrCorpNm"), r.get("cntrctAmt"), r.get("cntrctDt") or r.get("regDt"), r.get("bidNtceOrd"))
save("procss_tracked_20261230_0900.json", pr)

# F. 신규 사전규격 (12-28 16:00 ~ 12-29 16:00)
rows, tot = call("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngInfoServc",
                 {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=200)
print(f"[F] ps info new 12-28 16:00~12-29 16:00: {len(rows)}/{tot}")
save("ps_new_20261230_0900.json", rows)
for r in rows:
    t = r.get("prdctClsfcNoNm") or ""
    if any(s in t for s in KW14[:12] + ["GIS", "공간정보", "라이다", "KLIP", "국토이용정보", "지하시설물", "디지털", "스마트", "재난", "강릉", "토지적성"]):
        print("   F-hit", r.get("bfSpecRgstNo"), "|", t[:80], "|", r.get("orderInsttNm"), "|", r.get("asignBdgtAmt"), "|", r.get("opninRgstClseDt"), "|", r.get("bidNtceNoList"), "|", r.get("rgstDt"))

# G. 사전규격 의견 스윕 (12-28 16:00 ~ 12-29 16:00)
rows, tot = call("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngOpinionInfoServc",
                 {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=500)
print(f"[G] ps opinion 12-28 16:00~12-29 16:00: {len(rows)}/{tot}")
save("ps_opinion_20261230_0900.json", rows)
from collections import Counter
cc = Counter(r.get("bfSpecRgstNo") for r in rows)
print("   opinion specs:", dict(cc))
for r in rows[:120]:
    print("    ", r.get("bfSpecRgstNo"), r.get("opninNo"), r.get("rplyNo"), r.get("mkngCorpNm"), "|", (r.get("opninTitl") or "")[:40], "|", r.get("inptDt"))
