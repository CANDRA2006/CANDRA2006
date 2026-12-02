def stats_card(s: dict, updated: str) -> str:
    W, H = 420, 268
    d = Doc(W, H, "GitHub stats: " + ", ".join(f"{k} {v}" for k, v in s.items()))
    _head(d, W, H, "GITHUB STATS", 61)
    cells = [("STARS", s.get("stars")), ("REPOS", s.get("repos")), ("FOLLOWERS", s.get("followers")),
             ("PULL REQUESTS", s.get("prs")), ("MERGED PRS", s.get("merged")), ("ISSUES", s.get("issues")),
             ("CONTRIBUTIONS", s.get("contributions")), ("STREAK NOW", s.get("streak")), ("LONGEST STREAK", s.get("longest"))]
    for i, (lab, val) in enumerate(cells):
        x, y = 24 + (i % 3) * 132, 96 + (i // 3) * 62
        d.add(d.text(CZB, num(val), x, y, 26, "url(#shim)", .5))
        d.add(d.text(MONO, lab, x, y + 20, 10, LABEL, 1.2))
    d.add(d.text(MONO, f"updated {updated}", W - 24, H - 12, 9, GOLD_D, .6, anchor="end"))
    return d.render()
