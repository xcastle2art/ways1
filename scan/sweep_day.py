#!/usr/bin/env python3
"""하루 게시분 전수 제목 대조 — 키워드 없이 최신순 수집 후 관련어 필터."""
import sys, time
sys.path.insert(0, '.')
import collect

DAY = sys.argv[1] if len(sys.argv) > 1 else "2026-12-17"
TERMS = ["토지적성", "재해취약", "재해최약", "연속도면", "용도지역", "자율주행", "정밀지도", "공원", "도보",
         "도로대장", "GIS", "공간정보", "라이다", "지적", "KLIP", "디지털트윈", "지리정보", "측량", "지도",
         "항공", "드론", "3차원", "수치지도", "맵"]


def rel(title):
    t = title.replace(" ", "")
    return [x for x in TERMS if x.replace(" ", "") in t]


rows = []
for kind, path, parser in (("bid", "bid", collect.parse_bid), ("prespec", "pre-spec", collect.parse_prespec)):
    for page in range(0, 60):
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
        time.sleep(0.7)
print("TOTAL", len(rows))
seen = set()
for it in rows:
    t = it["title"]
    if not t:
        continue
    hits = rel(t)
    if hits:
        k = (it["kind"], it["no"])
        if k in seen:
            continue
        seen.add(k)
        print(f"{it['kind']:8s} {it['no']:16s} {it['posted']:10s} | {t[:75]} | {it['org'][:18]} | {it.get('budget_text','')} | {it.get('deadline_text','')} | {it.get('status','')} | {','.join(hits)}")
