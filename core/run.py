"""Topic, story, scenes, film: each step saves one file in the run's folder, so any step can be repeated."""
import shutil
import time
from datetime import datetime
from pathlib import Path

from core import backlog, checks, config as C, publish, research, story, telegram, topics, youtube
from core.store import load, lock, save


def step(text):
    print(f"[{datetime.now():%H:%M:%S}] {text}", flush=True)


def new_story(c, r, wish=None):
    step(f"{c.name}: looking for a topic"); found = research.gather(c, step); t = topics.pick(c, found, wish); step(f"Topic: {t['subject'] or 'the writer decides'} ({t['why']})")
    s = story.plan(c, r, t, found); res = found.get("results", [])
    text = f"📖 {c.name}: new story\n{s['title']}\n{s['problem']}\n\n" + "\n".join(f"{i}. {e['title']}" for i, e in enumerate(s["episodes"], 1)) + f"\n\nTopic: {t['subject'] or 'free choice'}, {t['why']}"
    if res: text += "\n\nBest watched so far:\n" + "\n".join(f"{x['percent_watched']}% of {x['title']}" for x in res[:3])
    print(text); telegram.say(text); return s


def write(c, wish=None):
    """Steps 1-3. Returns the run folder."""
    r = story.recipe(c.recipe); d = c.runs / f"{datetime.now():%Y-%m-%d_%H-%M-%S}"; season = None
    if r["parts"] > 1 and not wish: season = story.current(c, r) or new_story(c, r); t = season["topic"]; step(f"Writing part {season['next']} of {season['parts']}")
    else:
        found = {} if wish else research.gather(c, step); t = topics.pick(c, found, wish); step(f"Topic: {t['subject'] or 'the writer decides'} ({t['why']})"); step("Writing the script")
    ep = story.write(c, r, t, season); d.mkdir(); save(d / "topic.json", t)
    if season: save(d / "story.json", season)
    save(d / "scenes.json", ep); step(f"Script ready: {ep['title']}"); return d


def ask(c, d, ep):
    """Sends one finished folder to your phone with the Post now / Reject buttons."""
    pid = f"{datetime.now():%y%m%d%H%M%S%f}"[:15]; due = time.time() + c.veto_hours * 3600 if c.approval == "veto" else None; kids = "you choose it in YouTube Studio" if c.manual else "made for kids" if ep["made_for_kids"] else "not made for kids"
    note = f"Posts by itself at {datetime.fromtimestamp(due):%H:%M} unless you reject it." if due else "Waiting for your answer."; sent = True
    try: telegram.send_video(d / "video.mp4", f"🎬 {c.name}\n{ep['title']}\nAudience: {kids}\n{note}", pid)
    except Exception as e: due, sent = None, False; step(f"Couldn't reach your phone, so it waits for you: {e}")        # never post something you had no chance to see
    save(C.PENDING, load(C.PENDING, []) + [{"id": pid, "channel": c.id, "folder": str(d), "title": ep["title"], "due": due, "season": ep.get("season"), "part": ep.get("part"), "state": "waiting"}]); return sent


def approve(c, d):
    """For a video that is already in ready_to_post, for example one made by hand."""
    if (d / "uploaded.txt").exists(): print("Already uploaded:", (d / "uploaded.txt").read_text("utf-8")); return 1
    if not telegram.ready(): print("First run: studio telegram"); return 1
    save(C.PENDING, [x for x in load(C.PENDING, []) if x["folder"] != str(d) or x["state"] == "uploading"])       # sending again replaces the old buttons
    if any(x["folder"] == str(d) for x in load(C.PENDING, [])): print("It's being uploaded right now"); return 1
    ok = ask(c, d, publish.read_folder(d)[1]); backlog.update(); print("Sent to Telegram" if ok else "Not sent. Try again when Telegram works"); return 0 if ok else 1


def film(c, d):
    """Step 4. Returns True when the video passed its checks."""
    st, ep, t0 = C.studio(c), load(d / "scenes.json"), time.time()
    with lock(C.STATE / "filming.lock", wait=3 * 3600): step("Voices, music and filming"); video, want = st.film(ep, d, c)
    step("Checking the film"); bad = checks.check(st, c, ep, video, want, d); title = ep["title"]; kids = youtube.TODO if c.manual else "made for kids" if ep["made_for_kids"] else "not made for kids"
    if bad:
        p = publish.to_folder(c, video, ep, c.review); (p / "problems.txt").write_text("\n".join(bad), encoding="utf-8"); where = str(p); step("Held back: " + "; ".join(bad)); telegram.say(f"⚠️ {c.name}: held back\n{title}\n- " + "\n- ".join(bad))
    elif c.publish == "folder": where = str(publish.to_folder(c, video, ep, c.ready)); telegram.say(f"🎬 {c.name}: ready in ready_to_post\n{title}")
    elif c.approval == "auto": step("Uploading"); where = youtube.upload(c, video, ep); telegram.say(f"✅ {c.name}: posted ({c.posts_as}, {kids})\n{title}\n{where}")
    elif not telegram.ready(): step("Telegram isn't set up, so this goes up as private for you to check"); where = youtube.upload(c, video, ep, "private")
    else:
        p = publish.to_folder(c, video, ep, c.ready); where = str(p); ask(c, p, ep)
    save(c.history, load(c.history, []) + [{"title": title, "subject": ep.get("subject"), "idea": ep.get("idea"), "made": f"{datetime.now():%Y-%m-%d %H:%M}", "where": where, "held": bool(bad)}])
    backlog.update()
    if not bad: story.moved_on(c, ep); st.filmed(c, ep, d)
    for f in ("silent.mp4", "mix_raw.wav"): (d / f).unlink(missing_ok=True)
    for old in c.runs.iterdir():
        if old.is_dir() and old.stat().st_mtime < time.time() - C.KEEP_RUNS_DAYS * 86400: shutil.rmtree(old, ignore_errors=True)
    step(f"Done in {(time.time() - t0) / 60:.1f} min: {where}"); return not bad


