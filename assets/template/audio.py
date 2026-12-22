# 効果音とBGMを合成して作る（素材・外部サービス不使用）。同梱の音で足りないときだけ使う
#   要：numpy と scipy（一時的な venv に入れる）。murmur/gasp/laugh/cheer は AivisSpeech も必要
#   python audio.py murmur 名前...   → audio/sfx/名前.wav（同名は作り直す）
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
import voices as MV
import episode as EP

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "audio", "sfx")
os.makedirs(OUT, exist_ok=True)
SR = 48000
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- 部品
def T(sec): return np.arange(int(sec * SR)) / SR
def noise(sec): return rng.standard_normal(int(sec * SR))
def filt(x, lo=None, hi=None, order=2):
    if lo and hi: s = butter(order, [lo, hi], "bandpass", fs=SR, output="sos")
    elif lo: s = butter(order, lo, "highpass", fs=SR, output="sos")
    else: s = butter(order, hi, "lowpass", fs=SR, output="sos")
    return sosfilt(s, x, axis=0)
def dec(t, tau): return np.exp(-t / tau)
def edge(x, a=0.004, r=0.02):
    n, m = int(a * SR), int(r * SR); x = x.copy()
    x[:n] *= np.linspace(0, 1, n)[:, None] if x.ndim > 1 else np.linspace(0, 1, n)
    x[-m:] *= np.linspace(1, 0, m)[:, None] if x.ndim > 1 else np.linspace(1, 0, m)
    return x
def put(buf, at, x, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= len(buf): return
    if x.ndim == 1: x = np.stack([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)], 1) * 1.3
    n = min(len(x), len(buf) - i); buf[i:i + n] += x[:n] * g
def B(sec): return np.zeros((int(sec * SR), 2))
def ir(sec, bright=5000):
    t = T(sec); n = np.stack([noise(sec), noise(sec)], 1) * np.exp(-t * 6.0 / sec)[:, None]
    n = filt(n, 150, bright); return n / np.sqrt((n ** 2).sum(0))
def verb(x, sec=1.6, wet=0.3, bright=5000):
    if x.ndim == 1: x = np.stack([x, x], 1)
    w = fftconvolve(x, ir(sec, bright), axes=0)
    y = np.zeros_like(w); y[:len(x)] = x; return y + wet * w

# ---------------------------------------------------------------- 効果音
def coin(f=1.0):
    t = T(0.6); y = np.zeros_like(t)
    for base, at in ((1975, 0.0), (2637, 0.06)):
        n = int(at * SR); tt = t[:len(t) - n]
        for k, a, tau in ((1, 1, .16), (2.76, .5, .08), (5.4, .25, .04)): y[n:] += a * np.sin(2 * np.pi * base * f * k * tt) * dec(tt, tau)
    return edge(y)
def coin_rain():
    b = B(2.6)
    for _ in range(130):
        put(b, rng.beta(1.3, 2) * 2.1, coin(rng.uniform(.8, 1.5))[:int(.35 * SR)], rng.uniform(.1, .5), rng.uniform(-.9, .9))
    return verb(b, .8, .2)
def hit(f0, f1, sec, tau, nz=.5):
    t = T(sec); f = f1 + (f0 - f1) * np.exp(-t / .05); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * dec(t, tau)
    return edge(np.tanh(2 * (y + nz * filt(noise(sec), hi=1800) * dec(t, .06))), .001)
def don(): return verb(hit(170, 58, 1.2, .35), 1.4, .35)
def boom(): return verb(hit(90, 34, 2.2, .8, .25), 2.5, .5, 1500)
def kiran():
    b = B(1.1)
    for i, f in enumerate((2093, 2637, 3136, 4186)):
        t = T(.7); put(b, i * .05, edge((np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.01 * t)) * dec(t, .22)), .6, i * .3 - .45)
    return verb(b, 1.4, .4, 9000)
def heart():
    b = B(4.0)
    for k in range(5):
        put(b, k * .8, hit(75, 45, .3, .09, .1)); put(b, k * .8 + .22, hit(65, 40, .3, .08, .05), .65)
    return b
def page():
    b = B(2.0)
    for i in range(6):
        d = rng.uniform(.14, .24); t = T(d); x = filt(noise(d), rng.uniform(900, 1500), 8000) * np.sin(np.pi * t / d) ** 2 * (1 + .8 * np.sign(np.sin(2 * np.pi * 45 * t)))
        put(b, i * .29 + rng.uniform(0, .05), x, rng.uniform(.6, 1), rng.uniform(-.4, .4))
    return b
