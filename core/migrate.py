"""Run once by setup.bat: reuses your Telegram connection and finished videos from cardboard_shorts_automation.
Nothing in the old folder is changed."""
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
OLD = HERE.parent / "cardboard_shorts_automation"


def main():
    env = HERE / ".env"
    if not env.exists():
        new = (HERE / ".env.example").read_text("utf-8"); old = (OLD / ".env").read_text("utf-8") if (OLD / ".env").exists() else ""
        for k in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "ANTHROPIC_API_KEY"):
            m = re.search(rf"^{k}=(.+)$", old, re.M)
            if m and m[1].strip(): new = re.sub(rf"^{k}=.*$", lambda _: f"{k}={m[1].strip()}", new, flags=re.M); print(f"Reused {k} from the old project")
        env.write_text(new, encoding="utf-8")
    if (OLD / "client_secrets.json").exists() and not (HERE / "client_secrets.json").exists(): shutil.copy2(OLD / "client_secrets.json", HERE); print("Reused your Google project")
    for d in sorted((OLD / "ready_to_post").glob("0[12]_*")) if OLD.exists() else []:
        to = HERE / "channels" / "cardboard_kids" / "ready_to_post" / d.name
        if to.exists(): continue
        video = d / "video_new_ending.mp4" if (d / "video_new_ending.mp4").exists() else d / "video.mp4"; t = (d / "upload_text.txt").read_text("utf-8")
        part = lambda a, b: t.split(a + "\n", 1)[1].split("\n\n" + b + "\n", 1)[0].strip()
        to.mkdir(parents=True); shutil.copy2(video, to / "video.mp4"); shutil.copy2(d / "upload_text.txt", to)
        (to / "episode.json").write_text(json.dumps({"title": part("TITLE", "DESCRIPTION"), "description": part("DESCRIPTION", "TAGS"), "tags": [x.strip() for x in part("TAGS", "AUDIENCE").split(",")], "made_for_kids": True}, indent=1, ensure_ascii=False), encoding="utf-8")
        print("Copied the finished video", d.name)


if __name__ == "__main__":
    main()
