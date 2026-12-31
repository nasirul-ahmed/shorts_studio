"""Topic, story, scenes, film: each step saves one file in the run's folder, so any step can be repeated."""
import shutil
import time
from datetime import datetime
from pathlib import Path

from core import backlog, checks, config as C, publish, research, story, telegram, topics, youtube
from core.store import load, lock, save
from core.tools import probe


INTERRUPTED = "check_youtube_first.txt"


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
    title, desc, tags = publish.texts(c, ep); info = f"Length: {probe(d / 'video.mp4')[0]:.0f} seconds\nFolder: {d.name}\n\n{desc[:450]}\n\nTags: {', '.join(tags)[:200]}"
    note = f"Posts by itself at {datetime.fromtimestamp(due):%H:%M} unless you reject it." if due else "Waiting for your answer."; sent = True
    try: telegram.send_video(d / "video.mp4", f"🎬 {c.name}\n{ep['title']}\nAudience: {kids}\n{note}\n\n{info}", pid)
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


def batch(c, week, count=None, anyway=False):
    """Films every script in a week's folder that hasn't been filmed, one after another. One bad script doesn't stop the rest."""
    r, st = story.recipe(c.recipe), C.studio(c); todo = [d for d in sorted(week.iterdir()) if (d / "scenes.json").exists()]; done, skipped, failed = [], [], 0
    if not todo: print(f"There are no scripts with a scenes.json in {week}"); return 1
    for d in todo:
        if count and len(done) >= count: break
        ep = load(d / "scenes.json"); made = [h for h in load(c.history, []) if h["title"] == ep.get("title")]
        if any(not h["held"] for h in made) or any(x["title"] == ep.get("title") and x["state"] != "Needs review" for x in backlog.rows(c)): step(f"{d.name}: already filmed"); continue
        if made and f"{datetime.fromtimestamp((d / 'scenes.json').stat().st_mtime):%Y-%m-%d %H:%M}" <= made[-1]["made"]: skipped.append(f"{d.name}: held back before, and the script hasn't changed since"); step(skipped[-1]); continue
        bad = story.problems(ep, r, st, c, {})
        if not bad and not anyway: step(f"{d.name}: checking the script"); bad = story.picture_problems(ep, st, c, {})
        if bad: skipped.append(f"{d.name}: {'; '.join(bad)}"); step(f"Not filmed. {skipped[-1]}"); continue
        run = c.runs / f"{d.name}_{datetime.now():%m%d%H%M%S}"; run.mkdir(); save(run / "scenes.json", ep); step(f"Filming {d.name}: {ep['title']}")
        try: ok = film(c, run); failed = 0
        except Exception as e:
            ok = False; failed += 1; skipped.append(f"{d.name}: {type(e).__name__}: {str(e)[:200]}"); step(f"Stopped. {skipped[-1]}")
            if failed == 2: step("Two in a row went wrong, so the rest wait."); break
            continue
        done.append(d.name) if ok else skipped.append(f"{d.name}: held back after filming, see needs_review")
    text = f"🎞 {c.name}: {len(done)} filmed" + ("\n\nNot ready:\n- " + "\n- ".join(skipped) if skipped else ""); step(text); telegram.say_long(text); return 1 if skipped else 0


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
    step(f"Checking Telegram every {every} seconds. Keep this window open. Closing it goes back to every minute.")
    while load(C.PENDING, []):
        try:
            with lock(C.STATE / "approvals.lock", busy="Telegram is already being checked."): approvals()
        except RuntimeError as e: step(str(e))              # the 5-minute check is busy, or Telegram can't be reached: try again
        if load(C.PENDING, []): time.sleep(every)
    step("Every video has been answered. You can close this window."); return 0


COMMANDS = {"pending": "Videos not on YouTube yet", "send": "Get those videos with the buttons", "uploaded": "Latest uploads and their links", "review": "Held back videos, and why", "help": "What you can type"}


def listing(states):
    return [(C.channel(i), [r for r in backlog.rows(C.channel(i)) if r["state"] in states]) for i in C.all_ids()]


def pending_text():
    text, n = "", 0
    for c, rows in listing(("Waiting in Telegram", "Not uploaded")):
        text += f"\n\n{c.name}: {len(rows) or 'nothing'} pending"; n += len(rows)
        for r in rows: text += f"\n- {r['title']}\n  {'Needs a check in YouTube Studio: its upload was interrupted' if (r['folder'] / INTERRUPTED).exists() else 'Waiting for your tap' if r['state'] == 'Waiting in Telegram' else 'Not sent to you yet'}, made {r['made']}"
    return "📋 Pending uploads" + text + ("\n\nSend /send to get them with the buttons." if n else "\n\nEverything is uploaded.")