def eraser():
    t = T(1.4); return edge(filt(noise(1.4), 500, 3500) * np.abs(np.sin(2 * np.pi * 3.2 * t)) ** 1.5, .02, .1)
def tv_noise():
    t = T(1.0); x = filt(noise(1.0), 300, 9000) * (rng.random(50).repeat(SR // 50)[:len(t)] > .25) * dec(t, .5)
    return edge(x + .25 * np.sin(2 * np.pi * 1000 * t) * (t < .12))
def knock(f, tau=.035):
    t = T(.25); return edge(sum(a * np.sin(2 * np.pi * f * k * t) * dec(t, tau / k ** .5) for k, a in ((1, 1), (2.3, .6), (4.1, .3))) + .4 * filt(noise(.25), hi=4000) * dec(t, .006), .0005)
def gavel_drop():
    b = B(1.3)
    for at, g in ((0, 1), (.22, .6), (.36, .4), (.45, .28), (.51, .2), (.56, .14)): put(b, at, knock(rng.uniform(330, 480)), g, rng.uniform(-.2, .2))
    return verb(b, 1.0, .3)
def car_door():
    b = B(.9); put(b, 0, hit(140, 70, .5, .07, .8)); put(b, .03, knock(900, .012), .25); return verb(b, .3, .15)
def whoosh():
    t = T(.45); y = np.zeros_like(t); n = noise(.45)
    for i, f in enumerate(np.geomspace(500, 5000, 8)): y += filt(n, f * .8, f * 1.25) * np.exp(-((t - .06 - i * .04) / .07) ** 2)
    return edge(y)
def pop():
    t = T(.12); return edge(np.sin(2 * np.pi * np.cumsum(400 + 900 * t / .12) / SR) * dec(t, .035), .002)
def street():
    b = B(9.0); t = T(9.0)
    for c in (0, 1): b[:, c] += filt(noise(9.0), 80, 700) * (1 + .3 * np.sin(2 * np.pi * .17 * t + c)) * .25
    for k in range(17): put(b, .2 + k * .52, filt(noise(.09), 200, 1500) * dec(T(.09), .02), .5, np.sin(k * .4) * .8)
    for at in (.9, 1.25, 3.8, 4.1, 4.4, 6.9, 7.2):
        tt = T(.13); put(b, at, edge(np.sin(2 * np.pi * np.cumsum(3300 + 700 * np.sin(2 * np.pi * 16 * tt)) / SR) * np.sin(np.pi * tt / .13)), .1, rng.uniform(-.8, .8))
    return edge(b, .2, .6)
def night():
    b = B(5.0); b += filt(np.stack([noise(5), noise(5)], 1), hi=250) * .12
    for k in range(10): put(b, .1 + k * .5, knock(2100 if k % 2 else 1700, .008), .35, .3)
    return edge(verb(b, .5, .15)[:5 * SR], .2, .5)
def dishes():
    b = B(6.5)
    for at in np.sort(rng.uniform(.1, 5.9, 15)):
        f = rng.uniform(1900, 3600); t = T(.3)
        put(b, at, edge(sum(a * np.sin(2 * np.pi * f * k * t) * dec(t, .05 / k) for k, a in ((1, 1), (1.52, .6), (2.4, .4))), .001), rng.uniform(.15, .6), rng.uniform(-.5, .5))
    return verb(b, .5, .2)
def jaan():
    b = B(2.6)
    for m in (38, 45, 50, 53, 57, 62, 69): put(b, 0, strings(m, 2.2, .01, .8), .5, rng.uniform(-.6, .6))
    put(b, 0, hit(150, 50, 1.2, .4), 1.6); return verb(b, 2.2, .45)

def beep():
    b = B(.5)
    for at, f in ((0, 1400), (.14, 900)): t = T(.12); put(b, at, edge(np.sin(2 * np.pi * f * t)), .6)
    return b
def tick():
    b = B(4.2)
    for k in range(5): put(b, k * .85, knock(2100 if k % 2 else 1700, .01), .9)
    return verb(b, .5, .2)
def ping(f, sec, tau): t = T(sec); return edge(sum(a * np.sin(2 * np.pi * f * k * t) * dec(t, tau / k) for k, a in ((1, 1), (1.52, .6), (2.4, .4))), .001)
def crack():
    b = B(1.0)
    for at in (0, .05, .09, .3, .33): put(b, at, ping(rng.uniform(2500, 5000), .15, .02) + .8 * filt(noise(.15), 2500) * dec(T(.15), .008), rng.uniform(.5, 1), rng.uniform(-.3, .3))
    return verb(b, .8, .25)
def shatter():
    b = B(2.4); put(b, 0, filt(noise(.5), 1800) * dec(T(.5), .09), 1.0)
    for _ in range(70): put(b, rng.beta(1, 3.5) * 1.8, ping(rng.uniform(2200, 7000), .3, .06), rng.uniform(.08, .4), rng.uniform(-.9, .9))
    return verb(b, 1.5, .35, 9000)

# 群衆（AivisSpeech）
ALL = [888753760, 888753761, 888753764, 1310138976, 1937616896, 1628969216, 2029042368]
def voice(style, text, speed=1.0, pitch=1.0):
    q = json.loads(MV.post("/audio_query", {"speaker": style, "text": text})); q["speedScale"] = speed
    raw = MV.post("/synthesis", {"speaker": style}, q); p = os.path.join(OUT, "_tmp.wav"); open(p, "wb").write(raw)
    sr, x = wavfile.read(p); os.remove(p)
    x = x.astype(float) / 32768; x = x.mean(1) if x.ndim > 1 else x
    x = resample_poly(x, int(SR / pitch / 100), int(sr / 100)); return x / (np.abs(x).max() + 1e-9)
def crowd(texts, sec, copies, spread, speeds=(.9, 1.15), styles=ALL, lp=None, wet=.5):
    takes = [voice(s, texts[i % len(texts)], rng.uniform(*speeds)) for i, s in enumerate(styles * (2 if len(styles) < 5 else 1))]
    b = B(sec)
    for i in range(copies):
        x = takes[i % len(takes)]; r = rng.uniform(.88, 1.14); x = np.interp(np.arange(0, len(x), r), np.arange(len(x)), x)
        put(b, rng.uniform(0, spread), x, rng.uniform(.3, 1), rng.uniform(-.95, .95))
    if lp: b = filt(b, 180, lp)
    return edge(verb(b, 1.5, wet, 4000)[:int(sec * SR)], .01, .5)
def murmur(): return crowd(EP.MURMUR, 5.0, 36, 3.5, lp=1300)
def gasp(): return crowd(["えっ！？", "ええっ！"], 1.5, 14, .15)
def laugh(): return crowd(["あははははは！"], 2.0, 4, .25, styles=[1937616896, 2029042368], wet=.1)
def cheer():
    b = crowd(["やったー！", "わあーっ！", "いえーい！"], 4.5, 60, 2.6, (.75, 1.0)); b /= np.abs(b).max()
    for _ in range(1100): put(b, rng.uniform(0, 4.2), filt(noise(.03), rng.uniform(700, 1400), 5000) * dec(T(.03), .006), rng.uniform(.02, .12), rng.uniform(-1, 1))
    return edge(b, .05, 1.0)

# ---------------------------------------------------------------- 楽器
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def piano(m, sec, vel=.7):
    t = T(sec + 1.2); f = hz(m); y = np.zeros_like(t)
    for k in range(1, 11):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk > 9000: break
        for d in (-.0004, .0005): y += np.sin(2 * np.pi * fk * (1 + d) * t) * np.exp(-k * (.55 - vel * .3)) * dec(t, 2.4 * (60 / max(m, 30)) ** 1.5 / k ** .6)
    y += .03 * filt(rng.standard_normal(len(t)), 300, 2500) * dec(t, .012)
    return edge(y * np.where(t < sec, 1, np.exp(-(t - sec) / .18)), .003) * vel
def strings(m, sec, att=.35, rel=.6, bright=2400):
    t = T(sec + rel); y = np.zeros_like(t)
    for d in (-.05, -.02, .02, .06):
        ph = np.cumsum(hz(m + d + .05 * np.sin(2 * np.pi * 5.1 * t + d * 90) * np.clip(t - .3, 0, 1))) / SR + rng.random(); y += 2 * (ph % 1) - 1
    e = np.clip(t / att, 0, 1) * np.where(t < sec, 1, np.clip(1 - (t - sec) / rel, 0, 1) ** 1.5)
    return edge(filt(y, 90, min(bright, hz(m) * 7 + 300)) * e * .22)
def pizz(m, vel=.8):
    t = T(.5); return edge(sum(np.sin(2 * np.pi * hz(m) * k * t) / k ** 1.3 * dec(t, .16 / k ** .7) for k in range(1, 8)), .002) * vel
def reed(m, sec):
    t = T(sec); return edge(filt(sum(np.sin(2 * np.pi * hz(m) * k * t) * a for k, a in ((1, .6), (2, 1), (3, .8), (4, .5), (5, .3), (6, .2))), hi=1800) * dec(t, .35), .012, .04) * .35

def render(beats, bpm, notes, rev=1.8, wet=.3):
    """notes: (拍, 音, 音量, 左右)。末尾の余韻を先頭へ回し、つなぎ目なくループさせる"""
    n = int(beats * 60 / bpm * SR); b = np.zeros((n + 8 * SR, 2))
    for at, x, g, pan in notes: put(b, at * 60 / bpm, x, g, pan)
    b = verb(b, rev, wet); y = b[:n].copy(); tail = b[n:]
    for i in range(0, len(tail), n): y[:len(tail[i:i + n])] += tail[i:i + n]
    return y

def bgm_comic():
    bpm, N = 132, []; bass = [48, 43, 45, 40, 41, 48, 43, 43] ; ch = [(60, 64, 67), (59, 62, 67), (60, 64, 69), (59, 64, 67), (60, 65, 69), (60, 64, 67), (59, 62, 67), (59, 65, 67)]
    mel = [(0, 76), (.5, 79), (1, 76), (2, 72), (2.5, 74), (3, 75), (3.5, 76), (4, 74), (5, 71), (6, 67), (6.5, 69), (7, 71), (8, 72), (8.5, 76), (9, 81), (10, 79), (10.5, 78), (11, 77), (11.5, 76), (12, 79), (13, 76), (14, 71)]
    mel += [(16 + a, m) for a, m in ((0, 77), (.5, 81), (1, 84), (2, 81), (3, 77), (4, 76), (4.5, 79), (5, 84), (6, 79), (7, 76), (8, 74), (8.5, 75), (9, 76), (9.5, 77), (10, 79), (11, 83), (12, 84), (13, 79), (14, 74), (15, 71))]
    for i in range(8):
        for k in range(2): N += [(i * 4 + k * 2, reed(bass[i] - (5 if k else 0) - 0, .3), .9, -.2)] + [(i * 4 + k * 2 + 1, pizz(m, .5), .5, .3) for m in ch[i]]
    N += [(a, pizz(m), .9, .1) for a, m in mel] + [(k, knock(1500, .01), .12, .5) for k in range(1, 32, 2)]
    return render(32, bpm, N, .8, .18)
def pno(chords, mel, bpm, st=0, vel=.55, arp=(0, 1, 2, 1), rev=2.6, step=4):
    N = []
    for i, c in enumerate(chords):
        N.append((i * step, piano(c[0] - 12, step * 60 / bpm, vel), .8, -.3))
        for k in range(step * 2): N.append((i * step + k / 2, piano(c[arp[k % len(arp)] % len(c)], .9, vel * .6), .55, -.1))
        if st: N += [(i * step, strings(m, step * 60 / bpm, .5, 1.0), st, p) for m, p in zip(c, (-.6, 0, .6))]
    N += [(a, piano(m, 1.6, vel + .15), .9, .25) for a, m in mel]
    return render(len(chords) * step, bpm, N, rev, .4)
def bgm_quiet():
    return pno([(57, 60, 64), (53, 57, 60), (55, 60, 64), (55, 59, 62), (57, 60, 64), (53, 57, 60)], [(0, 76), (2, 72), (3, 74), (4, 72), (8, 79), (10, 76), (12, 74), (15, 71), (16, 72), (18, 76), (20, 69), (22, 72)], 66)
def bgm_hope():
    return pno([(53, 57, 60), (55, 59, 62), (57, 60, 64), (60, 64, 67)], [(0, 72), (1, 74), (2, 76), (4, 74), (5, 76), (6, 79), (8, 76), (9, 79), (10, 84), (12, 83), (13, 84), (14, 88)], 88, .5, .65)
def bgm_warm():
    return pno([(60, 64, 67), (59, 62, 67), (57, 60, 64), (53, 57, 60), (60, 64, 67), (55, 59, 62)], [(0, 79), (1.5, 76), (2, 84), (4, 83), (6, 79), (8, 76), (9, 79), (10, 81), (12, 77), (14, 81), (16, 79), (18, 76), (20, 74), (22, 79)], 76, .4, .6)
def bgm_ominous():
    bpm, N = 80, []
    for i, c in enumerate([(38, 45, 53), (38, 46, 53), (37, 43, 52), (38, 45, 50), (34, 46, 53), (33, 45, 49), (38, 45, 53), (37, 43, 52)]):
        N += [(i * 4, strings(m, 3.2, .8, 1.2, 1100), .8, p) for m, p in zip(c, (0, -.5, .5))]
        N += [(i * 4 + k / 2, strings(c[0], .1, .01, .12, 700), .7, 0) for k in range(8)] + [(i * 4, hit(70, 38, .9, .3, .1), .5, 0)]
        if i % 2: N.append((i * 4 + 2, piano((77, 76, 70, 68)[i // 2], 2.5, .4), .5, .5))
    return render(32, bpm, N, 2.8, .4)
def bgm_climax():
    bpm, N = 112, []
    for i, c in enumerate([(48, 60, 64, 67), (43, 59, 62, 67), (45, 60, 64, 69), (41, 57, 60, 65), (48, 60, 64, 67), (43, 59, 62, 67)]):
        N += [(i * 4, strings(m, 2.0, .06, .5, 4500), .9, p) for m, p in zip(c, (0, -.7, .1, .7))]
        N += [(i * 4 + k, hit(130, 55, .7, .2, .35), g, 0) for k, g in ((0, 1.1), (1.5, .6), (2, .9), (3, .5), (3.5, .6))]
        N += [(i * 4 + k / 2, strings(c[1 + k % 3] + 12, .16, .02, .1, 5000), .5, .4) for k in range(8)]
        N += [(i * 4 + k, filt(noise(.12), 3000) * dec(T(.12), .03), .15, .2) for k in (1, 3)]
    for a, m, d in ((0, 79, 2), (2, 76, 1), (3, 79, 1), (4, 83, 2), (6, 79, 2), (8, 84, 3), (11, 83, 1), (12, 81, 2), (14, 77, 2), (16, 79, 2), (18, 84, 2), (20, 86, 2), (22, 83, 2)):
        N += [(a, strings(m + o, d * .5, .04, .3, 6000), .8, p) for o, p in ((0, -.2), (-12, .2))]
    return render(24, bpm, N, 2.2, .35)

# ---------------------------------------------------------------- 書き出し
# 平均音量の目標(dB)。ミックスの釣り合いはこの値を前提にしている
LEVEL = dict(beep=-24, tick=-36, crack=-27, shatter=-20, bgm_climax=-12.9, bgm_comic=-24.7, bgm_hope=-16.5, bgm_ominous=-16.3, bgm_quiet=-24, bgm_warm=-20.7, boom=-23, car_door=-27,
             cheer=-17.2, coin=-28.1, coin_rain=-24.6, dishes=-34, don=-17.1, eraser=-33.2, gasp=-18.4, gavel_drop=-26.5, heart=-23,
             jaan=-16.9, kiran=-26, laugh=-17.8, murmur=-28.8, night=-40, page=-29, pop=-16.7, street=-37, tv_noise=-18.6, whoosh=-18.5)
if __name__ == "__main__":
    for nm in sys.argv[1:]:   # 新しい音は関数を足して名前を渡す。LEVELになければ -22dB
        y = globals()[nm]()
        if y.ndim == 1: y = np.stack([y, y], 1)
        g = 10 ** (LEVEL.get(nm, -22) / 20) / np.sqrt((y ** 2).mean()); pk = np.abs(y * g).max()
        if pk > .95: g *= .95 / pk
        old = os.path.join(OUT, nm + ".flac")
        if os.path.exists(old): os.remove(old)
        wavfile.write(os.path.join(OUT, nm + ".wav"), SR, (y * g * 32767).astype(np.int16))
        print(f"{nm:12} {len(y)/SR:5.1f}s", flush=True)
