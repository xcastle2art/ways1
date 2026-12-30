import os,json,time,urllib.parse,urllib.request,sys
KEY=os.environ["DATA_GO_KR_SERVICE_KEY"]; BASE="https://apis.data.go.kr/1230000/ao/HrcspSsstndrdInfoService/"
def call(op,p,nrows=50,maxpage=2):
    out=[];page=1;tot=0
    while page<=maxpage:
        q=dict(p); q.update({"serviceKey":KEY,"type":"json","pageNo":str(page),"numOfRows":str(nrows)})
        url=BASE+op+"?"+urllib.parse.urlencode(q,safe="")
        j=None
        for a in range(3):
            try:
                j=json.loads(urllib.request.urlopen(url,timeout=30).read().decode("utf-8","replace")); break
            except Exception:
                time.sleep(1.5)
        if not j or "response" not in j: break
        b=j["response"]["body"]; tot=int(b.get("totalCount",0) or 0)
        it=b.get("items") or []
        if isinstance(it,dict): it=it.get("item",[])
        if isinstance(it,dict): it=[it]
        if not it: break
        out.extend(it)
        if len(out)>=tot: break
        page+=1
    return out,tot
specs=["R26BD00320450","R26BD00319251","R26BD00320072","R26BD00319789","R26BD00320565","R26BD00320607","R26BD00312065","R26BD00320294","R26BD00320317","R26BD00320446","R26BD00320793","R26BD00313801","R26BD00317136","R26BD00318003","R26BD00319968","R26BD00319899","R26BD00319660","R26BD00319498"]
print("=== info ===",flush=True)
for s in specs:
    rows,_=call("getPublicPrcureThngInfoServc",{"inqryDiv":"1","inqryBgnDt":"202611010000","inqryEndDt":"202612310900","bfSpecRgstNo":s},nrows=10,maxpage=1)
    if not rows:
        print(s,"- none",flush=True); continue
    r=rows[0]
    print(s,"|",(r.get('prdctClsfcNoNm') or '')[:55],"|",r.get('orderInsttNm'),"|",r.get('asignBdgtAmt'),"|의견",r.get('opninRgstClseDt'),"|bidList",r.get('bidNtceNoList'),"|공고",r.get('bidNtceNo'),"|전환일",r.get('bidNtceDt'),"|",r.get('rgstDt'),flush=True)
print("=== opinions ===",flush=True)
for s in specs:
    rows,_=call("getPublicPrcureThngOpinionInfoServc",{"inqryDiv":"1","inqryBgnDt":"202612010000","inqryEndDt":"202612310900","bfSpecRgstNo":s},nrows=50,maxpage=2)
    rply=[r for r in rows if str(r.get('rplyNo','0')) not in ('0','','None')]
    print(s,"의견",len(rows),"답변",len(rply),flush=True)
    for r in rows[:8]:
        print("   ",r.get('opninNo'),r.get('rplyNo'),r.get('mkngCorpNm'),"|",(r.get('opninTitl') or '')[:45],"|",r.get('inptDt'),flush=True)
