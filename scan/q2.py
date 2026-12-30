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
# 광주시 공간정보 SW 라이선스 — search by title in 12-29~12-30 window
rows,t=get("/ad/BidPublicInfoService02/getBidPblancListInfoServc02",{"inqryDiv":"1","inqryBgnDt":"202612290000","inqryEndDt":"202612301000"},n=999)
print("servc 12-29~30:",len(rows),t)
for r in rows:
    nm=r.get('bidNtceNm') or ''
    if '공간정보' in nm or '라이선스' in nm or 'klip' in nm.lower():
        print("  ",r.get('bidNtceNo'),r.get('bidNtceOrd'),"|",nm[:60],"|",r.get('dminsttNm'),"|",r.get('asignBdgtAmt'),"|마감",r.get('bidClseDt'))
# scsbid status
for no in ("R26BK01926357","R26BK01926700","R26BK01926691","R26BK01903722","R26BK01903775","R26BK01915297"):
    rows,t=get("/as/ScsbidInfoService/getScsbidListSttusServc",{"inqryDiv":"4","bidNtceNo":no,"bidNtceOrd":"000"},n=10)
    print("S",no,len(rows),t)
    for r in rows[:3]:
        print("   ",r.get('progrsDivCdNm'),"|",r.get('opengRsltNtcCntnts'),"|",r.get('prtcptCnum'),"|",r.get('opengCorpInfo'),"|",(r.get('bidNtceNm') or '')[:45],"|",r.get('inptDt'))
