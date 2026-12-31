"""Messages to your phone. Only your own chat can press the buttons."""
import re

import requests

from core import config as C
from core.store import load, save

OFFSET = C.STATE / "telegram_offset.json"


def ready():
    return bool(C.TG_TOKEN and C.TG_CHAT)


def call(method, files=None, token=None, **data):
    try:
        r = requests.post(f"https://api.telegram.org/bot{token or C.TG_TOKEN}/{method}", data=data if files else None, json=None if files else data, files=files, timeout=180).json()
    except requests.RequestException as e:                  # the address contains the token, so never print the error itself
        raise RuntimeError(f"Telegram can't be reached ({type(e).__name__})") from None
    if not r.get("ok"):
        raise RuntimeError(f"Telegram said: {r.get('description')}")
    return r["result"]


def say(text):
    """Best effort: a phone message must never stop a video."""
    if ready():
        try:
            call("sendMessage", chat_id=C.TG_CHAT, text=text[:4000], disable_web_page_preview=True)
        except RuntimeError as e:
            print(e)


def buttons(pid):
    import json
    return json.dumps({"inline_keyboard": [[{"text": "✅ Post now", "callback_data": f"yes:{pid}"}, {"text": "❌ Reject", "callback_data": f"no:{pid}"}]]})


def send_video(video, caption, pid):
    from core.tools import ff
    small = video.parent / "phone.mp4"                       # bots can send 50 MB at most
    ff("-i", video, "-vf", "scale=540:-2", "-c:v", "libx264", "-crf", "27", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", small)
    try:
        with small.open("rb") as f:
            call("sendVideo", files={"video": ("episode.mp4", f, "video/mp4")}, chat_id=C.TG_CHAT, caption=caption[:1000], supports_streaming="true", reply_markup=buttons(pid))
    finally:
        small.unlink(missing_ok=True)


def say_long(text):
    """Splits a long list at line ends, because one message holds 4000 characters."""
    part = ""
    for line in text.split("\n"):
        if part and len(part) + len(line) > 3800: say(part); part = ""
        part += line + "\n"
    if part.strip(): say(part.rstrip())


def menu(commands):
    """Shows the commands behind the Menu button in the chat."""
    call("setMyCommands", commands=[{"command": k, "description": v} for k, v in commands.items()])


def presses():
    """What you did since the last check: button presses as (yes/no, id), and the messages you typed."""
    out, typed, off = [], [], load(OFFSET, 0)
    for u in call("getUpdates", offset=off, timeout=0, allowed_updates=["callback_query", "message"]):
        off = u["update_id"] + 1; q = u.get("callback_query"); m = u.get("message") or {}
        if m.get("text") and str(C.TG_CHAT) == str(m.get("from", {}).get("id")) == str(m.get("chat", {}).get("id")): typed.append(m["text"])      # nobody else can give commands
        if q and str(q["from"]["id"]) == str(C.TG_CHAT) and ":" in (q.get("data") or ""):
            out.append(tuple(q["data"].split(":", 1)))
            try:
                call("answerCallbackQuery", callback_query_id=q["id"], text="Got it")
            except RuntimeError:
                pass                                        # presses older than a few minutes can't be answered, but still count
    save(OFFSET, off)
    return out, typed


def setup():
    from getpass import getpass
    env = C.BASE / ".env"; text = env.read_text("utf-8") if env.exists() else ""
    token = C.TG_TOKEN or getpass("Paste the bot token from @BotFather (it stays hidden), then press Enter: ").strip()
    name = call("getMe", token=token)["username"]
    input(f"Open https://t.me/{name} on your phone, press Start, send it any message, then press Enter here: ")
    chats = {m["message"]["chat"]["id"]: m["message"]["chat"].get("first_name", "") for m in call("getUpdates", token=token) if m.get("message", {}).get("chat", {}).get("type") == "private"}
    if not chats:
        print("No message arrived. Send the bot a message and run this again."); return 1
    chat, who = list(chats.items())[-1]
    if input(f"Found {who} ({chat}). Is that you? y/n: ").strip().lower() != "y":
        return 1
    for k, v in (("TELEGRAM_BOT_TOKEN", token), ("TELEGRAM_CHAT_ID", str(chat))):
        text = re.sub(rf"^{k}=.*$", lambda _: f"{k}={v}", text, flags=re.M) if re.search(rf"^{k}=", text, re.M) else text.rstrip("\n") + f"\n{k}={v}\n"
    env.write_text(text, encoding="utf-8")
    call("sendMessage", token=token, chat_id=chat, text="Shorts Studio is connected. You'll hear from me after every video. 🎬")
    print("Connected. Check your phone for the test message."); return 0
