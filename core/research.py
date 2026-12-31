"""What is popular on YouTube for this channel's searches, and how its own videos are doing."""
import re
from datetime import datetime, timedelta, timezone

from core.store import load, save


def clean(t):
    """Titles are other people's text: keep plain words only."""
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s!?&'-]", " ", re.sub(r"#\w+", " ", t))).strip()[:90]


def trends(c):
    """Cached for six days. Each search line uses one of the 100 daily searches."""
    from googleapiclient.discovery import build
    from core.youtube import credentials
    now, f = datetime.now(timezone.utc), c.state / "trends.json"; old = load(f)
    if old and now - datetime.fromisoformat(old["at"]) < timedelta(days=6): return old["videos"]
    yt = build("youtube", "v3", credentials=credentials(c, "readonly"), cache_discovery=False); s = c.dir / "trend_searches.txt"
    lines = [l.strip() for l in s.read_text("utf-8-sig").splitlines() if l.strip() and not l.startswith("#")][:8] if s.exists() else []
    after, ids, rows = (now - timedelta(days=21)).strftime("%Y-%m-%dT%H:%M:%SZ"), {}, []
    for q in lines:
        for x in yt.search().list(part="id", q=q, type="video", videoDuration="short", order="viewCount", publishedAfter=after, regionCode=c.region, relevanceLanguage="en", safeSearch="strict", maxResults=20).execute().get("items", []): ids[x["id"]["videoId"]] = 1
    ids = list(ids)
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part="snippet,statistics", id=",".join(ids[i:i + 50])).execute().get("items", []):
            days = max(1, (now - datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))).days); rows.append({"title": clean(v["snippet"]["title"]), "views_per_day": int(v["statistics"].get("viewCount", 0)) // days})
    rows = sorted((r for r in rows if len(r["title"]) > 8), key=lambda r: -r["views_per_day"])[:30]; save(f, {"at": now.isoformat(), "videos": rows}); return rows


def results(c):
    """Views and average percentage watched for this channel's own videos, best watched first."""
    from googleapiclient.discovery import build
    from core.youtube import credentials
    ours = {h["where"].rsplit("/", 1)[-1]: h["title"] for h in load(c.history, []) if "youtube.com" in str(h.get("where"))}
    if not ours: return []
    ya = build("youtubeAnalytics", "v2", credentials=credentials(c, "analytics"), cache_discovery=False); t = datetime.now()
    r = ya.reports().query(ids="channel==MINE", startDate=f"{t - timedelta(days=60):%Y-%m-%d}", endDate=f"{t:%Y-%m-%d}", metrics="views,averageViewPercentage", dimensions="video", sort="-views", maxResults=100).execute()
    return sorted(({"title": ours[v], "views": int(n), "percent_watched": round(float(p))} for v, n, p in r.get("rows", []) if v in ours), key=lambda x: -x["percent_watched"])


def gather(c, log=print):
    """Whatever is available: missing research never stops a story."""
    out = {}
    for name, f in (("trends", trends), ("results", results)):
        try: out[name] = f(c) if name in c.topics else []
        except Exception as e: out[name] = []; log(f"No {name} this time: {type(e).__name__}: {str(e)[:160]}")
    return out
