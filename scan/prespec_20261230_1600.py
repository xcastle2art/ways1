#!/usr/bin/env python3
"""OpenAPI 사전규격 — 2026-12-30 16:00 회차."""
import os, json, time, urllib.parse, urllib.request, pathlib
from concurrent.futures import ThreadPoolExecutor

KEY = os.environ["DATA_GO_KR_SERVICE_KEY"]
BASE = "https://apis.data.go.kr/1230000"
TMP = pathlib.Path(__file__).parent / "tmp"
BGN, END = "202612300900", "202612301600"


def call(path, params, nrows=200, maxpage=30):
    out, total, page = [], 0, 1
    while page <= maxpage:
        p = dict(params); p.update({"serviceKey": KEY, "type": "json", "pageNo": str(page), "numOfRows": str(nrows)})
        url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
        j = None
        for a in range(4):
            try:
                j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace")); break
            except Exception:
                time.sleep(2 + a * 2)
        if not j or "response" not in j:
            print("  bad", str(j)[:200]); break
        hdr = j["response"].get("header", {})
        if hdr.get("resultCode") != "00":
            print("  hdr", hdr); break
        b = j["response"]["body"]; total = int(b.get("totalCount", 0) or 0)
        it = b.get("items") or []
        if isinstance(it, dict): it = it.get("item", [])
        if isinstance(it, dict): it = [it]
        if not it: break
        out.extend(it)
        if len(out) >= total: break
        page += 1
    return out, total


def pcall(path, params, nrows=999):
    tot = call(path, dict(params, **{"numOfRows": "1"}), nrows=1, maxpage=1)[1]
    if tot <= 0: return [], tot
    pages = (tot + nrows - 1) // nrows
    out = []
    def pg(p):
        return call(path, dict(params, pageNo=str(p)), nrows=nrows, maxpage=1)[0]
    with ThreadPoolExecutor(max_workers=6) as ex:
        for it in ex.map(pg, range(1, pages + 1)):
            out.extend(it)
    return out, tot


# F. 신규 사전규격 (공개일자 기준 구간)
rows, tot = call("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngInfoServc",
                 {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=200)
print(f"[F] ps info new {BGN}~{END}: {len(rows)}/{tot}")
json.dump(rows, open(TMP / "ps_new_20261230_1600.json", "w"), ensure_ascii=False)
KW = ("토지적성", "재해취약", "연속도면", "용도지역", "용도지구", "자율주행", "정밀지도", "공원관리", "공원녹지", "도보",
      "도로대장", "GIS", "공간정보", "라이다", "KLIP", "국토이용정보", "지하시설물", "디지털트윈", "디지털 트윈",
      "ISP", "재난안전", "항공사진", "항공삼각", "부동산종합공부", "측량", "지적", "드론", "위성", "3차원")
for r in rows:
    t = (r.get("prdctClsfcNoNm") or "")
    if any(s in t for s in KW):
        print("   F-hit", r.get("bfSpecRgstNo"), "|", t[:80], "|", r.get("orderInsttNm"), "|", r.get("asignBdgtAmt"), "|", r.get("opninRgstClseDt"), "|", r.get("bidNtceNoList"), "|", r.get("rgstDt"))

# G. 의견 스윕 (입력일 기준 구간)
rows, tot = call("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngOpinionInfoServc",
                 {"inqryDiv": "1", "inqryBgnDt": BGN, "inqryEndDt": END}, nrows=500)
print(f"[G] ps opinion {BGN}~{END}: {len(rows)}/{tot}")
json.dump(rows, open(TMP / "ps_opinion_20261230_1600.json", "w"), ensure_ascii=False)
from collections import Counter
cc = Counter(r.get("bfSpecRgstNo") for r in rows)
print("   opinion specs:", dict(cc))
for r in rows[:200]:
    print("    ", r.get("bfSpecRgstNo"), r.get("opninNo"), r.get("rplyNo"), r.get("mkngCorpNm"), "|", (r.get("opninTitl") or "")[:50], "|", r.get("inptDt"))

# H. 추적 사전규격 현황 맵 — 전체 사전규격 목록에서 12월 공개분을 받아 추적 목록 조회
specs = ["R26BD00320450", "R26BD00319251", "R26BD00320072", "R26BD00319789", "R26BD00320565", "R26BD00320607",
         "R26BD00312065", "R26BD00320294", "R26BD00320317", "R26BD00320446", "R26BD00320793", "R26BD00313801",
         "R26BD00317136", "R26BD00318003", "R26BD00319968", "R26BD00319899", "R26BD00319660", "R26BD00319498",
         "R26BD00319789"]
info = {}
for s in specs:
    rr, _ = call("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngInfoServc",
                 {"inqryDiv": "1", "inqryBgnDt": "202611010000", "inqryEndDt": "202612301600", "bfSpecRgstNo": s}, nrows=10, maxpage=1)
    if rr:
        r = rr[0]
        info[s] = r
        print(f"[H] {s} | {(r.get('prdctClsfcNoNm') or '')[:55]} | {r.get('orderInsttNm')} | {r.get('asignBdgtAmt')} | 의견마감 {r.get('opninRgstClseDt')} | bidList {r.get('bidNtceNoList')} | 공고 {r.get('bidNtceNo')} | 공고일 {r.get('bidNtceDt')} | rgst {r.get('rgstDt')}")
    else:
        print(f"[H] {s} — none")
json.dump(info, open(TMP / "ps_info_tracked_20261230_1600.json", "w"), ensure_ascii=False)

# 의견 현황 (추적)
print("[I] opinions per tracked spec")
for s in specs:
    rr, _ = call("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngOpinionInfoServc",
                 {"inqryDiv": "1", "inqryBgnDt": "202612010000", "inqryEndDt": "202612301600", "bfSpecRgstNo": s}, nrows=50, maxpage=2)
    rply = [r for r in rr if str(r.get("rplyNo", "0")) not in ("0", "", "None")]
    print(f"  {s} 의견 {len(rr)} 답변 {len(rply)}")
    for r in rr[:10]:
        print("     ", r.get("opninNo"), r.get("rplyNo"), r.get("mkngCorpNm"), "|", (r.get("opninTitl") or "")[:45], "|", r.get("inptDt"))