def uploaded_text():
    text = "✅ Latest uploads"
    for c, rows in listing(("Uploaded",)):
        rows.sort(key=lambda r: (r["folder"] / "uploaded.txt").stat().st_mtime if r["folder"] else 0, reverse=True); text += f"\n\n{c.name}: {len(rows)} uploaded"
        for r in rows[:10]: text += f"\n- {r['title']}\n  {r['uploaded']}  {r['link']}"
    return text + "\n\nI can't see whether a video is public. Check that in YouTube Studio."


def review_text():
    text = "🔎 Held back videos"
    for c, rows in listing(("Needs review",)):
        text += f"\n\n{c.name}: {len(rows) or 'none'}"
        for r in rows: text += f"\n- {r['title']}\n  Why: {(r['note'] or 'no reason saved')[:400]}"
    return text


def send_waiting():
    """/send: every video that isn't on YouTube, with fresh buttons. Nothing is uploaded here."""
    n = 0
    for c, rows in listing(("Waiting in Telegram", "Not uploaded")):
        for r in rows:
            if (r["folder"] / INTERRUPTED).exists(): telegram.say(f"⚠️ {r['title']}\nI didn't send this one. Its upload was interrupted, so it may already be on YouTube. Check YouTube Studio first."); continue
            n += approve(c, r["folder"]) == 0
    telegram.say(f"Sent {n} video{'' if n == 1 else 's'}. Use these new buttons, not older ones." if n else "Nothing to send.")


def command(text):
    k = text.strip().split()[0].lstrip("/").split("@")[0].lower() if text.strip() else ""
    if k == "send": send_waiting()
    elif k in ("pending", "uploaded", "review"): telegram.say_long({"pending": pending_text, "uploaded": uploaded_text, "review": review_text}[k]())
    else: telegram.say("Shorts Studio understands:\n" + "\n".join(f"/{a}  {b}" for a, b in COMMANDS.items()) + "\n\nA video is uploaded only when you tap Post now.")


def approvals():
    """Every minute: act on your button presses, post anything whose waiting time is over, then answer your commands."""
    before = load(C.PENDING, []); taps, typed = telegram.presses(); answers = {pid: a for a, pid in taps}       # if Telegram can't be reached this stops here, so nothing is posted unseen
    if set(answers) - {x["id"] for x in before}: telegram.say("That button is old: the video was already answered or sent again. Send /pending to see what's waiting.")

    def change(pid, **kw):
        rows = load(C.PENDING, []); save(C.PENDING, [r | kw if r["id"] == pid else r for r in rows] if kw else [r for r in rows if r["id"] != pid])

    for x in load(C.PENDING, []):
        a, d, c = answers.get(x["id"]), Path(x["folder"]), C.channel(x["channel"])
        if x["state"] == "uploading": telegram.say(f"⚠️ {c.name}: the upload of {x['title']} was interrupted. Check YouTube Studio; the video is in {d}"); d.is_dir() and (d / INTERRUPTED).write_text("The upload was interrupted. Check YouTube Studio before sending this video again.", encoding="utf-8"); change(x["id"]); continue       # never risk posting twice
        if a == "no":
            new = c.review / d.name; shutil.move(str(d), str(new)); (new / "problems.txt").write_text("You rejected it in Telegram", encoding="utf-8"); change(x["id"])
            again = x.get("season") and story.redo(c, x["season"], x["part"]); telegram.say(f"❌ {c.name}: not posted\n{x['title']}" + ("\nThis part will be written again next time." if again else ""))
        elif a == "yes" or (x["due"] and time.time() > x["due"]):
            change(x["id"], state="uploading")
            try: send(c, d)
            except Exception as e: change(x["id"], state="waiting", due=None); telegram.say(f"⚠️ {c.name}: couldn't upload {x['title']}\n{type(e).__name__}: {str(e)[:250]}\nFix it, then press Post now again."); continue
            change(x["id"]); telegram.say(f"✅ {c.name}: {'uploaded' if c.manual else 'posted'} ({c.posts_as})\n{x['title']}\n{(d / 'uploaded.txt').read_text('utf-8')}" + (f"\n\n{youtube.TODO}" if c.manual else ""))
    if load(C.PENDING, []) != before: backlog.update()
    for t in dict.fromkeys(typed): command(t)
    return 0
