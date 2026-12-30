import os,json,time,urllib.parse,urllib.request
KEY=os.environ["DATA_GO_KR_SERVICE_KEY"]; BASE="https://apis.data.go.kr/1230000"
def get(path,p,n=20):
    q=dict(p); q.update({"serviceKey":KEY,"type":"json","pageNo":"1","numOfRows":str(n)})
    url=BASE+path+"?"+urllib.parse.urlencode(q,safe="")
    for a in range(3):
        try:
            j=json.loads(urllib.request.urlopen(url,timeout=40).read().decode("utf-8","replace"))
            b=j["response"]["body"]; it=b.get("items") or []
            if isinstance(it,dict): it=it.get("item",[])
            if isinstance(it,dict): it=[it]
            return it,int(b.get("totalCount",0) or 0)
        except Exception: time.sleep(1.2)
    return [],0
for no in ("R26BK01926357",):
    for op in ("/ad/BidPublicInfoService02/getBidPblancListInfoThng02",):
        rows,t=get(op,{"inqryDiv":"2","bidNtceNo":no})
        print("info",op.split('/')[-1],len(rows))
        for r in rows[:2]: print("   ",r.get('bidNtceNm'),"|",r.get('dminsttNm'),"|",r.get('asignBdgtAmt'),"|",r.get('bidClseDt'),"|",r.get('opengDt'),"|",r.get('bidNtceDtlUrl'))
    for op in ("/as/ScsbidInfoService/getOpengResultListInfoThng","/as/ScsbidInfoService/getScsbidListSttusThng"):
        rows,t=get(op,{"inqryDiv":"4","bidNtceNo":no,"bidNtceOrd":"000"})
        print("res",op.split('/')[-1],len(rows),t)
        for r in rows[:4]:
            print("   ",r.get('progrsDivCdNm'),"|",r.get('opengRsltNtcCntnts'),"|",r.get('prtcptCnum'),"|",r.get('opengCorpInfo'),"|",r.get('inptDt'))
