import sys, urllib.parse, time, json
import collect

DATE_FROM, DATE_TO = "2026-11-14", "2026-12-14"

def search(kw, maxpage=3):
    out = []
    q = urllib.parse.quote(kw)
    for kind, path, parser in (("bid","bid",collect.parse_bid), ("prespec","pre-spec",collect.parse_prespec)):
        for page in range(maxpage):
            url = (f"https://presignal.co.kr/notices/{path}?keyword={q}"
                   f"&dateFrom={DATE_FROM}&dateTo={DATE_TO}&page={page}&keywordChanged=1&sort=latest")
            try:
                h = collect.fetch(url)
            except Exception as e:
                print("ERR", kw, kind, page, e); break
            rs = collect.parse_rows(h)
            if not rs: break
            for r in rs:
                it = parser(r, kw)
                out.append(it)
            if len(rs) < 10: break
            time.sleep(1.2)
        time.sleep(1.0)
    return out

if __name__ == "__main__":
    kws = sys.argv[1:]
    for kw in kws:
        rows = search(kw)
        print(f"### {kw}: {len(rows)}")
        for r in rows:
            print(" ", r.get("kind"), r.get("no"), r.get("order"), r.get("posted"), "|", (r.get("title") or "")[:60], "|", r.get("org","")[:20], "|", r.get("status"), "|", r.get("deadline_text"))
