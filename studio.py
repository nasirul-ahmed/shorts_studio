"""Shorts Studio. Type 'studio' alone for a menu.

  studio doctor                          check that everything is installed and connected
  studio channels                        list your channels
  studio telegram                        connect your phone (once)
  studio login     <channel>             connect a YouTube channel (once per channel)

  studio make      <channel>             topic, story, scenes, film, checks, approval
  studio make      <channel> --idea "."  one stand-alone video about your idea
  studio plan      <channel> --idea "."  replace the current story with a new one (idea optional)
  studio story     <channel>             show the current story and what comes next
  studio write     <channel>             stop after the script, so you can read or edit scenes.json
  studio film      <channel> <folder>    film a run's scenes.json (again)
  studio batch     <channel> <folder>    film every script in a week's folder that isn't filmed yet  [--count 3]
  studio upload    <channel> <folder>    upload a finished folder  [--privacy private]

  studio templates                       list the video patterns for 3D films
  studio places                          draw every ready-made 3D place, to choose from  [city,school] [--at night]
  studio characters                      draw the 3D characters from six sides  [kai,hazel] or [roblox <film>]
  studio words                           list every person, animal, thing, action, mood and place a 3D film can use  [castle]
  studio films     <channel>             list 3D films and how far each one is
  studio new       <channel> <film> --template <name>   start a 3D film
  studio voices    <channel> <film>      record its voices and work out the timing
  studio fix       <channel> <film>      an AI repairs the directing of its story.json, never the words  [--ai ollama] or [--ai claude]
  studio look      <channel> <film>      draw test pictures  [--at 0.5,3,7]
  studio look      cardboard_kids <folder>   test pictures of a handmade cardboard script, before filming
  studio words     cardboard             everything a handmade cardboard script can use
  studio build     <channel> <film>      make the whole film (slow)
  studio sound     <channel> <film>      make only the sound again
  studio ready     <channel> <film>      copy the finished film to ready_to_post

  studio phone                           send all waiting videos to Telegram and check for taps every 30 seconds
  studio approve   <channel> <folder>    send a finished folder to Telegram for your yes or no
  studio posted    <channel> <folder> <link>   note that you uploaded a video by hand
  studio backlog                         list every video: uploaded or not (also in BACKLOG.html)

  studio live      <channel>             start posting to YouTube     studio pause <channel>   stop posting
  studio schedule  on | off              make videos every day by themselves
  studio schedule  approvals             only check your Telegram answers, make nothing
  studio outro                           film the cardboard closing card again
"""
import argparse
import os
import subprocess
import sys
import traceback
from pathlib import Path

from core import config as C
from core.store import load, save


def doctor():
    import shutil
    from core import telegram, youtube
    from core.tools import FFMPEG
    bad = []

    def line(name, good, fix=""):
        print(("  OK    " if good else "  FIX   ") + name + ("" if good else f"  ->  {fix}")); good or bad.append(name)

    print("Shared"); line("Node.js", shutil.which("node"), "install Node 22 LTS"); line("FFmpeg", Path(FFMPEG).exists() or shutil.which(FFMPEG), "run setup.bat")
    for f in ("kokoro-v1.0.int8.onnx", "voices-v1.0.bin", "GeneralUser-GS.sf2"): line(f"models/{f}", (C.MODELS / f).exists(), "run setup.bat")
    line(f"Writer: {C.LLM}", shutil.which("claude") if C.LLM == "claude_cli" else C.env("ANTHROPIC_API_KEY") if C.LLM == "anthropic" else shutil.which("ollama"), "see README, part 1"); line("Telegram", telegram.ready(), "studio telegram"); line("client_secrets.json", C.CLIENT_SECRETS.exists(), "README, part 2")
    for cid in C.all_ids():
        c = C.channel(cid); y = load(c.youtube); print(f"\n{c.name} ({cid})"); C.studio(c).doctor(line); line("YouTube: " + (y["title"] if y else "not connected"), y and all(v in youtube.granted(c) for v in youtube.NEEDS.values()), f"studio login {cid}")
        if c.studio == "gameplay":
            m = C.studio(c).left(c) / 60; line(f"Unused gameplay: {m:.1f} min, about {int(m)} videos", m >= .66, f"put recordings in {c.dir / 'recordings'}")
        print(f"        makes at {c.make_at} | recipe {c.recipe} | {'posts to YouTube, approval: ' + c.approval if c.publish == 'youtube' else 'saves to ready_to_post'}")
    print("\nEverything is ready." if not bad else f"\n{len(bad)} thing(s) to fix."); return 1 if bad else 0


