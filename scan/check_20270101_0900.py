#!/usr/bin/env python3
"""OpenAPI 5종 대조 — 2027-01-01 09:00 회차 (12-31 16:00 ~ 01-01 09:00)."""
import os, sys, json, time, urllib.parse, urllib.request, pathlib
from concurrent.futures import ThreadPoolExecutor
from collections import Counter, defaultdict

KEY = os.environ.get("DATA_GO_KR_SERVICE_KEY", "")
BASE = "https://apis.data.go.kr/1230000"
TMP = pathlib.Path(__file__).parent / "tmp"
TMP.mkdir(exist_ok=True)
BGN, END = "202612311600", "202701010900"
TAG = "20270101_0900"


def call(path, params, nrows=200, maxpage=60):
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
        b = j["response"]["body"]; hdr = j["response"].get("header", {})
        if hdr.get("resultCode") != "00":
            print("  hdr", hdr); break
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


def save(name, obj):
    json.dump(obj, open(TMP / name, "w"), ensure_ascii=False)


KW14 = ["토지적성평가", "재해취약성", "연속도면", "용도지역지구", "자율주행", "정밀지도", "공원관리", "공원녹지",
        "도보뷰", "도보네트워크", "도로대장", "GIS DB", "공간정보", "라이다"]
KW_LOOSE = ["토지적성", "재해취약", "연속도면", "용도지역", "자율주행", "정밀지도", "공원관리", "공원녹지", "도보뷰",
            "도보네트워크", "도로대장", "GIS", "공간정보", "라이다"]
EXTRA = ["KLIP", "국토이용정보", "지하시설물", "디지털트윈", "디지털 트윈", "바른땅", "오픈플랫폼", "부동산종합공부",
         "지적", "측량", "수치지도", "드론", "항공", "3차원", "강릉", "스마트", "지도"]

