"""Finished videos as folders: video.mp4, upload_text.txt for you, episode.json for the program."""
import json
import re
import shutil
from datetime import datetime


def texts(c, ep):
    tags, n = [], 0; skip = "|".join(map(re.escape, c.skip_words)); has = lambda t: skip and re.search(rf"\b(?:{skip})\b", t, re.I)
    desc = re.sub(rf"[ \t]*#\w*(?:{skip})\w*", "", ep["description"], flags=re.I) if skip else ep["description"]
    for t in dict.fromkeys(t.strip().lstrip("#") for t in ep["tags"] + c.tags):
        if t and not has(t) and n + len(t) + 3 <= 480: tags.append(t); n += len(t) + 3          # YouTube allows 500 characters in total
    plain = lambda s, k: s[:k].replace("<", "").replace(">", "")
    return plain(ep["title"], 100), plain(desc.strip(), 4900), tags


def to_folder(c, video, ep, root):
    title, desc, tags = texts(c, ep); d = root / f"{datetime.now():%Y-%m-%d_%H%M%S}_{re.sub(r'[^A-Za-z0-9]+', '_', title).strip('_')[:50]}"; d.mkdir(parents=True)
    shutil.copy2(video, d / "video.mp4"); keep = {k: ep.get(k) for k in ("title", "description", "tags", "made_for_kids", "audience_reason", "season", "part", "subject")}
    (d / "episode.json").write_text(json.dumps(keep, indent=1, ensure_ascii=False), encoding="utf-8")
    audience = f"{'Yes' if ep['made_for_kids'] else 'No'}, it's {'' if ep['made_for_kids'] else 'not '}made for kids"
    (d / "upload_text.txt").write_text(f"TITLE\n{title}\n\nDESCRIPTION\n{desc}\n\nTAGS\n{', '.join(tags)}\n\nAUDIENCE\n{'You choose this in YouTube Studio' if c.manual else audience}\n", encoding="utf-8"); return d


def read_folder(d):
    return d / "video.mp4", json.loads((d / "episode.json").read_text("utf-8"))
