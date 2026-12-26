#!/usr/bin/env python3
"""OpenAPI 5종 연결 점검 — 키는 환경변수 DATA_GO_KR_SERVICE_KEY에서만 읽고 출력하지 않는다."""
import os, sys, json, urllib.parse, urllib.request

KEY = os.environ.get("DATA_GO_KR_SERVICE_KEY", "")
BASE = "https://apis.data.go.kr/1230000"


def call(path, params):
    p = dict(params)
    p["serviceKey"] = KEY
    p.setdefault("type", "json")
    p.setdefault("pageNo", "1")
    p.setdefault("numOfRows", "5")
    url = BASE + path + "?" + urllib.parse.urlencode(p, safe="")
    try:
        with urllib.request.urlopen(url, timeout=40) as r:
            body = r.read().decode("utf-8", "replace")
            code = r.status
    except Exception as e:
        return {"http": getattr(e, "code", None), "err": type(e).__name__, "body": ""}
    try:
        j = json.loads(body)
    except Exception:
        return {"http": code, "body": body[:300]}
    resp = j.get("response", {})
    hdr = resp.get("header", {})
    b = resp.get("body", {})
    items = b.get("items") or {}
    if isinstance(items, dict):
        it = items.get("item", [])
    else:
        it = items
    if isinstance(it, dict):
        it = [it]
    return {"http": code, "resultCode": hdr.get("resultCode"), "resultMsg": hdr.get("resultMsg"),
            "totalCount": b.get("totalCount"), "n": len(it) if isinstance(it, list) else None,
            "first_keys": sorted(it[0].keys())[:40] if isinstance(it, list) and it and isinstance(it[0], dict) else None,
            "sample": {k: (str(v)[:80] if v is not None else None) for k, v in list(it[0].items())[:25]} if isinstance(it, list) and it and isinstance(it[0], dict) else None}


if __name__ == "__main__":
    tests = {
        "bid_servc": ("/ad/BidPublicInfoService02/getBidPblancListInfoServc02",
                      {"inqryDiv": "1", "inqryBgnDt": "202612250000", "inqryEndDt": "202612260900"}),
        "bid_servc_search": ("/ad/BidPublicInfoService02/getBidPblancListInfoServcPPSSrch02",
                             {"inqryDiv": "1", "inqryBgnDt": "202611260000", "inqryEndDt": "202612260900",
                              "bidNtceNm": "공간정보"}),
        "bid_cnstwk": ("/ad/BidPublicInfoService02/getBidPblancListInfoCnstwk02",
                       {"inqryDiv": "1", "inqryBgnDt": "202612250000", "inqryEndDt": "202612260900"}),
        "bid_thng": ("/ad/BidPublicInfoService02/getBidPblancListInfoThng02",
                     {"inqryDiv": "1", "inqryBgnDt": "202612250000", "inqryEndDt": "202612260900"}),
        "ps_info": ("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngInfoServc",
                    {"inqryDiv": "1", "inqryBgnDt": "202612200000", "inqryEndDt": "202612260900"}),
        "ps_opinion": ("/ao/HrcspSsstndrdInfoService/getPublicPrcureThngOpinionInfoServc",
                       {"inqryDiv": "1", "inqryBgnDt": "202612010000", "inqryEndDt": "202612260900"}),
        "scsbid_sttus": ("/as/ScsbidInfoService/getScsbidListSttusServc",
                         {"inqryDiv": "1", "inqryBgnDt": "202612240000", "inqryEndDt": "202612260900"}),
        "openg_result": ("/as/ScsbidInfoService/getOpengResultListInfoServc",
                         {"inqryDiv": "4", "bidNtceNo": "R26BK01924812", "bidNtceOrd": "000"}),
        "cntrct": ("/ao/CntrctInfoService/getCntrctInfoListServc",
                   {"inqryDiv": "1", "inqryBgnDt": "202612010000", "inqryEndDt": "202612260900"}),
        "cntrct_procss": ("/ao/CntrctProcssIntgOpenService/getCntrctProcssIntgOpenServc",
                          {"inqryDiv": "1", "inqryBgnDt": "202612010000", "inqryEndDt": "202612260900"}),
    }
    which = sys.argv[1:] or list(tests)
    for name in which:
        path, params = tests[name]
        out = call(path, params)
        print("==", name, "->", out.get("http"), out.get("resultCode"), out.get("resultMsg"), "total:", out.get("totalCount"), "n:", out.get("n"))
        if out.get("first_keys"):
            print("   keys:", ",".join(out["first_keys"]))
        if out.get("sample"):
            print("   sample:", json.dumps(out["sample"], ensure_ascii=False)[:1200])
        if out.get("body"):
            print("   body:", out["body"][:200])
