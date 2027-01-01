"""Paths, shared settings (.env) and one Channel per folder in channels/."""
import os
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent.parent
load_dotenv(BASE / ".env")
MODELS, RECIPES, CHANNELS, STATE = BASE / "models", BASE / "recipes", BASE / "channels", BASE / "state"
STATE.mkdir(exist_ok=True)


def env(name, default=""):
    return (os.getenv(name) or default).strip()


LLM = env("LLM", "claude_cli")                      # claude_cli | anthropic | ollama
CLAUDE_MODEL = env("CLAUDE_MODEL", "sonnet")
OLLAMA_MODEL = env("OLLAMA_MODEL", "qwen3:8b")
AI_REVIEW = env("AI_REVIEW", "on") == "on"
RENDER_WORKERS = env("RENDER_WORKERS", "2")
TG_TOKEN, TG_CHAT = env("TELEGRAM_BOT_TOKEN"), env("TELEGRAM_CHAT_ID")
CLIENT_SECRETS, PENDING = BASE / "client_secrets.json", STATE / "pending.json"
KEEP_RUNS_DAYS = 14


@dataclass
class Channel:
    id: str
    name: str
    studio: str                                     # cardboard | gameplay
    recipe: str                                     # a file in recipes/
    topics: list = field(default_factory=lambda: ["ideas", "trends", "results", "calendar"])
    make_at: str = "18:00"
    publish: str = "folder"                         # folder | youtube
    approval: str = "ask"                           # ask | veto | auto
    veto_hours: float = 3
    privacy: str = "public"
    audience: str = "auto"                          # auto | manual = uploads as private and you answer YouTube's kids question in YouTube Studio
    category: str = "1"
    region: str = "IN"
    tags: list = field(default_factory=list)
    skip_words: list = field(default_factory=list)  # tags and #hashtags with these words are left out
    look: str = ""                                  # cardboard only: "handmade" writes new scripts for the handmade look
    about: str = ""                                 # one or two sentences the writer sees
    narrator: str = ""                              # voice, empty = the studio's own
    game_sound: float = 0.0                         # gameplay only: 0 is silent, 0.2 is quiet

    @property
    def manual(self): return self.audience == "manual"
    @property
    def posts_as(self): return "private" if self.manual else self.privacy
    @property
    def dir(self): return CHANNELS / self.id

    def sub(self, name):
        d = self.dir / name
        d.mkdir(parents=True, exist_ok=True)
        return d

    @property
    def runs(self): return self.sub("runs")
    @property
    def ready(self): return self.sub("ready_to_post")
    @property
    def review(self): return self.sub("needs_review")
    @property
    def state(self): return self.sub("state")
    @property
    def history(self): return self.state / "history.json"
    @property
    def season(self): return self.state / "season.json"
    @property
    def token(self): return self.state / "youtube_token.json"
    @property
    def youtube(self): return self.state / "youtube_channel.json"

    def set(self, key, value):
        """Changes one line of channel.toml and keeps the comments."""
        f = self.dir / "channel.toml"; s = f.read_text("utf-8")
        s, n = re.subn(rf'^{key}(\s*)=(\s*)"[^"]*"', lambda m: f'{key}{m[1]}={m[2]}"{value}"', s, flags=re.M)
        f.write_text(s if n else s.rstrip("\n") + f'\n{key} = "{value}"\n', encoding="utf-8"); setattr(self, key, value)


ALLOWED = {"studio": ("cardboard", "gameplay"), "publish": ("folder", "youtube"), "approval": ("ask", "veto", "auto"), "privacy": ("public", "unlisted", "private"), "audience": ("auto", "manual")}


def channel(cid):
    f = CHANNELS / cid / "channel.toml"
    if not f.exists():
        raise SystemExit(f"There is no channel called '{cid}'. You have: {', '.join(all_ids())}")
    try:
        d = tomllib.loads(f.read_text("utf-8-sig")); c = Channel(id=cid, **d)
    except (tomllib.TOMLDecodeError, TypeError) as e:
        raise SystemExit(f"{f} has a mistake: {e}")
    for k, ok in ALLOWED.items():
        if getattr(c, k) not in ok: raise SystemExit(f"{f}: {k} must be one of {', '.join(ok)}")
    if not (RECIPES / f"{c.recipe}.md").exists(): raise SystemExit(f"{f}: there is no recipes/{c.recipe}.md")
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", c.make_at): raise SystemExit(f"{f}: make_at must look like 15:00")
    return c


def all_ids():
    return sorted(p.parent.name for p in CHANNELS.glob("*/channel.toml"))


def studio(c):
    import importlib
    return importlib.import_module(f"studios.{c.studio}.studio")