def go_live(c):
    from core import telegram, youtube
    if not load(c.youtube) or youtube.NEEDS["upload"] not in youtube.granted(c): print(f"First run: studio login {c.id}"); return 1
    if c.approval != "auto" and not telegram.ready(): print("First run: studio telegram"); return 1
    how = {"ask": "after you press Post now in Telegram", "veto": f"{c.veto_hours:g} hours after you get it in Telegram, unless you reject it", "auto": "at once, without asking you"}[c.approval]
    if input(f"New videos from {c.name} will be posted to '{load(c.youtube)['title']}' as {c.posts_as}, {how}.\nStart? y/n: ").strip().lower() != "y": return 1
    c.set("publish", "youtube"); print("Live."); return 0


def schedule(on, make=True):
    names = ["ShortsStudioApprovals"] + [f"ShortsStudio_{i}" for i in C.all_ids()]
    if os.name != "nt": print("The schedule works on Windows only"); return 1
    ps = ["$ErrorActionPreference='Stop'", "Get-ScheduledTask -TaskName 'ShortsStudio*' -ErrorAction SilentlyContinue | Unregister-ScheduledTask -Confirm:$false"]
    if on:
        q = lambda s: "'" + str(s).replace("'", "''") + "'"; py = C.BASE / "venv" / "Scripts" / "pythonw.exe"
        base = "-StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 6)"
        task = lambda name, args, trig, extra="": ps.append(f"Register-ScheduledTask -Force -TaskName {q(name)} -Settings (New-ScheduledTaskSettingsSet {base}{extra}) -Trigger ({trig}) -Action (New-ScheduledTaskAction -Execute {q(py)} -Argument {q(chr(34) + str(C.BASE / 'studio.py') + chr(34) + ' ' + args)} -WorkingDirectory {q(C.BASE)}) | Out-Null")
        task(names[0], "approvals", "New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)")
        for i in C.all_ids() if make else []: task(f"ShortsStudio_{i}", f"make {i} --log", f"New-ScheduledTaskTrigger -Daily -At {q(C.channel(i).make_at)}", " -WakeToRun")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", "; ".join(ps)], capture_output=True, text=True)
    if r.returncode: print("Windows refused:", r.stderr[-600:]); return 1
    if not on: print("The schedule is off. Nothing is made or posted by itself."); return 0
    from core import run as R, telegram
    try: telegram.menu(R.COMMANDS)
    except RuntimeError as e: print(f"The menu in Telegram wasn't updated: {e}")
    if not make: print("Your Telegram answers and commands are checked every minute. No videos are made by themselves."); return 0
    for i in C.all_ids(): c = C.channel(i); print(f"  {c.make_at}  {c.name}")
    print("On, while you're signed in to Windows. A missed time starts when the PC is next on. Telegram answers and commands are checked every minute."); return 0


def show(c):
    s = load(c.season)
    if not s: print(f"No story yet. Run: studio plan {c.id}"); return 0
    print(f"{s['title']}: {s['problem']}"); [print(f"  {'done' if i < s['next'] else 'next' if i == s['next'] else '    '} {i}. {e['title']}: {e['goal']}") for i, e in enumerate(s["episodes"], 1)]; return 0


