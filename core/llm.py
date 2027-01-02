"""The only place that talks to an AI model."""
import base64
import json
import re
import shutil
import subprocess
import tempfile
import urllib.request

from core import config as C


def ask(prompt, images=()):
    if C.LLM == "ollama":
        if images: raise RuntimeError("Ollama can't look at pictures here. Use LLM=claude_cli or LLM=anthropic for this")
        body = {"model": C.OLLAMA_MODEL, "prompt": prompt, "stream": False, "format": "json", "options": {"num_ctx": max(16384, len(prompt) // 3 + 7000), "temperature": .8}}
        req = urllib.request.Request("http://127.0.0.1:11434/api/generate", json.dumps(body).encode(), {"Content-Type": "application/json"})
        return json.load(urllib.request.urlopen(req, timeout=900))["response"]
    if C.LLM == "anthropic":
        from anthropic import Anthropic
        pics = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(p.read_bytes()).decode()}} for p in images]
        r = Anthropic().messages.create(model="claude-sonnet-5-6" if C.CLAUDE_MODEL == "sonnet" else C.CLAUDE_MODEL, max_tokens=16000, messages=[{"role": "user", "content": pics + [{"type": "text", "text": prompt}]}])
        return "".join(b.text for b in r.content if b.type == "text")
    exe = shutil.which("claude")
    if not exe: raise RuntimeError("Claude Code isn't installed or isn't on PATH")
    cmd = [exe, "-p", "--model", C.CLAUDE_MODEL, "--output-format", "json", "--no-session-persistence"]
    if images:                                      # Claude Code opens pictures with its Read tool; nothing else is allowed
        cmd += ["--tools", "Read", "--allowedTools", "Read", "--add-dir", str(images[0].parent)]
        prompt = "First open these pictures with the Read tool: " + ", ".join(map(str, images)) + "\n\n" + prompt
    else:
        cmd += ["--tools", ""]
    r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900, cwd=tempfile.gettempdir())       # outside the project, so the writer never reads CLAUDE.md
    try: d = json.loads(r.stdout)
    except ValueError: d = {"is_error": True, "result": (r.stderr or r.stdout)[:400]}
    if r.returncode or d.get("is_error"):
        raise RuntimeError(f"Claude Code couldn't answer. Open it once and check you're signed in and within your limit. It said: {str(d.get('result') or r.stderr)[:300]}")
    return d["result"]


def ask_json(prompt, check, images=(), tries=4, what="draft"):
    """Asks until `check(data)` returns no problems. Returns the data."""
    base, bad = prompt, []
    for n in range(1, tries + 1):
        text = ask(prompt, images)
        try:
            m = re.search(r"\{.*\}", text, re.S); data = json.loads(m.group(0)) if m else None; bad = check(data) if data else ["there was no JSON in the reply"]
        except ValueError as e: bad = [f"invalid JSON: {e}"]
        if not bad: return data
        print(f"  {what} {n} needs fixes: {'; '.join(bad[:4])}", flush=True)
        prompt = f"{base}\n\nYour last answer:\n{text}\n\nFix these problems and send the whole corrected JSON:\n- " + "\n- ".join(bad[:15])
    raise RuntimeError(f"The writer couldn't produce a valid {what}: {'; '.join(bad[:3])}")
