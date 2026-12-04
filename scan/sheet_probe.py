import json,re,subprocess,time,sys
sid="1z7o28YuNfoprOY_Ob1OoBsA_6ztUo2auJdDDMJfggbM"
def get(rng):
    for a in range(3):
        out=subprocess.run(["gog","--readonly","sheets","get",sid,rng],capture_output=True,text=True).stdout
        out=re.sub(r"<<<EXTERNAL_UNTRUSTED_CONTENT[^>]*>>>","",out)
        out=re.sub(r"<<<END_EXTERNAL_UNTRUSTED_CONTENT[^>]*>>>","",out).strip()
        out=re.sub(r"^Source: gog","",out).strip().lstrip("-").strip()
        try:
            d=json.loads(out)
        except Exception:
            print("PARSE_FAIL",out[:200]); time.sleep(25); continue
        if not d.get("ok"):
            print("NOT_OK",d.get("code"),str(d.get("message"))[:120]); time.sleep(25); continue
        return d.get("data",{}).get("values",[])
    return []
ids=sys.argv[1].split(",")
for rng,name in (("입찰공고_핵심!A1:L200","핵심"),("사전규격!A1:H120","사전"),("참고_키워드외!A1:J200","참고")):
    vals=get(rng)
    print("=====",name,"rows",len(vals))
    for i,r in enumerate(vals,1):
        joined="|".join(str(x) for x in r)
        if i==1 or any(k in joined for k in ids):
            print(i,"||","|".join((str(x)[:60] if x is not None else "") for x in r))
    last=max((i for i,r in enumerate(vals,1) if any(str(x).strip() for x in r)),default=0)
    print("LAST_NONEMPTY",last)
    time.sleep(20)