def menu():
    ids = C.all_ids(); c = None
    while True:
        print("\nSHORTS STUDIO\n" + "\n".join(f"  {i}. {C.channel(x).name}" for i, x in enumerate(ids, 1)) + "\n  d. Check everything    s. Schedule on    x. Schedule off    q. Quit"); a = input("Choose: ").strip().lower()
        if a == "q": return 0
        if a in ("d", "s", "x"): run({"d": ["doctor"], "s": ["schedule", "on"], "x": ["schedule", "off"]}[a]); continue
        if not a.isdigit() or not 1 <= int(a) <= len(ids): continue
        c = ids[int(a) - 1]; print(f"\n{C.channel(c).name}\n  1. Make a video now\n  2. Make one about my idea\n  3. Show the story\n  4. Plan a new story\n  5. Connect YouTube\n  6. Start posting\n  7. Stop posting"); b = input("Choose: ").strip()
        cmd = {"1": ["make", c], "2": ["make", c, "--idea"], "3": ["story", c], "4": ["plan", c], "5": ["login", c], "6": ["live", c], "7": ["pause", c]}.get(b)
        if cmd and b == "2": cmd = cmd + [input("Your idea: ").strip() or "surprise me"]
        if cmd: run(cmd)


def run(argv):
    try: return main(argv)
    except SystemExit as e: print(e if isinstance(e.code, str) else ""); return 1
    except Exception as e: print(f"\nSomething went wrong: {type(e).__name__}: {e}"); (C.STATE / "last_error.txt").write_text(traceback.format_exc(), encoding="utf-8"); return 1


