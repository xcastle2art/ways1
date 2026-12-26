#!/usr/bin/env python3
"""사전규격 OpenAPI 스윕 — 정보(등록일시 기준)와 의견(등록일시 기준)을 받아 저장."""
import os, sys, json, time, urllib.parse, urllib.request

KEY = os.environ.get("DATA_GO_KR_SERVICE_KEY", "")
BASE = "https://apis.data.go.kr/1230000/ao/HrcspSsstndrdInfoService/"


def sweep(op, bgn, end, nrows=500, maxpage=40):
    out = []
    page = 1
    total = 0
    while page <= maxpage:
        p = {"serviceKey": KEY, "type": "json", "pageNo": str(page), "numOfRows": str(nrows),
             "inqryDiv": "1", "inqryBgnDt": bgn, "inqryEndDt": end}
        url = BASE + op + "?" + urllib.parse.urlencode(p, safe="")
        j = None
        for attempt in range(3):
            try:
                j = json.loads(urllib.request.urlopen(url, timeout=60).read().decode("utf-8", "replace"))
                break
            except Exception as e:
                print("  retry", op, page, getattr(e, "code", type(e).__name__))
                time.sleep(2)
        if not j or "response" not in j:
            print("  bad response", str(j)[:200])
            break
        b = j["response"]["body"]
        total = int(b.get("totalCount", 0) or 0)
        it = b.get("items") or []
        if isinstance(it, dict):
            it = it.get("item", [])
        if not it:
            break
        out.extend(it)
        if len(out) >= total:
            break
        page += 1
    return out, total


if __name__ == "__main__":
    bgn, end = sys.argv[1], sys.argv[2]
    outdir = os.path.join(os.path.dirname(__file__), "tmp")
    os.makedirs(outdir, exist_ok=True)
    info, t1 = sweep("getPublicPrcureThngInfoServc", bgn, end)
    print("ps_info", len(info), "/", t1)
    json.dump(info, open(os.path.join(outdir, "ps_info_%s_%s.json" % (bgn[:8], end[:8])), "w"), ensure_ascii=False)
    opi, t2 = sweep("getPublicPrcureThngOpinionInfoServc", bgn, end, nrows=200)
    print("ps_opinion", len(opi), "/", t2)
    json.dump(opi, open(os.path.join(outdir, "ps_opinion_%s_%s.json" % (bgn[:8], end[:8])), "w"), ensure_ascii=False)
