"""Original music (new for every episode), sound effects and the final mix."""
import subprocess
import zlib

import mido
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

from core import config as C
from core.tools import NODE, ff

SR = 48000
CHORDS = {"I": (0, [0, 4, 7]), "IV": (5, [5, 9, 12]), "V": (7, [7, 11, 14]), "vi": (9, [9, 12, 16]), "ii": (2, [2, 5, 9]), "iii": (4, [4, 7, 11])}
LOOPS = [["I", "V", "vi", "IV"], ["I", "IV", "I", "V"], ["I", "vi", "ii", "V"], ["I", "iii", "IV", "V"], ["IV", "I", "ii", "V"], ["I", "ii", "IV", "I"]]
LEAD = [9, 11, 13, 12, 10, 78, 73, 108]      # glockenspiel, vibraphone, xylophone, marimba, music box, whistle, flute, kalimba
COMP = [24, 45, 46, 21, 105]                 # ukulele-like guitar, pizzicato, harp, accordion, banjo


def write_midi(path, tracks):
    m = mido.MidiFile(ticks_per_beat=480); t0 = mido.MidiTrack(); t0.append(mido.MetaMessage("set_tempo", tempo=500000)); m.tracks.append(t0)
    for i, (prog, vol, pan, notes) in enumerate(tracks):
        ch = 9 if prog == "drums" else i if i < 9 else i + 1; tr = mido.MidiTrack(); m.tracks.append(tr)
        if prog != "drums":
            tr.append(mido.Message("program_change", channel=ch, program=prog))
        tr += [mido.Message("control_change", channel=ch, control=7, value=vol), mido.Message("control_change", channel=ch, control=10, value=pan)]
        ev = sorted([(round(b * 480), 1, int(n), int(v)) for b, d, n, v in notes] + [(round((b + d) * 480), 0, int(n), 0) for b, d, n, v in notes]); last = 0
        for t, on, n, v in ev:
            tr.append(mido.Message("note_on" if on else "note_off", channel=ch, note=n, velocity=v, time=t - last)); last = t
    m.save(path)


def render_midi(path):
    out = path.with_suffix(".wav")
    subprocess.run([NODE, str(C.BASE / "studios" / "cardboard" / "engine" / "music_render.mjs"), str(path), str(out), str(C.MODELS / "GeneralUser-GS.sf2")], check=True, capture_output=True)
    return sf.read(out, always_2d=True)[0]


