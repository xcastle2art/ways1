#!/usr/bin/env python3
"""하루 게시분 전수 수집 → JSON 덤프(제목 대조용)."""
import sys, json, time
sys.path.insert(0, '.')
import collect

DAY = sys.argv[1]
OUT = f"day_{DAY}.json"
rows = []
for kind, path, parser in (("bid", "bid", collect.parse_bid), ("prespec", "pre-spec", collect.parse_prespec)):
    for page in range(0, 80):
        url = (f"https://presignal.co.kr/notices/{path}?dateFrom={DAY}&dateTo={DAY}&page={page}&sort=latest")
        try:
            h = collect.fetch(url)
        except Exception as e:
            print("ERR", kind, page, e)
            break
        rs = collect.parse_rows(h)
        if not rs:
            break
        for r in rs:
            it = parser(r, "")
            it["kind"] = kind
            rows.append(it)
        if len(rs) < 10:
            break
        time.sleep(0.6)
json.dump(rows, open(OUT, "w"), ensure_ascii=False)
print("TOTAL", len(rows), "->", OUT)
