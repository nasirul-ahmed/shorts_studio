"""Sign-in and upload. Every channel folder is tied to exactly one YouTube channel, checked before each upload."""
import json
import os

from core import config as C
from core.store import load, save

ROOT = "https://www.googleapis.com/auth/"
NEEDS = {"upload": ROOT + "youtube.upload", "readonly": ROOT + "youtube.readonly", "analytics": ROOT + "yt-analytics.readonly"}

TODO = "Next: open YouTube Studio > Content, answer the made for kids question, then set it to Public."


def granted(c):
    return (load(c.token) or {}).get("scopes") or []


def credentials(c, need="upload"):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    have = granted(c)
    if NEEDS[need] not in have: raise PermissionError(f"{c.name} isn't signed in to YouTube with '{need}' permission. Run: studio login {c.id}")
    k = Credentials.from_authorized_user_file(str(c.token), have)
    if not k.valid: k.refresh(Request()); save(c.token, {**json.loads(k.to_json()), "scopes": have})
    return k


def service(k):
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=k, cache_discovery=False)


def who(k):
    x = service(k).channels().list(part="snippet", mine=True).execute().get("items", [])
    if not x: raise RuntimeError("That Google account has no YouTube channel")
    return {"id": x[0]["id"], "title": x[0]["snippet"]["title"]}


def login(c):
    from google_auth_oauthlib.flow import InstalledAppFlow
    if not C.CLIENT_SECRETS.exists(): raise SystemExit("client_secrets.json is missing from the project folder. See README, part 2")
    os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"
    print(f"Your browser opens now. Choose the YouTube channel for '{c.name}' and tick every box.")
    k = InstalledAppFlow.from_client_secrets_file(str(C.CLIENT_SECRETS), list(NEEDS.values())).run_local_server(port=0, prompt="consent select_account")
    have = list(getattr(k, "granted_scopes", None) or k.scopes); missing = [n for n, v in NEEDS.items() if v not in have]
    if missing: raise SystemExit(f"These boxes weren't ticked: {', '.join(missing)}. Run this again and tick everything.")
    y = who(k)
    for other in C.all_ids():
        o = C.channel(other)
        if other != c.id and (load(o.youtube) or {}).get("id") == y["id"]: raise SystemExit(f"'{y['title']}' already belongs to {o.name}. Run this again and choose another YouTube channel.")
    if input(f"\n'{c.name}' will post to the YouTube channel: {y['title']}\nIs that right? y/n: ").strip().lower() != "y": print("Nothing was saved."); return 1
    save(c.token, {**json.loads(k.to_json()), "scopes": have}); save(c.youtube, y); print(f"Done. {c.name} now posts to {y['title']}."); return 0


def upload(c, video, ep, privacy=None):
    from googleapiclient.http import MediaFileUpload
    from core.publish import texts
    if not c.manual and not isinstance(ep.get("made_for_kids"), bool): raise RuntimeError("This video has no audience setting")
    k, mine = credentials(c), load(c.youtube)
    if not mine: raise RuntimeError(f"Run: studio login {c.id}")
    now = who(credentials(c, "readonly"))
    if now["id"] != mine["id"]: raise RuntimeError(f"Stopped: signed in to '{now['title']}', but {c.name} belongs to '{mine['title']}'. Run: studio login {c.id}")
    title, desc, tags = texts(c, ep)
    body = {"snippet": {"title": title, "description": desc, "tags": tags, "categoryId": c.category, "defaultLanguage": "en"}, "status": {"privacyStatus": "private" if c.manual else privacy or c.privacy}}
    if not c.manual: body["status"]["selfDeclaredMadeForKids"] = ep["made_for_kids"]          # manual: nobody sees it until the owner has answered
    req, done = service(k).videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(str(video), chunksize=8 << 20, resumable=True)), None
    while done is None: _, done = req.next_chunk(num_retries=5)
    print(f"On {mine['title']}, set to {done.get('status', {}).get('privacyStatus', 'unknown')}" + (f"\n{TODO}" if c.manual else "")); return f"https://www.youtube.com/shorts/{done['id']}"
