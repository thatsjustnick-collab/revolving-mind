"""Original music for Reels, played by real recorded instruments (tools/band, all public domain CC0), plus sound effects.

make(path, scenes, mood, bpm) where scenes = [{"kind", "start", "dur", "events": [seconds], "sound": name}]
Moods: bright, cool, warm, pulse, skip.  Hook sounds: ring, paper, powerdown, typing, loading, knock, ding, none.
"""
import wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)
MOODS = {"bright": (112,), "cool": (104,), "warm": (96,), "pulse": (120,), "skip": (112,)}  # beats per minute. SONGS below has the notes.
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
T = lambda d: np.arange(int(d * SR)) / SR

def band(x, lo=0, hi=22050):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 1 / (1 + (f / hi) ** 6)
    if lo: g *= 1 - 1 / (1 + (f / lo) ** 6)
    return np.fft.irfft(X * g, len(x))

def ends(x, a=.003, r=.02):
    n, m = int(a * SR), int(r * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x

def keys(m, d=1.6):
    t = T(d); f = hz(m)
    x = np.sin(2 * np.pi * f * t + 1.1 * np.exp(-5 * t) * np.sin(2 * np.pi * f * t)) + .16 * np.exp(-9 * t) * np.sin(2 * np.pi * 4 * f * t)
    return ends(x * np.exp(-2.1 * t), .006, .12)

def pluck(m, d=.7):
    t = T(d); f = hz(m)
    return ends(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.2 * np.exp(-t * (5 + 3 * k)) for k in range(1, 8) if f * k < 14000), .002, .05)

def bass(m, d):
    t = T(d); f = hz(m)
    x = np.sin(2 * np.pi * f * t) + .45 * np.sin(4 * np.pi * f * t) + .2 * np.sin(6 * np.pi * f * t)
    return ends(np.tanh(1.4 * x) * np.exp(-1.6 * t), .006, .04)

def kick():
    t = T(.32); return ends(np.sin(2 * np.pi * (46 * t + 74 * (1 - np.exp(-34 * t)) / 34)) * np.exp(-11 * t) + .25 * band(rng.standard_normal(len(t)), 1500, 6000) * np.exp(-190 * t), .001, .03)

def clap():
    t = T(.24); e = sum(np.where(t >= o, np.exp(-(t - o) * k), 0) for o, k in ((0, 160), (.011, 160), (.022, 24))); return ends(band(rng.standard_normal(len(t)), 900, 7500) * e, .001, .03)

def hat(d=.06):
    t = T(d); return ends(band(rng.standard_normal(len(t)), 7000, 15000) * np.exp(-t * 5 / d), .001, .01)

def whoosh(d=.55):
    t = T(d); n = rng.standard_normal(len(t)); u = t / d; lo, mid, hi = band(n, 200, 900), band(n, 700, 2600), band(n, 2200, 8000)
    e = np.sin(np.pi * u ** .8) ** 2; return ends((lo * (1 - u) + mid * np.sin(np.pi * u) + hi * u * .8) * e, .02, .05)

def pop(f=520):
    t = T(.13); return ends(np.sin(2 * np.pi * (f * t + 420 * t ** 2 * 4)) * np.exp(-32 * t), .002, .02)

def tick(f=1900):
    t = T(.03); return ends(np.sin(2 * np.pi * f * t) * np.exp(-170 * t), .001, .005)

def ding(m=84):
    t = T(1.3); return ends(sum(a * np.sin(2 * np.pi * hz(m) * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 4), (2.01, .4, 6), (3.9, .16, 11))), .002, .1)