# A. 변경공고 이력 (ChgHstry)
chg = {}
for k, op in (("servc", "/ad/BidPublicInfoService02/getBidPblancListInfoChgHstryServc02"),
              ("cnstwk", "/ad/BidPublicInfoService02/getBidPblancListInfoChgHstryCnstwk02"),
              ("thng", "/ad/BidPublicInfoService02/getBidPblancListInfoChgHstryThng02")):
    rows, tot = call(op, {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=100)
    chg[k] = rows
    print(f"[A] chg {k}: {len(rows)}/{tot}")
    for r in rows[:80]:
        print("   ", r.get("bidNtceNo"), r.get("bidNtceOrd"), r.get("bidNtceDt"), "|", (r.get("bidNtceNm") or "")[:60], "|", r.get("ntceInsttNm", "")[:20])
save(f"chg_{TAG}.json", chg)

# A2. 입찰공고 전수 스윕 (신규 게시분)
OPS = {
    "servc": "/ad/BidPublicInfoService02/getBidPblancListInfoServc02",
    "cnstwk": "/ad/BidPublicInfoService02/getBidPblancListInfoCnstwk02",
    "thng": "/ad/BidPublicInfoService02/getBidPblancListInfoThng02",
}
allrows = {}
grand = 0
for k, op in OPS.items():
    rows, tot = call(op, {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=200)
    allrows[k] = rows
    grand += len(rows)
    print(f"[A2] bid sweep {k}: {len(rows)}/{tot}")
save(f"sweep_raw_{TAG}.json", allrows)
print("   GRAND", grand)
seen = set()
for k, rows in allrows.items():
    for r in rows:
        t = r.get("bidNtceNm") or ""
        tt = t.replace(" ", "")
        hits = [x for x in KW14 if x.replace(" ", "") in tt]
        loose = [x for x in KW_LOOSE if x.replace(" ", "") in tt and x.replace(" ", "") not in [h.replace(" ", "") for h in hits]]
        ex = [x for x in EXTRA if x in t]
        if hits or loose or ex:
            key = (r.get("bidNtceNo"), r.get("bidNtceOrd"))
            if key in seen: continue
            seen.add(key)
            print(f"   HIT {k} {r.get('bidNtceNo')}-{r.get('bidNtceOrd')} | {r.get('bidNtceDt')} | {t[:70]} | {r.get('ntceInsttNm','')[:22]} | {r.get('bidClseDt','')} | {r.get('bidNtceSttNm','')} | hits={','.join(hits)} loose={','.join(loose)} extra={','.join(ex)}")

# B. 개찰결과 inqryDiv=4 — 추적 건
tracked = [
    ("R26BK01932490", "000", "servc"), ("R26BK01932433", "000", "servc"), ("R26BK01932427", "000", "servc"), ("R26BK01932423", "000", "servc"),
    ("R26BK01912691", "000", "servc"), ("R26BK01913897", "000", "servc"), ("R26BK01903193", "000", "servc"),
    ("R26BK01924067", "000", "servc"), ("R26BK01892776", "000", "servc"),  # 12-31 마감 2건
    ("R26BK01913641", "000", "servc"), ("R26BK01915000", "001", "servc"), ("R26BK01909453", "000", "servc"),
    ("R26BK01892011", "000", "servc"), ("R26BK01903193", "000", "servc"),
    ("R26BK01931242", "001", "servc"), ("R26BK01931247", "000", "servc"), ("R26BK01931178", "000", "servc"),
    ("R26BK01929240", "000", "servc"),
    ("R26BK01914889", "000", "servc"), ("R26BK01924812", "000", "servc"), ("R26BK01924812", "001", "servc"),
    ("R26BK01924941", "000", "servc"), ("R26BK01925774", "000", "servc"), ("R26BK01927063", "000", "servc"),
    ("R26BK01927212", "000", "servc"), ("R26BK01916582", "000", "servc"), ("R26BK01916582", "001", "servc"),
    ("R26BK01840743", "000", "servc"), ("R26BK01842043", "000", "servc"),
    ("R26BK01928571", "000", "servc"), ("R26BK01928023", "000", "servc"), ("R26BK01928279", "000", "servc"),
    ("R26BK01927519", "000", "servc"), ("R26BK01916830", "000", "servc"), ("R26BK01916790", "000", "servc"),
    ("R26BK01922379", "000", "servc"), ("R26BK01921344", "000", "servc"), ("R26BK01924576", "000", "servc"),
    ("R26BK01908863", "000", "servc"), ("R26BK01921120", "000", "servc"), ("R26BK01924110", "000", "servc"),
    ("R26BK01896358", "000", "servc"),
    ("R26BK01909456", "000", "servc"), ("R26BK01899593", "000", "servc"), ("R26BK01903722", "000", "servc"),
    ("R26BK01903775", "000", "servc"), ("R26BK01915297", "000", "servc"),
    ("R26BK01870920", "000", "servc"), ("R26BK01888919", "000", "servc"), ("R26BK01876197", "000", "servc"),
    ("R26BK01926357", "000", "thng"),
    ("R26BK01924067", "000", "servc"), ("R26BK01892776", "000", "servc"),
    ("R26BK01930170", "000", "servc"), ("R26BK01929240", "000", "servc"),
    ("R26BK01931251", "000", "servc"), ("R26BK01908817", "000", "cnstwk"), ("R26BK01908817", "001", "cnstwk"),
    ("R26BK01920841", "000", "servc"), ("R26BK01920841", "001", "servc"),
]
OP = {"servc": "/as/ScsbidInfoService/getOpengResultListInfoServc",
      "thng": "/as/ScsbidInfoService/getOpengResultListInfoThng",
      "cnstwk": "/as/ScsbidInfoService/getOpengResultListInfoCnstwk"}
opg = {}
for no, ord_, k in tracked:
    rows, tot = call(OP[k], {"inqryDiv": "4", "bidNtceNo": no, "bidNtceOrd": ord_}, nrows=50, maxpage=3)
    opg[f"{k}:{no}-{ord_}"] = rows
    if rows:
        for r in rows[:4]:
            print(f"[B] {no}-{ord_} ({k}) | {r.get('progrsDivCdNm')} | {r.get('opengRsltNtcCntnts')} | 참가 {r.get('prtcptCnum')} | {str(r.get('opengCorpInfo'))[:160]} | {(r.get('bidNtceNm') or '')[:40]} | {r.get('inptDt')}")
    else:
        print(f"[B] {no}-{ord_} ({k}) — 없음")
save(f"openg_tracked_{TAG}.json", opg)

# C. 개찰일시 스윕 (개찰일 12-30 16:00 ~ 12-31 09:00)
for k in ("servc", "thng"):
    rows, tot = big_call(OP[k], {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END})
    print(f"[C] openg sweep {k}: {len(rows)}/{tot}")
    save(f"openg_sweep_{k}_{TAG}.json", rows)
    hits = [r for r in rows if any(s in (r.get("bidNtceNm") or "") for s in ("공간정보", "토지적성", "토지", "도로대장", "도시계획", "GIS", "공원관리", "공원녹지", "자율주행", "측량", "지도", "지적", "드론", "위성", "항공", "플랫폼", "디지털", "스마트", "재난", "교통", "연속도면", "용도지역", "정밀지도", "도보", "라이다", "KLIP"))]
    for r in hits[:150]:
        print("   C-hit", k, r.get("bidNtceNo"), r.get("bidNtceOrd"), r.get("bidNtceDt"), "|", (r.get("bidNtceNm") or "")[:60], "|", r.get("progrsDivCdNm"), r.get("opengRsltNtcCntnts"), r.get("prtcptCnum"), r.get("opengCorpInfo"), r.get("inptDt"))

# D. 계약정보 스윕
allc = {}
KW = ("공간정보", "토지적성", "도로대장", "GIS", "공원관리", "공원녹지", "자율주행", "측량", "지적", "드론", "항공",
      "플랫폼", "디지털", "스마트", "지도", "KLIP", "지하시설물", "재난", "국토이용정보", "부동산종합공부", "위성", "라이다")
for k, op in (("servc", "/ao/CntrctInfoService/getCntrctInfoListServc"),
              ("thng", "/ao/CntrctInfoService/getCntrctInfoListThng"),
              ("cnstwk", "/ao/CntrctInfoService/getCntrctInfoListCnstwk")):
    rows, tot = big_call(op, {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END})
    allc[k] = rows
    print(f"[D] cntrct sweep {k}: {len(rows)}/{tot}")
    save(f"cntrct_sweep_{k}_{TAG}.json", rows)
    dhit = [r for r in rows if any(s in (r.get("cntrctNm") or "") for s in KW)]
    seenk = set()
    for r in dhit:
        key = (r.get("bidNtceNo"), r.get("cntrctNo"), r.get("cntrctNm"))
        if key in seenk: continue
        seenk.add(key)
        print("   D-hit", k, "|", r.get("bidNtceNo"), "|", (r.get("cntrctNm") or "")[:60], "|", r.get("cntrctrCorpNm"), "|", r.get("cntrctAmt"), "|", r.get("cntrctDt") or r.get("regDt"), "|", r.get("cntrctNo"), "|", r.get("cntrctDivNm") or r.get("cntrctCnclsMthdNm"))

# E. 계약과정통합공개 — 추적 건
pr = {}
tnos = ["R26BK01885777", "R26BK01924812", "R26BK01924941", "R26BK01925774", "R26BK01927063", "R26BK01927212",
        "R26BK01916582", "R26BK01928571", "R26BK01928023", "R26BK01928279", "R26BK01927519", "R26BK01916830",
        "R26BK01916790", "R26BK01922379", "R26BK01921344", "R26BK01924576", "R26BK01908863", "R26BK01921120",
        "R26BK01924110", "R26BK01924067", "R26BK01892776", "R26BK01914889", "R26BK01913641", "R26BK01915000",
        "R26BK01909453", "R26BK01892011", "R26BK01903193", "R26BK01931242", "R26BK01931247", "R26BK01931178",
        "R26BK01929240", "R26BK01926357", "R26BK01909456", "R26BK01899593", "R26BK01903722", "R26BK01903775",
        "R26BK01915297"]
for no in dict.fromkeys(tnos):
    rows, tot = call("/ao/CntrctProcssIntgOpenService/getCntrctProcssIntgOpenServc", {"inqryDiv": "1", "bidNtceNo": no}, nrows=50, maxpage=2)
    pr[no] = rows
    if rows:
        for r in rows[:3]:
            print(f"[E] {no} | {r.get('cntrctNo')} | {r.get('cntrctrCorpNm')} | {r.get('cntrctAmt')} | {r.get('cntrctDt') or r.get('regDt')} | ord {r.get('bidNtceOrd')}")
save(f"procss_tracked_{TAG}.json", pr)

# F. 신규 사전규격
rows, tot = call("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngInfoServc",
                 {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=200)
print(f"[F] ps info new: {len(rows)}/{tot}")
save(f"ps_new_{TAG}.json", rows)
KWP = ("토지적성", "재해취약", "연속도면", "용도지역", "용도지구", "자율주행", "정밀지도", "공원관리", "공원녹지", "도보",
       "도로대장", "GIS", "공간정보", "라이다", "KLIP", "국토이용정보", "지하시설물", "디지털트윈", "디지털 트윈",
       "ISP", "재난안전", "항공사진", "항공삼각", "부동산종합공부", "측량", "지적", "드론", "위성", "3차원", "강릉")
for r in rows:
    t = (r.get("prdctClsfcNoNm") or "")
    if any(s in t for s in KWP):
        print("   F-hit", r.get("bfSpecRgstNo"), "|", t[:80], "|", r.get("orderInsttNm"), "|", r.get("asignBdgtAmt"), "|", r.get("opninRgstClseDt"), "|", r.get("bidNtceNoList"), "|", r.get("rgstDt"))

# G. 사전규격 의견 스윕
rows, tot = call("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngOpinionInfoServc",
                 {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=500)
print(f"[G] ps opinion: {len(rows)}/{tot}")
save(f"ps_opinion_{TAG}.json", rows)
cc = Counter(r.get("bfSpecRgstNo") for r in rows)
print("   opinion specs:", dict(cc))
for r in rows[:120]:
    print("    ", r.get("bfSpecRgstNo"), r.get("opninNo"), r.get("rplyNo"), r.get("mkngCorpNm"), "|", (r.get("opninTitl") or "")[:50], "|", r.get("inptDt"))

# H. 추적 사전규격 전수 맵 + 의견 전체
rows = []; page = 1; tot = 0
while page <= 30:
    it = call_page("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngInfoServc",
                   {"inqryDiv": "1", "inqryBgnDt": "202611010000", "inqryEndDt": "202701010900"}, page)
    if not it: break
    rows.extend(it)
    if page == 1:
        tot = total_of("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngInfoServc",
                       {"inqryDiv": "1", "inqryBgnDt": "202611010000", "inqryEndDt": "202701010900"})
    if len(rows) >= tot: break
    page += 1
print(f"[H] ps map fetched {len(rows)}/{tot}")
m = {r.get("bfSpecRgstNo"): r for r in rows}
save(f"psinfo_map_{TAG}.json", m)
specs = ["R26BD00320450", "R26BD00319251", "R26BD00320072", "R26BD00319789", "R26BD00320565", "R26BD00320607",
         "R26BD00312065", "R26BD00320294", "R26BD00320317", "R26BD00320446", "R26BD00320793", "R26BD00313801",
         "R26BD00317136", "R26BD00318003", "R26BD00319968", "R26BD00319899", "R26BD00319660", "R26BD00319498",
         "R26BD00321054", "R26BD00321140", "R26BD00321357", "R26BD00321358", "R26BD00321298", "R26BD00321257"]
print("=== info ===")
for s in specs:
    r = m.get(s)
    if not r: print(s, "- not in map"); continue
    print(s, "|", (r.get("prdctClsfcNoNm") or "")[:55], "|", r.get("orderInsttNm"), "|", r.get("asignBdgtAmt"), "|의견", r.get("opninRgstClseDt"), "|bidList:", r.get("bidNtceNoList"), "|공고번호", r.get("bidNtceNo"), "|공고일", r.get("bidNtceDt"), "|", r.get("rgstDt"))

orows = []; page = 1
while page <= 15:
    it = call_page("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngOpinionInfoServc",
                   {"inqryDiv": "1", "inqryBgnDt": "202611200000", "inqryEndDt": "202701010900"}, page)
    if not it: break
    orows.extend(it)
    if page == 1:
        otot = total_of("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngOpinionInfoServc",
                        {"inqryDiv": "1", "inqryBgnDt": "202611200000", "inqryEndDt": "202701010900"})
        print("opinion total", otot)
    if len(orows) >= otot: break
    page += 1
print("opinions fetched", len(orows))
save(f"ps_opi_all_{TAG}.json", orows)
by = defaultdict(list)
for r in orows: by[r.get("bfSpecRgstNo")].append(r)
print("=== opinions per spec ===")
for s in specs:
    rs = by.get(s, [])
    rply = [r for r in rs if str(r.get("rplyNo", "0")) not in ("0", "", "None")]
    info = m.get(s, {})
    print(s, "|", (info.get("prdctClsfcNoNm") or "?")[:45], "| 의견", len(rs), "답변", len(rply))
    for r in rs:
        print("    ", r.get("opninNo"), r.get("rplyNo"), r.get("mkngCorpNm"), "|", (r.get("opninTitl") or "")[:50], "|", r.get("inptDt"))