def compose(tl, seed, folder, lead_with=LEAD, comp_with=COMP):
    r = np.random.RandomState(seed); beats = int(round(tl["duration"] * 2)); root = int(r.choice([57, 58, 60, 62, 63])) ; loops = [LOOPS[i] for i in r.permutation(len(LOOPS))[:2]]
    penta = [0, 2, 4, 7, 9]; scale = [root + 12 + o * 12 + p for o in (0, 1) for p in penta]
    motif = [(0, .5), (.5, .5), (1, 1), (2, .5), (2.5, .5), (3, 1)] if r.rand() < .5 else [(0, 1), (1, .5), (1.5, .5), (2, 1), (3, .5), (3.5, .5)]
    steps = [int(x) for x in r.choice([-2, -1, 0, 1, 2], len(motif))]; hush = [(s["t0"] * 2, (s["t0"] + (s["t1"] - s["t0"]) * .55) * 2) for s in tl["shots"] if any(c.get("do") == "sneeze" for c in s.get("cast", []))]
    quiet = lambda b: any(a <= b < z for a, z in hush); lead, comp, bass, drums, pos = [], [], [], [], 5
    for bar in range(0, beats, 4):
        name = loops[(bar // 16) % 2][(bar // 4) % 4]; b0, tri = CHORDS[name]; end = bar + 4 >= beats
        if end:
            b0, tri = CHORDS["I"]
        chord = [root + x for x in tri]; low = root - 24 + b0 if root - 24 + b0 >= 38 else root - 12 + b0
        for (o, d), st in zip(motif, steps):
            b = bar + o
            if b >= beats - 1 or quiet(b) or (bar // 4 % 4 == 3 and o > 2 and r.rand() < .5):
                continue
            pos = int(np.clip(pos + st + (r.rand() < .25) * r.choice([-1, 1]), 0, len(scale) - 1)); n = scale[pos]
            if o in (0, 2):
                n = min((c + 12 * k for c in chord for k in (0, 1, 2)), key=lambda x: abs(x - n))
            lead.append((b, d * .95, n + 12, 98 if o in (0, 2) else 84))
        for k in range(4):
            b = bar + k
            if b >= beats - 1:
                break
            if quiet(b):
                comp.append((b, .2, root - 5 + (b % 2), 70)); continue
            comp += [(b + .5 + .012 * j, .35, n, 84) for j, n in enumerate(chord)]; bass += [(b, .7, low + (7 if k % 2 and name != "V" else 0), 98)] if k % 2 == 0 or r.rand() < .6 else []
            drums += [(b, .1, 36 if k % 2 == 0 else 39, 90), (b, .1, 70, 44), (b + .5, .1, 70, 58)] + ([(b + .5, .1, 54, 50)] if bar >= 8 else [])
    if beats:
        fin = beats - 1; lead.append((fin, .9, root + 36, 105)); comp += [(fin, .9, n, 96) for n in (root, root + 4, root + 7)]; bass.append((fin, .9, root - 12, 100)); drums.append((fin, .1, 49, 66))
    p = folder / "music.mid"; write_midi(p, [(int(r.choice(lead_with)), 112, 64, lead), (int(r.choice(comp_with)), 92, 40, comp), (32, 108, 64, bass), ("drums", 88, 80, drums)])
    a = render_midi(p); return a / np.abs(a).max()


class Fx:
    def __init__(self, n, folder):
        self.bus, self.n, self.r, self.folder, self.cache = np.zeros((n, 2)), n, np.random.RandomState(4), folder, {}

    def put(self, a, t, g=1.0, pan=0.0):
        a = np.asarray(a); a = np.stack([a * min(1, 1 - pan), a * min(1, 1 + pan)], 1) if a.ndim == 1 else a
        i = max(0, round(t * SR)); e = min(self.n, i + len(a))
        if e > i:
            self.bus[i:e] += a[: e - i] * g

    def noise(self, d, lo, hi):
        return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), self.r.randn(int(d * SR)))


T = lambda d: np.arange(int(d * SR)) / SR
osc = lambda f: np.sin(2 * np.pi * np.cumsum(f) / SR)


def pop(f=500, d=.09): t = T(d); return osc(f + f * 1.6 * t / d) * np.exp(-t * 38) * np.minimum(1, t * 900)
def boing(f=150, d=.6): t = T(d); m = f * (1 + .9 * np.exp(-t * 7)) * (1 + .16 * np.sin(2 * np.pi * 13 * t * (1 + t))); return (osc(m) + .4 * osc(2 * m)) * np.exp(-t * 5) * np.minimum(1, t * 300)
def slide(a, b, d): t = T(d); k = t / d; f = a * (b / a) ** k * (1 + .012 * np.sin(2 * np.pi * 7 * t)); return (osc(f) + .15 * osc(2 * f)) * np.sin(np.pi * np.minimum(1, k + .02)).clip(0) ** .5
def whoosh(x, d=.5): t = T(d); return x.noise(d, 400, 3500) * np.sin(np.pi * t / d) ** 2
def knock(x, f=190): t = T(.12); return (osc(f * np.ones_like(t)) + .5 * x.noise(.12, 300, 1800)) * np.exp(-t * 45)
def puff(x, d=.5): t = T(d); return x.noise(d, 200, 5200) * np.exp(-t * 8) * np.minimum(1, t * 200)


def bells(x, notes, step):
    key = (tuple(notes), step)
    if key not in x.cache:
        p = x.folder / f"bells{len(x.cache)}.mid"; write_midi(p, [(9, 120, 64, [(i * step * 2, .5, n, 100) for i, n in enumerate(notes)])]); a = render_midi(p); x.cache[key] = a / np.abs(a).max()
    return x.cache[key]


def make_sound(tl, title, folder, effects, bed=None, **style):
    n = int(tl["duration"] * SR); music = compose(tl, zlib.crc32(title.encode()), folder, **style)[:n]; music = np.pad(music, ((0, n - len(music)), (0, 0)))
    voice = np.zeros((n, 2))
    for s in tl["shots"]:
        for q in s["say"]:
            a = sf.read(folder / q["file"], always_2d=True)[0]; i = int(q["t"] * SR); e = min(n, i + len(a)); voice[i:e] += a[: e - i]
    voice = sosfilt(butter(2, 110, "high", fs=SR, output="sos"), voice, axis=0); win = int(.22 * SR)
    env = fftconvolve((np.abs(voice[:, 0]) > .02).astype(float), np.ones(win) / win, "same").clip(0, 1); duck = np.minimum(1, env * 1.6)[:, None]
    mix = music * .5 * (1 - .68 * duck) + effects(tl, n, folder) * .4 * (1 - .45 * duck) + voice + (0 if bed is None else np.pad(bed[:n], ((0, max(0, n - len(bed))), (0, 0))) * (1 - .6 * duck)); f = int(.12 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
    raw, out = folder / "mix_raw.wav", folder / "mix.wav"; sf.write(raw, np.tanh(mix * 1.1), SR)
    ff("-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", out)
    return out
