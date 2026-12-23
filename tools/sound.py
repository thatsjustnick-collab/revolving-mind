"""Original music and sound effects for Reels, built from scratch with numpy (no samples, nothing to license).

make(path, scenes, mood, bpm) where scenes = [{"kind", "start", "dur", "events": [seconds], "sound": name}]
Moods: bright, cool, warm, pulse.  Hook sounds: ring, paper, powerdown, typing, knock, ding, none.
"""
import wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)
MOODS = {  # tempo, chords as MIDI notes, bass notes, melody notes
    "bright": (112, [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 64]], [36, 33, 29, 31], [76, 79, 83, 79, 74, 76, 72, 74]),
    "cool": (104, [[57, 60, 64, 67], [53, 57, 60, 64], [60, 64, 67, 71], [55, 59, 62, 66]], [33, 29, 36, 31], [76, 72, 69, 72, 79, 76, 74, 71]),
    "warm": (96, [[53, 57, 60, 64], [55, 58, 62, 65], [50, 53, 57, 60], [48, 52, 55, 58]], [29, 31, 26, 24], [72, 69, 77, 74, 72, 69, 65, 67]),
    "pulse": (120, [[50, 57, 60, 65], [46, 53, 57, 62], [53, 57, 60, 67], [48, 55, 60, 64]], [26, 34, 29, 24], [74, 77, 81, 77, 79, 76, 72, 76]),
}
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
    if name == "ding": return [(.2, ding(84), .32, 0), (.42, ding(88), .28, 0)]
    return []

def make(path, scenes, mood="bright"):
    bpm, chords, roots, tune = MOODS[mood]; beat = 60 / bpm; total = scenes[-1]["start"] + scenes[-1]["dur"]; N = int(total * SR)
    buses = {b: np.zeros((N + 3 * SR, 2)) for b in ("music", "drums", "fx", "send")}
    def put(bus, at, x, g=1., pan=0., send=0.):
        i = int(at * SR)
        if i < 0 or i >= N: return
        s = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * g * 1.414; j = min(i + len(s), N + 3 * SR); buses[bus][i:j] += s[:j - i]
        if send: buses["send"][i:j] += s[:j - i] * send
    drop, last = scenes[1]["start"], scenes[-1]["start"]; beats = round(total / beat); stop = total - 2 * beat
    kicks = []
    for b in range(beats):
        t = b * beat; bar = (b // 4) % 4; q = b % 4; on = drop - .01 <= t < stop - .01
        if q == 0 and t < stop - .01:
            for k, m in enumerate(chords[bar]): put("music", t + .012 * k, keys(m, min(4 * beat, 2.6)), .085 if on else .06, (-.3, -.1, .15, .35)[k], .5)
        if on:
            if q in (0, 2) or mood == "pulse": put("drums", t, kick(), .62); kicks.append(t)
            if q in (1, 3): put("drums", t, clap(), .13, .06, .25)
            put("drums", t + beat / 2, hat(.07), .085, .25); put("drums", t, hat(.035), .04, -.2); put("drums", t + beat * .75, hat(.03), .03, .1)
            put("music", t, bass(roots[bar] + (12 if roots[bar] < 28 else 0), beat * .46), .24)
            if q in (1, 2): put("music", t + beat / 2, bass(roots[bar] + 12, beat * .4), .17)
            if q in (1, 3): 
                for k, m in enumerate(chords[bar][1:]): put("music", t + beat / 2, pluck(m + 12, .4), .05, (-.4, 0, .4)[k], .4)
            if t >= scenes[min(2, len(scenes) - 1)]["start"] and q in (0, 3): put("music", t + (beat / 2 if q == 3 else 0), pluck(tune[(b // 2) % 8], .8), .075, .18 if q else -.18, .7)
    for k, m in enumerate([chords[0][0] - 12] + chords[0] + [chords[0][0] + 24]): put("music", stop + .03 * k, keys(m, 2.4), .1, (-.4, -.2, 0, .2, .35, 0)[k], .7)
    put("drums", stop, kick(), .6)
    # effects that follow the picture
    for x in hook(scenes[0].get("sound", ""), scenes[0]["dur"]): put("fx", x[0], x[1], x[2], x[3], .18)
    for i, s in enumerate(scenes):
        if i: put("fx", s["start"] - .2, whoosh(), .17, .15 * (-1) ** i, .2)
        ev = [s["start"] + e for e in s["events"]]
        if s["kind"] == "chat":
            for k, e in enumerate(ev): put("fx", e, pop(420 if k % 2 == 0 else 620), .3, -.3 if k % 2 == 0 else .3, .2)
        elif s["kind"] in ("list", "compare", "journey"):
            for k, e in enumerate(ev): put("fx", e, pluck(chords[0][k % 4] + 24 + 12 * (k // 4), .5), .1, 0, .5)
        elif s["kind"] in ("number", "bars"):
            for e in ev:
                for k in range(14): put("fx", e + .9 * (k / 14) ** 1.7, tick(1500 + 60 * k), .07)
                put("fx", e + .92, ding(84), .07, 0, .4)
    # sidechain, reverb, master
    duck = np.ones(N + 3 * SR); d = T(.28); shape = 1 - .5 * np.exp(-d * 13)
    for k in kicks: i = int(k * SR); duck[i:i + len(d)] = np.minimum(duck[i:i + len(d)], shape[:len(duck) - i])
    n = int(1.5 * SR); tt = np.arange(n) / SR; wet = np.zeros_like(buses["send"]); size = 2 ** int(np.ceil(np.log2(len(wet) + n)))
    for c in (0, 1): ir = band(rng.standard_normal(n), 250, 5200) * np.exp(-4.2 * tt); ir /= np.sqrt((ir ** 2).sum()); wet[:, c] = np.fft.irfft(np.fft.rfft(buses["send"][:, c], size) * np.fft.rfft(ir, size), size)[:len(wet)]
    mix = (buses["music"] + .4 * wet) * duck[:, None] + buses["drums"] + buses["fx"]
    mix = np.tanh(1.25 * mix[:N]) / 1.25; f = int(.35 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None] ** 1.5
    mix *= .89 / np.abs(mix).max()
    with wave.open(str(path), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
