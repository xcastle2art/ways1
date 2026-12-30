import os,json,time,urllib.parse,urllib.request
from collections import Counter,defaultdict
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
rows=[];page=1
while page<=8:
    it,t=page_call("getPublicPrcureThngOpinionInfoServc",{"inqryDiv":"1","inqryBgnDt":"202611200000","inqryEndDt":"202612310900"},page)
    if page==1: print("total",t)
    if not it: break
    rows.extend(it)
    if len(rows)>=t: break
    page+=1
print("fetched",len(rows))
json.dump(rows,open('tmp/ps_opi_all_20261230_0900.json','w'),ensure_ascii=False)
by=defaultdict(list)
for r in rows: by[r.get('bfSpecRgstNo')].append(r)
specs=json.load(open('tmp/psinfo_map_20261230_0900.json'))
track=["R26BD00320450","R26BD00319251","R26BD00320072","R26BD00319789","R26BD00320565","R26BD00320607","R26BD00312065","R26BD00320294","R26BD00320317","R26BD00320446","R26BD00320793","R26BD00313801","R26BD00317136","R26BD00318003","R26BD00319968","R26BD00319899","R26BD00319660","R26BD00319498","R26BD00320852","R26BD00320877"]
for s in track:
    rs=by.get(s,[])
    rply=[r for r in rs if str(r.get('rplyNo','0')) not in ('0','','None')]
    info=specs.get(s,{})
    print(s,"|",(info.get('prdctClsfcNoNm') or '?')[:45],"| 의견",len(rs),"답변",len(rply))
    for r in rs:
        print("    ",r.get('opninNo'),r.get('rplyNo'),r.get('mkngCorpNm'),"|",(r.get('opninTitl') or '')[:55],"|",r.get('inptDt'))
