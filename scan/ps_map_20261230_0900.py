import os,json,time,urllib.parse,urllib.request
KEY=os.environ["DATA_GO_KR_SERVICE_KEY"]; BASE="https://apis.data.go.kr/1230000/ao/HrcspSsstndrdInfoService/"
def page_call(op,p,page,nrows=999):
    q=dict(p); q.update({"serviceKey":KEY,"type":"json","pageNo":str(page),"numOfRows":str(nrows)})
    url=BASE+op+"?"+urllib.parse.urlencode(q,safe="")
    for a in range(3):
        try:
            j=json.loads(urllib.request.urlopen(url,timeout=40).read().decode("utf-8","replace"))
            b=j["response"]["body"]; it=b.get("items") or []
            if isinstance(it,dict): it=it.get("item",[])
            if isinstance(it,dict): it=[it]
            return it,int(b.get("totalCount",0) or 0)
        except Exception:
            time.sleep(1.5)
    return [],0
rows=[];page=1;tot=0
while True:
    it,t=page_call("getPublicPrcureThngInfoServc",{"inqryDiv":"1","inqryBgnDt":"202611010000","inqryEndDt":"202612310900"},page)
    tot=t
    if not it: break
    rows.extend(it)
    if len(rows)>=tot or page>15: break
    page+=1
print("fetched",len(rows),"/",tot)
m={}
for r in rows: m[r.get('bfSpecRgstNo')]=r
json.dump(m,open('tmp/psinfo_map_20261230_0900.json','w'),ensure_ascii=False)
specs=["R26BD00320450","R26BD00319251","R26BD00320072","R26BD00319789","R26BD00320565","R26BD00320607","R26BD00312065","R26BD00320294","R26BD00320317","R26BD00320446","R26BD00320793","R26BD00313801","R26BD00317136","R26BD00318003","R26BD00319968","R26BD00319899","R26BD00319660","R26BD00319498"]
for s in specs:
    r=m.get(s)
    if not r: print(s,"- not in map"); continue
    print(s,"|",(r.get('prdctClsfcNoNm') or '')[:60],"|",r.get('orderInsttNm'),"|",r.get('asignBdgtAmt'),"|의견마감",r.get('opninRgstClseDt'),"|bidList:",r.get('bidNtceNoList'),"|공고번호",r.get('bidNtceNo'),"|전환",r.get('bidNtceDt'),"|",r.get('rgstDt'))
