import os, json, time, urllib.parse, urllib.request
from collections import defaultdict

KEY = os.environ["DATA_GO_KR_SERVICE_KEY"]
BASE = "https://apis.data.go.kr/1230000/ao/HrcspSsstndrdInfoService/"


def page_call(op, p, page, nrows=999):
    q = dict(p); q.update({"serviceKey": KEY, "type": "json", "pageNo": str(page), "numOfRows": str(nrows)})
    url = BASE + op + "?" + urllib.parse.urlencode(q, safe="")
    for a in range(3):
        try:
            j = json.loads(urllib.request.urlopen(url, timeout=40).read().decode("utf-8", "replace"))
            b = j["response"]["body"]; it = b.get("items") or []
            if isinstance(it, dict): it = it.get("item", [])
            if isinstance(it, dict): it = [it]
            return it, int(b.get("totalCount", 0) or 0)
        except Exception:
            time.sleep(1.5)
    return [], 0


rows = []; page = 1; tot = 0
while page <= 25:
    it, t = page_call("getPublicPrcureThngInfoServc", {"inqryDiv": "1", "inqryBgnDt": "202611010000", "inqryEndDt": "202612301600"}, page)
    tot = t
    if not it: break
    rows.extend(it)
    if len(rows) >= tot: break
    page += 1
print("fetched", len(rows), "/", tot)
m = {}
for r in rows: m[r.get("bfSpecRgstNo")] = r
json.dump(m, open("tmp/psinfo_map_20261230_1600.json", "w"), ensure_ascii=False)

specs = ["R26BD00320450", "R26BD00319251", "R26BD00320072", "R26BD00319789", "R26BD00320565", "R26BD00320607",
         "R26BD00312065", "R26BD00320294", "R26BD00320317", "R26BD00320446", "R26BD00320793", "R26BD00313801",
         "R26BD00317136", "R26BD00318003", "R26BD00319968", "R26BD00319899", "R26BD00319660", "R26BD00319498"]
print("=== info ===")
for s in specs:
    r = m.get(s)
    if not r: print(s, "- not in map"); continue
    print(s, "|", (r.get("prdctClsfcNoNm") or "")[:55], "|", r.get("orderInsttNm"), "|", r.get("asignBdgtAmt"), "|의견", r.get("opninRgstClseDt"), "|bidList:", r.get("bidNtceNoList"), "|공고번호", r.get("bidNtceNo"), "|전환", r.get("bidNtceDt"), "|", r.get("rgstDt"))

# 의견 전체 (11-20~12-30)
orows = []; page = 1
while page <= 12:
    it, t = page_call("getPublicPrcureThngOpinionInfoServc", {"inqryDiv": "1", "inqryBgnDt": "202611200000", "inqryEndDt": "202612301600"}, page)
    if page == 1: print("opinion total", t)
    if not it: break
    orows.extend(it)
    if len(orows) >= t: break
    page += 1
print("opinions fetched", len(orows))
json.dump(orows, open("tmp/ps_opi_all_20261230_1600.json", "w"), ensure_ascii=False)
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