def make(c, wish=None):
    if film(c, write(c, wish)): return True
    step("Trying once more with a new script"); return film(c, write(c, wish))


def send(c, d, privacy=None):
    """Uploads one finished folder now."""
    mark = d / "uploaded.txt"
    if mark.exists(): print("Already uploaded:", mark.read_text("utf-8")); return 1
    video, ep = publish.read_folder(d); step(f"Uploading {ep['title']}"); url = youtube.upload(c, video, ep, privacy); mark.write_text(url, encoding="utf-8")
    h = load(c.history, []); save(c.history, [x | {"where": url} if x["where"] == str(d) else x for x in h] if any(x["where"] == str(d) for x in h) else h + [{"title": ep["title"], "subject": ep.get("subject"), "idea": None, "made": f"{datetime.now():%Y-%m-%d %H:%M}", "where": url, "held": False}])
    backlog.update(); step(f"Uploaded: {url}"); return 0


def phone(every=30):
    """Sends every video that isn't on YouTube yet to Telegram, then checks for your taps every 30 seconds until all are answered."""
    waiting = {x["folder"] for x in load(C.PENDING, [])}
    for cid in C.all_ids():
        c = C.channel(cid)
        for d in sorted(c.ready.iterdir()):
            if (d / "video.mp4").exists() and (d / "episode.json").exists() and not (d / "uploaded.txt").exists() and str(d) not in waiting: step(f"Sending to Telegram: {publish.read_folder(d)[1]['title']}"); approve(c, d)
    step(f"Checking Telegram every {every} seconds. Keep this window open. Closing it goes back to every 5 minutes.")
    while load(C.PENDING, []):
        try:
            with lock(C.STATE / "approvals.lock", stale=3600): approvals()
        except RuntimeError as e: step(str(e))              # the 5-minute check is busy, or Telegram can't be reached: try again
        if load(C.PENDING, []): time.sleep(every)
    step("Every video has been answered. You can close this window."); return 0


def approvals():
    """Every few minutes: act on your button presses, then post anything whose waiting time is over."""
    if not load(C.PENDING, []): return 0
    answers = {pid: a for a, pid in telegram.presses()}       # if Telegram can't be reached this stops here, so nothing is posted unseen

    def change(pid, **kw):
        rows = load(C.PENDING, []); save(C.PENDING, [r | kw if r["id"] == pid else r for r in rows] if kw else [r for r in rows if r["id"] != pid])

    for x in load(C.PENDING, []):
        a, d, c = answers.get(x["id"]), Path(x["folder"]), C.channel(x["channel"])
        if x["state"] == "uploading": telegram.say(f"⚠️ {c.name}: the upload of {x['title']} was interrupted. Check YouTube Studio; the video is in {d}"); change(x["id"]); continue       # never risk posting twice
        if a == "no":
            new = c.review / d.name; shutil.move(str(d), str(new)); (new / "problems.txt").write_text("You rejected it in Telegram", encoding="utf-8"); change(x["id"])
            again = x.get("season") and story.redo(c, x["season"], x["part"]); telegram.say(f"❌ {c.name}: not posted\n{x['title']}" + ("\nThis part will be written again next time." if again else ""))
        elif a == "yes" or (x["due"] and time.time() > x["due"]):
            change(x["id"], state="uploading")
            try: send(c, d)
            except Exception as e: change(x["id"], state="waiting", due=None); telegram.say(f"⚠️ {c.name}: couldn't upload {x['title']}\n{type(e).__name__}: {str(e)[:250]}\nFix it, then press Post now again."); continue
            change(x["id"]); telegram.say(f"✅ {c.name}: {'uploaded' if c.manual else 'posted'} ({c.posts_as})\n{x['title']}\n{(d / 'uploaded.txt').read_text('utf-8')}" + (f"\n\n{youtube.TODO}" if c.manual else ""))
    backlog.update(); return 0
