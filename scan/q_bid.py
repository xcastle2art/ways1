import os,json,time,urllib.parse,urllib.request,sys
KEY=os.environ["DATA_GO_KR_SERVICE_KEY"]; BASE="https://apis.data.go.kr/1230000"
def get(path,p):
    q=dict(p); q.update({"serviceKey":KEY,"type":"json","pageNo":"1","numOfRows":"20"})
    url=BASE+path+"?"+urllib.parse.urlencode(q,safe="")
    for a in range(3):
        try:
            j=json.loads(urllib.request.urlopen(url,timeout=40).read().decode("utf-8","replace"))
            b=j["response"]["body"]; it=b.get("items") or []
            if isinstance(it,dict): it=it.get("item",[])
            if isinstance(it,dict): it=[it]
            return it
        except Exception as e:
            time.sleep(1.5)
    return []
for no in sys.argv[1:]:
    rows=get("/ad/BidPublicInfoService02/getBidPblancListInfoServc02",{"inqryDiv":"2","bidNtceNo":no,"numOfRows":"5"})
    if not rows:
        rows=get("/ad/BidPublicInfoService02/getBidPblancListInfoServcPPSSrch02",{"inqryDiv":"2","bidNtceNo":no})
    for r in rows[:1]:
        print(no,"|",r.get('bidNtceNm'),"|",r.get('dminsttNm'),"|",r.get('ntceInsttNm'),"|",r.get('asignBdgtAmt'),"|",r.get('presmptPrce'),"|마감",r.get('bidClseDt'),"|개찰",r.get('opengDt'),"|",r.get('bidNtceDt'),"|지역",r.get('prtcptPsblRgnNm'),"|",r.get('bidMethdNm'),"|",r.get('cntrctCnclsMthdNm'))
    if not rows: print(no,"- none")