def main(argv):
    if not argv: return menu()
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, usage="studio <command> [channel] ...")
    p.add_argument("command", choices="doctor channels telegram login make plan story write film batch upload live pause schedule outro approvals phone approve posted backlog templates places characters words films new fix voices look build sound ready".split()); p.add_argument("target", nargs="?"); p.add_argument("folder", nargs="?", type=Path); p.add_argument("link", nargs="?"); p.add_argument("--idea"); p.add_argument("--template"); p.add_argument("--at"); p.add_argument("--ai", choices=("claude", "ollama", "anthropic"), help="which AI studio fix uses"); p.add_argument("--count", type=int); p.add_argument("--anyway", action="store_true", help="film even if the script check finds a problem"); p.add_argument("--privacy", choices=("private", "unlisted", "public")); p.add_argument("--log", action="store_true", help=argparse.SUPPRESS)
    a = p.parse_args(argv); k = a.command
    if k == "doctor": return doctor()
    if k == "channels": [print(f"{i:20} {C.channel(i).name}") for i in C.all_ids()]; return 0
    if k == "telegram": from core.telegram import setup; return setup()
    if k == "schedule": return schedule(a.target != "off", a.target != "approvals") if a.target in ("on", "off", "approvals") else p.error("use: studio schedule on, approvals or off")
    if k == "backlog": from core.backlog import show as b; b(); return 0
    if k == "outro": from studios.cardboard.studio import make_outro; print("Saved", make_outro()); print("Saved", make_outro("handmade")); return 0
    if k == "places": from studios.blocks.film import places; places(a.target, a.at or "day"); return 0
    if k == "characters":
        from studios.blocks.film import characters
        if a.folder: characters(c=C.channel(a.target), film=str(a.folder))
        else: characters(a.target)
        return 0
    if k == "words" and a.target == "cardboard": from studios.cardboard.workshop import script as W; W.refresh(C.STATE); print(W.describe()); return 0
    if k == "words": from studios.blocks.screenplay import show; show(a.target); return 0
    if k == "templates": from studios.blocks.film import templates; templates(); return 0
    from core import run as R, story
    if k == "phone": return R.phone()
    if k == "approvals":
        from core.store import lock
        try:
            with lock(C.STATE / "approvals.lock", busy="Telegram is already being checked."): return R.approvals()
        except RuntimeError as e: print(e); return 0
    if not a.target: p.error(f"which channel? You have: {', '.join(C.all_ids())}")
    c = C.channel(a.target)
    if a.log: f = open(c.state / "log.txt", "a", encoding="utf-8", buffering=1); sys.stdout = sys.stderr = f
    if k == "look" and c.studio == "cardboard":
        if not a.folder or not (a.folder / "scenes.json").exists(): p.error("give the script's folder, the one with scenes.json")
        return C.studio(c).look(c, a.folder.resolve(), a.at)
    if k == "fix":
        from studios.blocks.refine import fix
        if not a.folder: p.error(f"which film? See: studio films {c.id}")
        return fix(c, a.folder.name, a.ai)
    if k in ("films", "new", "voices", "look", "build", "sound", "ready"):
        from studios.blocks import film as F
        if k == "films": F.films(c); return 0
        if not a.folder: p.error(f"which film? See: studio films {c.id}")
        name = a.folder.name; return (F.new(c, name, a.template) if k == "new" else F.look(c, name, a.at) if k == "look" else getattr(F, k)(c, name)) or 0
    if k == "login": from core.youtube import login; return login(c)
    if k == "live": return go_live(c)
    if k == "pause": c.set("publish", "folder"); print(f"{c.name} now only saves videos to ready_to_post. Anything already waiting in Telegram can still be posted from there."); return 0
    if k == "story": return show(c)
    if k == "plan":
        r = story.recipe(c.recipe)
        if r["parts"] == 1: print(f"The recipe {c.recipe} makes stand-alone videos, so there is nothing to plan."); return 1
        R.new_story(c, r, a.idea); return 0
    if k == "write": d = R.write(c, a.idea); print(f"Read or edit: {d / 'scenes.json'}\nThen run: studio film {c.id} \"{d}\""); return 0
    if k == "batch":
        if c.studio != "cardboard": print(f"{c.name} films need their own shots.js, so they are made one by one: studio new"); return 1
        if not a.folder or not a.folder.is_dir(): p.error(f"give the week's folder, for example {c.dir / 'scripts'}\\2027-01-01")
        return R.batch(c, a.folder.resolve(), a.count, a.anyway)
    if k in ("film", "upload", "approve", "posted"):
        if not a.folder or not a.folder.is_dir(): p.error(f"give the folder, for example {c.runs if k == 'film' else c.ready}\\...")
        if k == "approve": return R.approve(c, a.folder.resolve())
        if k == "posted":
            from core import backlog
            if not (a.link or "").startswith("http"): p.error("add the YouTube link at the end")
            (a.folder / "uploaded.txt").write_text(a.link, encoding="utf-8"); left = [x for x in load(C.PENDING, []) if x["folder"] != str(a.folder.resolve())]; save(C.PENDING, left); backlog.update(); print("Noted"); return 0
        if k == "upload": return R.send(c, a.folder.resolve(), a.privacy)
        ep = load(a.folder / "scenes.json"); rec = story.recipe(c.recipe); bad = [b for b in story.problems(ep, rec, C.studio(c), c, {})]
        if bad: print("scenes.json needs fixes:\n- " + "\n- ".join(bad)); return 1
        if not a.anyway:
            print("Checking the script"); bad = story.picture_problems(ep, C.studio(c), c, {})
            if bad: print("Not filmed. The words and pictures don't match:\n- " + "\n- ".join(bad) + "\nFix scenes.json, or add --anyway to film it as it is."); return 1
        return 0 if R.film(c, a.folder.resolve()) else 1
    if k == "make": return 0 if R.make(c, a.idea) else 1


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"): s.reconfigure(encoding="utf-8", errors="replace")
    try: sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt: sys.exit(130)
    except Exception:
        (C.STATE / "last_error.txt").write_text(traceback.format_exc(), encoding="utf-8"); traceback.print_exc()
        if sys.argv[1:2] and sys.argv[1] in ("look", "words", "places", "characters", "templates", "films", "new", "fix", "voices", "doctor"): sys.exit(1)      # only tests and lists: the error is on the screen, no need to ring the phone
        from core.telegram import say
        kind, err, _ = sys.exc_info(); say(f"🛑 Stopped ({' '.join(sys.argv[1:3])}): {kind.__name__}: {str(err)[:300]}"); sys.exit(1)
