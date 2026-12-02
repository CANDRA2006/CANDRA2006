#!/usr/bin/env python3
"""Ambil data GitHub lalu bangun ulang kartu: assets/stats-card.svg, langs-card.svg, pin-<repo>.svg.

    python scripts/update_cards.py            # ambil data (butuh internet; token opsional lewat GH_TOKEN)
    python scripts/update_cards.py --offline  # render ulang dari data/cards.json saja

Dijalankan otomatis tiap hari oleh .github/workflows/update-cards.yml.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a_stats  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "scripts" / "cards.json").read_text(encoding="utf-8"))
STORE = ROOT / "data" / "cards.json"
TOKEN = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")


def api(path: str, body: dict | None = None):
    url = "https://api.github.com" + path
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": "candra-cards"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def streaks(days: list[tuple[str, int]], today: str):
    days = sorted(days)
    longest = run = 0
    for _, c in days:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    cur = 0
    for date, c in reversed(days):
        if c > 0:
            cur += 1
        elif date != today:  # hari ini boleh masih 0 (belum commit)
            break
    return cur, longest


def repo_list(user: str):
    """Repo milik user. Dengan token pribadi (STATS_TOKEN) ikut repo privat; tanpa itu hanya yang publik."""
    for base in ("/user/repos?affiliation=owner&visibility=all", f"/users/{user}/repos?type=owner"):
        try:
            out, page = [], 1
            while True:
                chunk = api(f"{base}&per_page=100&page={page}")
                out += chunk
                if len(chunk) < 100:
                    break
                page += 1
            if base.startswith("/user/") and out and out[0]["owner"]["login"].lower() != user.lower():
                continue
            return out, base.startswith("/user/")
        except Exception as e:
            print("  daftar repo gagal untuk", base.split("?")[0], "-", e)
    raise RuntimeError("tidak bisa membaca daftar repo")


def fetch(user: str, old: dict) -> dict:
    out = json.loads(json.dumps(old))
    u = api(f"/users/{user}")
    repos, private_ok = repo_list(user)
    own = [r for r in repos if not r["fork"]]
    out["stats"].update(repos=len(repos) if private_ok else u["public_repos"], followers=u["followers"],
                        stars=sum(r["stargazers_count"] for r in own))
    langs: dict[str, int] = {}
    for r in own:
        try:
            for k, v in api(f"/repos/{r['full_name']}/languages").items():
                langs[k] = langs.get(k, 0) + v
        except Exception as e:  # satu repo gagal jangan matikan semuanya
            print("  bahasa dilewati:", r["name"], e)
    tot = sum(langs.values()) or 1
    out["langs"] = [[k, v * 100 / tot, None] for k, v in sorted(langs.items(), key=lambda kv: -kv[1])[:8]]
    by = {r["name"].lower(): r for r in repos}
    out["pins"] = []
    for name in CFG["pins"]:
        r = by.get(name.lower())
        if r:
            out["pins"].append(dict(name=r["name"], description=r["description"], language=r["language"],
                                    stars=r["stargazers_count"], forks=r["forks_count"]))
        else:
            out["pins"] += [p for p in old["pins"] if p["name"].lower() == name.lower()]
    if TOKEN:
        q = {"query": 'query($u:String!){user(login:$u){pullRequests{totalCount} merged:pullRequests(states:MERGED){totalCount} '
                      'issues{totalCount} contributionsCollection{contributionCalendar{totalContributions '
                      'weeks{contributionDays{date contributionCount}}}}}}', "variables": {"u": user}}
        try:
            usr = api("/graphql", q)["data"]["user"]
            out["stats"].update(prs=usr["pullRequests"]["totalCount"], merged=usr["merged"]["totalCount"],
                                issues=usr["issues"]["totalCount"])
            cal = usr["contributionsCollection"]["contributionCalendar"]
            days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
            cur, lon = streaks(days, dt.date.today().isoformat())
            out["stats"].update(contributions=cal["totalContributions"], streak=cur,
                                longest=max(lon, old["stats"].get("longest") or 0))
        except Exception as e:
            print("  PR/kontribusi dilewati:", e)
    print("  repo privat ikut dihitung:", private_ok)
    return out


def main():
    data = json.loads(STORE.read_text(encoding="utf-8"))
    if "--offline" not in sys.argv:
        try:
            data = fetch(CFG["user"], data)
            data["updated"] = dt.date.today().isoformat()
        except Exception as e:
            print("Gagal ambil data, pakai data tersimpan:", e)
    STORE.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    A = ROOT / "assets"
    (A / "stats-card.svg").write_text(a_stats.stats_card(data["stats"], data["updated"]), encoding="utf-8")
    (A / "langs-card.svg").write_text(a_stats.langs_card(data["langs"], data["updated"]), encoding="utf-8")
    for i, p in enumerate(data["pins"]):
        (A / f"pin-{p['name'].lower()}.svg").write_text(a_stats.pin_card(p, i), encoding="utf-8")
    print("kartu dibangun:", ", ".join(["stats-card", "langs-card"] + [f"pin-{p['name'].lower()}" for p in data["pins"]]))


if __name__ == "__main__":
    main()
