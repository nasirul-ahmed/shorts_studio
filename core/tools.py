import os
import re
import shutil
import subprocess

import imageio_ffmpeg

FFMPEG = shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()
os.environ["FFMPEG"] = FFMPEG                       # the cardboard renderer reads this
NODE = shutil.which("node") or "node"
X264 = ["-c:v", "libx264", "-crf", "20", "-preset", "fast", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


def ff(*args, cwd=None):
    r = subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error", *map(str, args)], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode: raise RuntimeError(f"FFmpeg failed: {r.stderr[-600:]}")


def probe(path):
    """(seconds, width, height, has sound)"""
    log = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    d, v = re.search(r"Duration: (\d+):(\d+):([\d.]+)", log), re.search(r"Video:.*? (\d{2,5})x(\d{2,5})", log)
    if not d or not v: raise RuntimeError(f"{path} isn't a video FFmpeg can read")
    return int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), int(v[1]), int(v[2]), "Audio:" in log
