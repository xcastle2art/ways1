#!/usr/bin/env python3
"""presignal 키워드 즉석 검색 — 추적 건 재확인용(수집 파이프라인과 별개)."""
import sys, json, urllib.parse
import collect


def search(kw, date_from, date_to):
    out = []
    q = urllib.parse.quote(kw)
    for kind, path, parser in (("bid", "bid", collect.parse_bid), ("prespec", "pre-spec", collect.parse_prespec)):
        for page in range(0, 6):
            url = (f"https://presignal.co.kr/notices/{path}?keyword={q}"
                   f"&dateFrom={date_from}&dateTo={date_to}&page={page}&keywordChanged=1&sort=latest")
            h = collect.fetch(url)
            rs = collect.parse_rows(h)
            if not rs:
                break
            for r in rs:
                it = parser(r, kw)
                it["kind"] = kind
                out.append(it)
            if len(rs) < 10:
                break
    return out


if __name__ == "__main__":
    kw = sys.argv[1]
    df = sys.argv[2] if len(sys.argv) > 2 else "2026-10-30"
    dt = sys.argv[3] if len(sys.argv) > 3 else "2026-11-29"
    rows = search(kw, df, dt)
    for r in rows:
        print("|".join(str(r.get(k, "")) for k in ("kind", "no", "posted", "title", "org", "budget_text", "deadline_text", "open_text", "status")))
    print("TOTAL", len(rows))
