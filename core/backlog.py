"""One list of every video and whether it's on YouTube. Built from the folders themselves, so it can't drift from them."""
import html
import json
from datetime import datetime

from core import config as C
from core.store import load

FILE = C.BASE / "BACKLOG.html"
ORDER = ["Waiting in Telegram", "Not uploaded", "Needs review", "Uploaded"]
COLOUR = {"Uploaded": "#1a7f4b", "Not uploaded": "#b45309", "Waiting in Telegram": "#1d5fbf", "Needs review": "#b3261e"}


def rows(c):
    out, links, waiting = [], set(), {x["folder"] for x in load(C.PENDING, [])}
    day = lambda f: f"{datetime.fromtimestamp(f.stat().st_mtime):%d %b %Y}"
    for root in (c.ready, c.review):
        for d in sorted(root.iterdir()):
            if not (d / "episode.json").exists() or not (d / "video.mp4").exists(): continue
            ep = json.loads((d / "episode.json").read_text("utf-8")); up = d / "uploaded.txt"; link = up.read_text("utf-8").strip() if up.exists() else ""; links.add(link)
            why = (d / "problems.txt").read_text("utf-8").strip().replace("\n", "; ") if (d / "problems.txt").exists() else ""
            state = "Uploaded" if up.exists() else "Needs review" if root == c.review else "Waiting in Telegram" if str(d) in waiting else "Not uploaded"
            out.append({"title": ep["title"], "state": state, "made": day(d / "video.mp4"), "uploaded": day(up) if up.exists() else "", "link": link, "folder": d, "note": why or ep.get("note") or ""})
    for h in load(c.history, []):                              # posted at once, so there is no folder
        if h["where"].startswith("http") and h["where"] not in links: out.append({"title": h["title"], "state": "Uploaded", "made": h["made"][:10], "uploaded": h["made"][:10], "link": h["where"], "folder": None, "note": ""})
    return sorted(out, key=lambda r: ORDER.index(r["state"]))


def write():
    e, body = html.escape, ""
    for cid in C.all_ids():
        c = C.channel(cid); rs = rows(c); done = sum(r["state"] == "Uploaded" for r in rs)
        body += f"<h2>{e(c.name)}</h2><p>{done} uploaded, {len(rs) - done} not uploaded. Videos are in <code>channels\\{cid}\\ready_to_post</code></p>"
        if not rs: body += "<p>No videos yet.</p>"; continue
        body += "<table><tr><th>Video</th><th>Status</th><th>Made</th><th>Uploaded</th><th>Note</th></tr>"
        for r in rs:
            name = f'<a href="{e((r["folder"] / "video.mp4").relative_to(C.BASE).as_posix())}">{e(r["title"])}</a>' if r["folder"] else e(r["title"])
            up = f'<a href="{e(r["link"])}">{e(r["uploaded"])}</a>' if r["link"].startswith("http") else e(r["uploaded"])
            body += f'<tr><td>{name}</td><td style="color:{COLOUR[r["state"]]};font-weight:600">{r["state"]}</td><td>{e(r["made"])}</td><td>{up}</td><td>{e(r["note"])}</td></tr>'
        body += "</table>"
    FILE.write_text('<!doctype html><meta charset="utf-8"><title>Video backlog</title><style>body{font:16px/1.5 Segoe UI,Arial,sans-serif;max-width:1050px;margin:32px auto;padding:0 20px;color:#1c1c1e;background:#fff}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid #ddd;vertical-align:top}td:nth-child(n+2):nth-child(-n+4){white-space:nowrap}h2{margin:36px 0 0}</style>'
                    f"<h1>Video backlog</h1><p>Updated {datetime.now():%d %b %Y, %H:%M}. Click a video to watch it.</p>{body}", encoding="utf-8")


def update():
    """Best effort: the list must never stop a video."""
    try: write()
    except Exception as x: print(f"Couldn't update BACKLOG.html: {x}")


def show():
    for cid in C.all_ids():
        c = C.channel(cid); print(f"\n{c.name} ({cid})")
        for r in rows(c): print(f"  {r['state']:20} {r['title']}" + (f"\n{'':23}{r['link']}" if r["link"] else ""))
    write(); print(f"\nFull list: {FILE}")