def hook(name, d):
    """Returns [(seconds, sound, gain, pan)] for the opening scene."""
    if name == "ring":
        t = T(.62); w = np.where(np.sin(2 * np.pi * 21 * t) > 0, 1, 0.0); w = np.convolve(w, np.ones(90) / 90, "same")
        r = ends((np.sin(2 * np.pi * 1318 * t) * w + np.sin(2 * np.pi * 1046 * t) * (1 - w) + .2 * np.sin(2 * np.pi * 2637 * t) * w) * .8, .01, .06)
        return [(.12, r, .3, 0), (.86, r, .3, 0)] + ([(1.95, r, .2, 0)] if d > 2.9 else [])
    if name == "paper":
        def p(i):
            t = T(.16); n = rng.standard_normal(len(t)); return ends(band(n, 500, 5200) * (np.exp(-60 * t) + .35 * np.exp(-((t - .05) / .012) ** 2)) + .9 * np.sin(2 * np.pi * (150 - 12 * i) * t) * np.exp(-48 * t), .001, .02)
        return [(.3 + .15 * i, p(i % 4), .42, (-.35, .35, -.25, .3)[i % 4]) for i in range(14)]
    if name == "powerdown":
        t = T(1.35); f = 210 * np.exp(-1.5 * t) + 26; ph = 2 * np.pi * np.cumsum(f) / SR
        x = sum(np.sin(k * ph) / k for k in (1, 2, 3, 5)) * np.exp(-1.0 * t) + .25 * band(rng.standard_normal(len(t)), 300, 2400) * np.exp(-2.4 * t)
        q = [(1.5 + .3 * i, pop(760 - 110 * i), .22, (-.3, 0, .3)[i]) for i in range(3)]
        return [(.14, ends(x, .02, .1), .36, 0)] + q
    if name == "typing":
        k = [(.16 + .075 * i + rng.uniform(0, .022), ends(band(rng.standard_normal(1300), 1400, 7000) * np.exp(-np.arange(1300) / 210), .001, .005), .3, rng.uniform(-.2, .2)) for i in range(13)]
        return k + [(1.3, ding(81), .24, 0), (1.44, pop(480), .25, 0), (1.62, pop(560), .25, 0), (1.8, pop(640), .25, 0)]
    if name == "knock":
        t = T(.2); x = ends(np.sin(2 * np.pi * 170 * t) * np.exp(-34 * t) + .5 * band(rng.standard_normal(len(t)), 300, 1800) * np.exp(-70 * t), .001, .02)
        return [(.2 + .2 * i, x, .6, 0) for i in range(3)]
    if name == "loading":  # three hopeful dots, over and over, each time lower and slower, then giving up
        t = T(.55); f = 330 * np.exp(-1.6 * t) + 70; sad = ends((np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * np.exp(-3.2 * t), .01, .1)
        return [(.15 + r * .95 + i * (.17 + .03 * r), pluck(76 - 4 * r + 2 * i, .5), .3, (-.3, 0, .3)[i]) for r in range(3) for i in range(3)] + [(2.72, sad, .4, 0)]
    if name == "ding": return [(.2, ding(84), .32, 0), (.42, ding(88), .28, 0)]
    return []


# ---------------------------------------------------------------- the band
from functools import lru_cache
from pathlib import Path
import soundfile as sf
BAND = Path(__file__).resolve().parent / "band"

@lru_cache(None)
def keysof(inst):
    d = {}
    for f in sorted(BAND.glob(f"{inst}-*.ogg")): d.setdefault(round(int(f.stem.split("-")[1]) / 100), []).append(f)
    return d

@lru_cache(None)
def wavof(f): return sf.read(f)[0]

@lru_cache(None)
def played(inst, midi, k, dur):
    """One recorded note, moved from the nearest recorded pitch, held for dur seconds."""
    K = keysof(inst); near = min(K, key=lambda m: (abs(m - midi), m)); f = K[near][k % len(K[near])]; x = wavof(f); r = 2 ** ((midi - int(f.stem.split("-")[1]) / 100) / 12)
    x = np.interp(np.arange(0, len(x) - 2, r), np.arange(len(x)), x); n = min(len(x), int((dur + .09) * SR)); x = x[:n].copy(); m = min(n, int(.09 * SR)); x[-m:] *= np.linspace(1, 0, m) ** 1.5; return x

@lru_cache(None)
def drum(name, k):
    fs = sorted(BAND.glob(f"_{name}-*.ogg")); return wavof(fs[k % len(fs)])

N = {n: i for i, n in enumerate("C Db D Eb E F Gb G Ab A Bb B".split())}
def P(s):
    """'E5' to a MIDI number (C4 is 60)."""
    return 12 * (int(s[-1]) + 1) + N[s[:-1]]

def seq(text):
    """'0:E5:2 6:G5' to [(step, midi, length in steps)]. 16 steps to a bar; steps past 15 run into the next bar."""
    return [(int(a[0]), P(a[1]), float(a[2]) if len(a) > 2 else 1.6) for a in (w.split(":") for w in text.split())]

# Each song: swing (0 straight), 4 bars of bass, chords (piano voicings and the steps they're struck), drums, and two melodies.
SONGS = {
 # upbeat soul in C: C6, A7, Dm7, G7
 "bright": dict(swing=.1, bass="ebass", bg=.62, line=["0:C2:2 3:C2 4:E2:2 6:G2:2 8:A2:2 10:G2 11:A2 12:G2:2 14:E2:2", "0:A1:2 3:A1 4:Db2:2 6:E2:2 8:Gb2:2 10:E2 11:Gb2 12:E2:2 14:Db2:2", "0:D2:2 3:D2 4:F2:2 6:A2:2 8:C3:2 10:A2 11:C3 12:A2:2 14:F2:2", "0:G1:2 3:G1 4:B1:2 6:D2:2 8:F2:2 10:D2 11:F2 12:D2:2 14:B1:2"],
  chords=["E4 G4 A4 C5", "E4 G4 A4 Db5", "F4 A4 C5 E5", "F4 A4 B4 D5"], keys="piano", hit=[(2, 1.2), (6, 1.2), (10, 1.2), (13, 1), (14, 1.4)], kg=.2,
  kick=[0, 3, 8, 11], snare=[4, 12], ghost=[7, 9, 15], hat=range(0, 16, 2), open=[14], tamb=[4, 12], shaker=False,
  lead="trumpet", under="trombone", lg=.3, A=["", "4:E5 6:G5 8:A5:2.6", "", "4:D5 6:F5 8:G5:2.6 12:B4 14:D5"], B=["0:E5:2.4 3:G5 6:A5:2.4 10:G5 12:E5:2.6", "0:E5:2.4 3:G5 6:A5:2.4 10:G5 12:E5 14:Db5", "0:D5:2.4 3:F5 6:A5:2.4 10:F5 12:D5:2.6", "0:B4 2:D5 4:F5 6:G5:3 12:A5 14:B5"],
  color=("glock", ["8:C7 10:G6 12:E7:2", "", "8:A6 10:F6 12:D7:2", ""], .07), end="C3 G3 C4 E4 A4 D5"),
 # sly after-hours swing in A minor: Am6, Am6, Dm7, E7
 "cool": dict(swing=.32, eighth=True, bass="upright", bg=.55, line=["0:A1:3.6 4:C2:3.6 8:E2:3.6 12:Gb2:3.6", "0:A2:3.6 4:G2:3.6 8:Gb2:3.6 12:E2:2 14:Eb2:2", "0:D2:3.6 4:F2:3.6 8:A2:3.6 12:F2:3.6", "0:E2:3.6 4:Ab2:3.6 8:B2:3.6 12:Bb2:2 14:Bb1:2"],
  chords=["Gb4 A4 C5 E5", "Gb4 A4 C5 E5", "F4 A4 C5 E5", "Ab4 B4 D5 G5"], keys="piano", hit=[(6, 1.2), (14, 1.4)], kg=.15,
  kick=[0, 8], snare=[], ghost=[6, 14], hat=[], open=[], ride=[0, 4, 6, 8, 12, 14], rim=[4, 12], tamb=[], shaker=False,
  lead="mute", under=None, lg=.27, A=["6:E5:1.6 8:Eb5:1.6 10:E5:4", "2:C5 4:A4:5", "6:F5 8:E5 10:F5:4", "2:D5 4:B4:3 10:Ab4:4"], B=["0:A4 2:C5 4:E5:3 8:Gb5:3 12:E5:3", "0:C5 2:E5 4:A5:7", "0:A5 2:G5 4:F5:3 8:D5:3 12:F5:3", "0:E5:5 8:D5 10:B4 12:Ab4:3"],
  color=("marimba", ["0:A4 6:E4 10:C5", "4:E5 6:C5 8:A4", "0:D4 6:A4 10:F5", "4:B4 6:Ab4 8:E4"], .17), end="A2 E3 A3 C4 E4 Gb4 B4"),
 # curious, playful plucked strings in D: D, Bm7, G, A7
 "warm": dict(swing=.12, bass="upright", bg=.48, line=["0:D2:3 6:A2:2 8:D3:3 14:A2:2", "0:B1:3 6:Gb2:2 8:B2:3 14:Gb2:2", "0:G2:3 6:D2:2 8:G2:3 14:B2:2", "0:A2:3 6:E2:2 8:A2:3 12:G2 14:E2"],
  chords=["Gb4 A4 D5", "Gb4 A4 D5", "G4 B4 D5", "G4 A4 Db5"], keys="pizz", hit=[(4, 1.5), (12, 1.5)], kg=.2,
  kick=[0, 10], snare=[], ghost=[4, 12], hat=[], open=[], rim=[4, 12], tamb=[], bongo=[(2, "h"), (6, "l"), (7, "h"), (11, "h"), (14, "l")], shaker=True,
  lead="pizz", under="glock", lg=.34, A=["0:A5 2:Gb5 4:D5 6:Gb5 8:A5:2 12:B5:2", "0:A5 2:Gb5 4:D5 8:Gb5:2", "0:B5 2:G5 4:D5 6:G5 8:B5:2 12:D6:2", "0:Db6 4:A5 8:E5 10:G5 12:A5"], B=["0:D6 3:D6 6:A5 8:B5 10:A5 12:Gb5", "0:D6 3:D6 6:Gb5 8:A5 10:Gb5 12:D5", "0:B5 3:B5 6:G5 8:A5 10:B5 12:D6", "0:Db6 2:B5 4:A5 6:G5 8:E5 12:A5"],
  color=("marimba", ["0:D4 2:A4 4:Gb4 6:A4 8:D4 10:A4 12:Gb4 14:A4", "0:B3 2:Gb4 4:D4 6:Gb4 8:B3 10:Gb4 12:D4 14:Gb4", "0:G3 2:D4 4:B3 6:D4 8:G3 10:D4 12:B3 14:D4", "0:A3 2:E4 4:Db4 6:E4 8:A3 10:E4 12:G4 14:E4"], .2), end="D3 A3 D4 Gb4 A4 D5"),
 # confident brass and a driving bass in E minor: Em, G, C, D
 "pulse": dict(swing=0, bass="ebass", bg=.62, line=["0:E1:1.5 2:E1:1.5 4:E2:1.5 6:E1:1.5 8:E1:1.5 10:E1:1.5 12:D2:1.5 14:E2:1.5", "0:G1:1.5 2:G1:1.5 4:G2:1.5 6:G1:1.5 8:G1:1.5 10:G1:1.5 12:B1:1.5 14:D2:1.5", "0:C2:1.5 2:C2:1.5 4:C3:1.5 6:C2:1.5 8:C2:1.5 10:C2:1.5 12:E2:1.5 14:G2:1.5", "0:D2:1.5 2:D2:1.5 4:D3:1.5 6:D2:1.5 8:D2:1.5 10:D2:1.5 12:C2:1.5 14:B1:1.5"],
  chords=["G4 B4 E5", "G4 B4 D5", "G4 C5 E5", "Gb4 A4 D5"], keys="piano", hit=[(0, 2), (3, 2), (6, 2), (10, 1.5), (12, 1.5)], kg=.19,
  kick=[0, 4, 8, 12], snare=[4, 12], ghost=[15], hat=[2, 6, 10, 14], open=[], tamb=range(2, 16, 4), shaker=True, cowbell=[0, 6, 12],
  lead="trumpet", under="trombone", lg=.3, A=["", "8:D5 10:E5 11:G5 14:E5", "", "8:A5 10:G5 11:Gb5 14:D5"], B=["0:E5:2.4 3:E5 6:G5:2.4 10:A5 12:B5:3", "0:B5:2.4 3:A5 6:G5:2.4 10:A5 12:G5 14:D5", "0:E5:2.4 3:E5 6:G5:2.4 10:A5 12:G5:3", "0:Gb5:2.4 3:Gb5 6:A5:2.4 10:B5 12:A5 14:Gb5"],
  color=("marimba", ["0:E5 3:B4 6:G4 8:E5 11:B4 14:G4", "0:D5 3:B4 6:G4 8:D5 11:B4 14:G4", "0:E5 3:C5 6:G4 8:E5 11:C5 14:G4", "0:D5 3:A4 6:Gb4 8:D5 11:A4 14:Gb4"], .15), end="E3 B3 E4 G4 B4 E5"),
 # sunny island bounce in F: F6, Dm7, Gm7, C7. Marimba up front, trombone joins for the second half
 "skip": dict(swing=.06, bass="ebass", bg=.6, line=["0:F1:3 6:C2:2 8:F2:2 11:C2:1.5 14:A1:2", "0:D2:3 6:A1:2 8:D2:2 11:F2:1.5 14:D2:2", "0:G1:3 6:D2:2 8:G2:2 11:D2:1.5 14:Bb1:2", "0:C2:3 6:G1:2 8:C2:2 11:E2:1.5 14:G1:2"],
  chords=["F4 A4 C5 D5", "F4 A4 C5 D5", "F4 G4 Bb4 D5", "E4 G4 Bb4 C5"], keys="piano", hit=[(2, 1), (6, 1), (10, 1), (14, 1)], kg=.2,
  kick=[0, 6, 8, 14], snare=[], ghost=[4, 12], hat=[2, 6, 10, 14], open=[], rim=[0, 3, 6, 10, 12], tamb=[4, 12], bongo=[(3, "h"), (5, "h"), (7, "l"), (13, "h"), (15, "l")], shaker=True, cowbell=[0, 4, 8, 12],
  lead="marimba", under="trombone", lg=.42, A=["0:C5 3:F5 6:A5:2 10:G5 12:F5", "0:D5 3:F5 6:A5:2 10:F5 12:D5", "0:D5 3:G5 6:Bb5:2 10:A5 12:G5", "0:G5 3:E5 6:C5:2 10:D5 12:E5 14:G5"], B=["0:A5 2:C6 3:A5 6:F5:2 8:A5 11:C6 14:A5", "0:A5 2:D6 3:A5 6:F5:2 8:D5 11:F5 14:A5", "0:Bb5 2:D6 3:Bb5 6:G5:2 8:Bb5 11:D6 14:Bb5", "0:C6 3:Bb5 6:G5:2 8:E5 10:G5 12:Bb5 14:G5"],
  color=("pizz", ["4:A4 7:C5 12:F4", "4:A4 7:D5 12:F4", "4:Bb4 7:D5 12:G4", "4:Bb4 7:E5 12:G4"], .16), end="F2 C3 F3 A3 C4 D4 F4"),
}

def make(path, scenes, mood="bright"):
    """Scene 1 stays sparse so its sound effect lands, the band drops in at scene 2, the melody lifts halfway, and the last beat is a real ending."""
    bpm = MOODS[mood][0]; S = SONGS[mood]; beat = 60 / bpm; st = beat / 4; total = scenes[-1]["start"] + scenes[-1]["dur"]; L = int(total * SR); R = np.random.default_rng(3)
    buses = {b: np.zeros((L + 4 * SR, 2)) for b in ("bass", "drums", "music", "lead", "fx", "send")}
    def put(bus, at, x, g=1., pan=0., send=0.):
        i = int(at * SR)
        if i < 0 or i >= L: return
        s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * g * 1.414; j = min(i + len(s), L + 4 * SR); buses[bus][i:j] += s[:j - i]
        if send: buses["send"][i:j] += s[:j - i] * send
    drop, stop = scenes[1]["start"], total - 2 * beat; cnt = [0]
    def when(bar, k):
        """Seconds for step k of a bar, with swing and a touch of human looseness."""
        sw = 0
        if S.get("eighth"): sw = S["swing"] * 2 * st if k % 4 == 2 else 0
        elif k % 2: sw = S["swing"] * st
        return drop + (bar * 16 + k) * st + sw + R.uniform(-.004, .004)
    def hit(name, t, g, pan=0, send=.12, bus="drums"): cnt[0] += 1; put(bus, t, drum(name, cnt[0]), g * R.uniform(.88, 1.06), pan, send)
    def note(inst, m, t, d, g, pan=0, send=.2, bus="music"): cnt[0] += 1; put(bus, t, played(inst, m, cnt[0] % 2, round(d * st, 3)), g * R.uniform(.92, 1.05), pan, send)
    bars = int(np.ceil((stop - drop) / (16 * st))); half = max(1, round(bars / 2))
    for b in range(-int(np.ceil(drop / (16 * st))), bars):
        q = b % 4; live = b >= 0
        for k in range(16):
            t = when(b, k)
            if t < -.001 or t >= stop - .02: continue
            if not live:  # the quiet opening, then a one-beat fill into the drop
                if k % 4 == 0 and t < drop - beat * .9: hit("hatq", t, .1, .2)
                if t >= drop - beat - .01: hit("snare2" if k % 2 else "ghost", t, .2 + .1 * (k % 4), -.05)
                continue
            if k in S["kick"]: hit("kick", t, .72 if k in (0, 8) or mood == "pulse" else .5, send=.03)
            if k in S["snare"]: hit("snare", t, .46, .04, .22)
            if k in S["ghost"]: hit("ghost", t, .17, -.05)
            if k in S["hat"]: hit("hat" if k % 4 == 0 else "hatq", t, .2 if k % 4 == 0 else .15, .3)
            if k in S["open"] and q % 2: hit("hato", t, .16, .3)
            if k in S.get("ride", []): hit("ride", t, .2 if k in (4, 12) else .15, .35)
            if k in S.get("rim", []): hit("clave", t, .13, -.2, .3)
            if k in S["tamb"]: hit("tamb", t, .15, -.35)
            if S["shaker"]: hit("shakd" if k % 4 == 0 else "shaku", t, .1 if k % 2 == 0 else .05, -.4)
            if k in S.get("cowbell", []) and b >= half: hit("cowbell", t, .07, .45)
            for kk, w in S.get("bongo", []):
                if kk == k: hit("bongo" + w, t, .2, .3 if w == "h" else -.3)
        if not live: continue
        for k, m, d in seq(S["line"][q]):
            if when(b, k) < stop - .02: note(S["bass"], m, when(b, k), d, S["bg"], 0, .02, "bass")
        ch = [P(x) for x in S["chords"][q].split()]
        for k, d in S["hit"]:
            if when(b, k) < stop - .02:
                for i, m in enumerate(ch): note(S["keys"], m, when(b, k) + .006 * i, d, S["kg"], -.35 + .15 * i, .18)
        for k, m, d in seq((S["B"] if b >= half else S["A"])[q]):
            if when(b, k) < stop - .02:
                note(S["lead"], m, when(b, k), d, S["lg"], .08, .32, "lead")
                if S["under"] and b >= half: note(S["under"], m + (12 if S["under"] == "glock" else -12), when(b, k), d, S["lg"] * (.16 if S["under"] == "glock" else .6), -.25, .3, "lead")
        inst, parts, g = S["color"]
        for k, m, d in seq(parts[q]):
            if when(b, k) < stop - .02: note(inst, m, when(b, k), d + 1.5, g, .4, .35)
        if b in (0, half): hit("crash", when(b, 0), .2, -.3, .15)
    # the ending: one big chord that rings out
    for i, m in enumerate(P(x) for x in S["end"].split()): note("piano" if S["keys"] == "piano" else "pizz", m, stop + .012 * i, 12, .3, -.35 + .14 * i, .4)
    note(S["bass"], P(S["line"][0].split()[0].split(":")[1]), stop, 10, .75, 0, .05, "bass"); hit("kick", stop, .75); hit("crash", stop, .26, -.2, .2); hit("tri", stop + beat, .1, .4, .3)
    if S["under"] == "trombone":
        for m in S["end"].split()[-3:]: note("trumpet", P(m), stop, 2.4, .2, .1, .35, "lead"); note("trombone", P(m) - 12, stop, 2.4, .2, -.2, .3, "lead")
    # effects that follow the picture
    for x in hook(scenes[0].get("sound", ""), scenes[0]["dur"]): put("fx", x[0], x[1], x[2], x[3], .18)
    tone = [m % 12 for m in (P(x) for x in S["chords"][0].split())]
    for i, s in enumerate(scenes):
        if i: put("fx", s["start"] - .2, whoosh(), .085, .15 * (-1) ** i, .2)
        for k, e in enumerate(s["events"]):
            e += s["start"]
            if s["kind"] == "chat": put("fx", e, pop(420 if k % 2 == 0 else 620), .3, -.3 if k % 2 == 0 else .3, .2)
            elif s["kind"] == "bars": [put("fx", e + .9 * (j / 14) ** 1.7, tick(1500 + 60 * j), .05) for j in range(14)]; put("fx", e + .92, played("glock", 84 + tone[0], 0, 1.2), .16, 0, .4)
            else: put("fx", e, drum("bongol" if k % 2 else "bongoh", 0), .3, 0, .2); put("fx", e, played("glock", 84 + tone[k % len(tone)], 0, .8), .09, .2, .4)
    # the mix: a small room, gentle glue on the drums and bass, music dips slightly under the effects
    n = int(1.1 * SR); tt = np.arange(n) / SR; wet = np.zeros_like(buses["send"]); size = 2 ** int(np.ceil(np.log2(len(wet) + n)))
    for c in (0, 1): ir = band(R.standard_normal(n), 300, 6500) * np.exp(-6.2 * tt); ir[:int(.012 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()); wet[:, c] = np.fft.irfft(np.fft.rfft(buses["send"][:, c], size) * np.fft.rfft(ir, size), size)[:len(wet)]
    low = lambda x, f: np.stack([band(x[:, c], f) for c in (0, 1)], 1); env = np.abs(buses["fx"]).max(1); w = int(.12 * SR); env = np.convolve(env, np.ones(w) / w, "same"); dip = (1 - .35 * np.clip(env / .08, 0, 1))[:, None]
    mix = np.tanh(1.15 * (buses["drums"] + low(buses["bass"], 38))) / 1.15 + (low(buses["music"], 170) + low(buses["lead"], 150) + .55 * wet) * dip + buses["fx"]
    mix = mix[:L]; f = int(.5 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5; mix *= .89 / np.abs(mix).max()
    with wave.open(str(path), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
