"""Music writer and the final mix for 3D films. A film's own sound.py can use everything here and in core/sound.py."""
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

from core.sound import SR, Fx, bells, boing, knock, osc, pop, puff, render_midi, slide, whoosh, write_midi  # noqa: F401

r = np.random.RandomState(7)
CH = {'I': [0, 4, 7], 'V': [7, 11, 14], 'vi': [9, 12, 16], 'IV': [5, 9, 12], 'ii': [2, 5, 9], 'iii': [4, 7, 11], 'i': [0, 3, 7], 'VI': [8, 12, 15], 'iv': [5, 8, 12], 'v': [7, 10, 14], 'VII': [10, 14, 17]}
class M:
    def __init__(s, root): s.root, s.tr = root, {}
    def n(s, prog, t, d, note, v): s.tr.setdefault(prog, []).append((t * 2, d * 2, int(np.clip(note, 20, 108)), int(np.clip(v, 1, 120))))
    def bars(s, t0, t1, ch, L=2.0):
        t, i = t0, 0
        while t < t1 - .05: yield t, min(L, t1 - t), CH[ch[i % len(ch)]], i; t += L; i += 1
    def pad(s, t0, t1, ch, prog=48, v=62, up=0, L=2.0):
        for t, d, c, i in s.bars(t0, t1, ch, L): [s.n(prog, t, d, s.root + x + up, v) for x in c]
    def arp(s, t0, t1, ch, prog=0, v=70, step=.25, up=12, L=2.0):
        for t, d, c, i in s.bars(t0, t1, ch, L):
            for k in range(int(round(d / step))): q = [0, 1, 2, 1][k % 4]; s.n(prog, t + k * step, step * 1.6, s.root + c[q] + up + (12 if k % 8 == 6 else 0), v - (k % 2) * 12)
    def strum(s, t0, t1, ch, prog=24, v=72, L=2.0):
        for t, d, c, i in s.bars(t0, t1, ch, L):
            for k in range(int(round(d / .5))): [s.n(prog, t + k * .5 + .25 + .008 * j, .18, s.root + x + 12, v) for j, x in enumerate(c)]
    def bass(s, t0, t1, ch, prog=32, v=92, pat=(0, 1), L=2.0):
        for t, d, c, i in s.bars(t0, t1, ch, L):
            for p in pat:
                if p < d - .05: s.n(prog, t + p, .4, s.root - 24 + c[0] % 12 + (7 if p % 1 else 0), v)
    def drums(s, t0, t1, v=80, k4=False, snare=True, hat=True):
        t, k = t0, 0
        while t < t1 - .05:
            if k % 4 == 0 or k4 and k % 2 == 0: s.n('drums', t, .1, 36, v + 10)
            if snare and k % 4 == 2: s.n('drums', t, .1, 39, v); s.n('drums', t, .1, 38, v - 25)
            if hat: s.n('drums', t, .1, 42 if k % 2 == 0 else 70, v - 32)
            t += .25; k += 1
    def mel(s, t0, t1, prog, v=95, up=24, notes=(), beat=.25):
        t = t0
        while t < t1 - .1:
            for d, x in notes:
                if t >= t1 - .1: break
                if x is not None: s.n(prog, t, d * beat * .95, s.root + x + up, v)
                t += d * beat
    def end(s, t, prog=0, v=95): [s.n(p, t, 1.2, s.root + x, v) for p, x in ((prog, 0), (prog, 4), (prog, 7), (9, 24), (32, -24))]; s.n('drums', t, .1, 49, 60)
    def render(s, folder):
        vol = {48: 78, 49: 78, 52: 84, 89: 74, 32: 100, 33: 100, 'drums': 86, 24: 78, 9: 84, 61: 88, 58: 96}; ks = list(s.tr); p = folder / 'music.mid'
        write_midi(p, [(k, vol.get(k, 98), 64 + (i % 3 - 1) * 22 if k not in (32, 33, 'drums') else 64, s.tr[k]) for i, k in enumerate(ks)]); a = render_midi(p); return a / np.abs(a).max()
HOOK = [(2, 4), (1, 7), (1, 9), (2, 7), (2, 4), (2, 2), (1, 4), (1, 2), (4, 0), (2, 9), (1, 7), (1, 4), (2, 7), (2, 12), (2, 11), (1, 9), (1, 7), (4, 7)]


T_ = lambda d: np.arange(int(d * SR)) / SR
thud = lambda f=58, d=.5: osc(f * (1 + 1.2 * np.exp(-T_(d) * 30))) * np.exp(-T_(d) * 8)
riser = lambda x, d: (x.noise(d, 600, 5000) * .5 + slide(200, 1500, d) * .3) * (T_(d) / d)[:int(d * SR)] ** 2


def load(folder):
    env = dict(globals())
    if (folder / "sound.py").exists(): exec(compile((folder / "sound.py").read_text("utf-8"), str(folder / "sound.py"), "exec"), env)
    return env


def mix(tl, folder, work):
    """Returns the film's sound: music ducks under the voices."""
    env, n = load(folder), int(tl["duration"] * SR); S = {s["id"]: s for s in tl["shots"]}; T = {k: (s["t0"], s["t1"]) for k, s in S.items()}
    from studios.blocks import autosound as auto               # a film without sound.py, or with only half of it, gets the rest by itself
    mu = (env["music"](T, lambda k: T[k][0], ["I", "V", "vi", "IV"]) if "music" in env else auto.music(tl["shots"], folder.name, tl.get("cast"), tl.get("sets"))).render(work)[:n]; mu = np.pad(mu, ((0, n - len(mu)), (0, 0))); mu = mu if "music" in env else auto.balance(mu, tl, SR); x = Fx(n, work)
    P = lambda k, a, u, g=.5, p=0.: x.put(a, S[k]["t0"] + u, g, p)
    say = lambda k, i: S[k]["say"][i]["t"] - S[k]["t0"]; fin = lambda k, i: say(k, i) + S[k]["say"][i]["len"]
    steps = lambda k, a, b, st, g=.22: [P(k, knock(x, 150 + 40 * (j % 2)), q, g) for j, q in enumerate(np.arange(a, b, st))]
    if "sfx" in env: env["sfx"](S, x, P, say, fin, steps, [84, 88, 91, 96, 100, 103], [96, 100, 103, 108])
    else: auto.sfx(tl["shots"], auto.cues(work), x, P, (tl.get("cast"), tl.get("sets")))
    v = np.zeros((n, 2))
    for s in tl["shots"]:
        for q in s["say"]: a = sf.read(work / q["file"], always_2d=True)[0]; i = int(q["t"] * SR); a = a / np.sqrt((a[np.abs(a) > .02] ** 2).mean()) * .15; e = min(n, i + len(a)); v[i:e] += a[:e - i]
    v = sosfilt(butter(2, 110, "high", fs=SR, output="sos"), v, axis=0); w = int(.22 * SR); env_ = fftconvolve((np.abs(v[:, 0]) > .02).astype(float), np.ones(w) / w, "same").clip(0, 1); d = np.minimum(1, env_ * 1.6)[:, None]
    o = mu * .42 * (1 - .66 * d) + np.tanh(x.bus) * .34 * (1 - .4 * d) + v; k = int(.05 * SR); o[-k:] *= np.linspace(1, 0, k)[:, None]; return o
