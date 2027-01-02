"""Writes the word lists and examples in docs/for_ai again, asked from the engines themselves.
Run it after something was added to the studio:  venv\\Scripts\\python docs\\update_ai_files.py"""
import contextlib
import io
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from studios.blocks import screenplay as S
from studios.cardboard.workshop import script as W

OUT = ROOT / "docs" / "for_ai"


def roblox():
    v, t = S.words(), io.StringIO()
    with contextlib.redirect_stdout(t): S.show()
    text = t.getvalue().split("\nThe spots of one place")[0]
    people = "\n".join(f"- {k}: " + ", ".join(f"{a} {b}" for a, b in p.items() if a in ("style", "hair", "top", "jacket", "suit", "pants")) for k, p in v["looks"].items())
    spots = "\n".join(f"- {k}: {', '.join(p['spots'])}" + (" (has stairs)" if p["stairs"] else "") for k, p in v["places"].items())
    return f"""# Words the 3D studio understands

Use only these words. Any other word is an error.

{text}

These actions need "to": "name"
  {', '.join(v['needs_other'])}

## How the ready-made people look

{people}

## Spots in each place (for "at" and "to")

{spots}
"""


def main():
    (OUT / "roblox" / "2_words.md").write_text(roblox(), "utf-8")
    (OUT / "cardboard" / "2_words.md").write_text("# Words the cardboard studio understands\n\nUse only these words. Any other word is an error.\n\n" + W.describe() + "\n", "utf-8")
    shutil.copy2(ROOT / "channels/roblox/films/23_two_lunches/story.json", OUT / "roblox" / "3_example_story.json")
    shutil.copy2(W.HERE / "example.json", OUT / "cardboard" / "3_example_scenes.json")
    print("Updated", OUT)


if __name__ == "__main__": main()
