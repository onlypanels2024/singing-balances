# Original track for the ShowFee welcome advert. 120 BPM, A minor, modern pop/house.
# Everything is synthesised here, so ShowFee owns it outright (safe for paid ads).
import numpy as np, wave, sys
SR = 44100; BPM = 120; B = 60 / BPM; DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0
N = int(SR * DUR); L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)
def f(m): return 440 * 2 ** ((m - 69) / 12)
def add(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); j = min(N, i + len(sig))
    if i >= N: return
    s = sig[:j - i] * g
    L[i:j] += s * (1 - pan) ** .5 * 1.0; R[i:j] += s * (1 + pan) ** .5 * 1.0
def env(n, a=.005, d=.2, s=0.0, rel=.05):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * (s + (1 - s) * np.exp(-t / d))
    r = int(rel * SR); e[-r:] *= np.linspace(1, 0, r); return e
def lp(x, a):  # one-pole low-pass, a in (0,1]
    if np.isscalar(a):
        from scipy.signal import lfilter
        return lfilter([a], [1, a - 1], x)
    y = np.empty_like(x); acc = 0.0
    for k in range(len(x)): acc += a[k] * (x[k] - acc); y[k] = acc
    return y
DROP = 4 * B * 2  # intro of 2 bars (4 s), then the drop
END = DUR - 2.0   # last hit
# --- drums
def kick():
    n = int(.35 * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(50 + 110 * np.exp(-t * 28)) / SR
    return np.sin(ph) * np.exp(-t * 7) * 1.0 + np.tanh(np.sin(ph) * 3) * .15 * np.exp(-t * 30)
def clap():
    n = int(.25 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    x = x - lp(x, .25); e = np.exp(-t * 18) * (1 + .6 * (np.sin(2 * np.pi * 90 * t) > 0) * (t < .03))
    return x * e * .45
def hat(open_=False):
    n = int((.18 if open_ else .05) * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    x = x - lp(x, .6); return x * np.exp(-t * (14 if open_ else 70)) * .22
K, C, H, HO = kick(), clap(), hat(), hat(True)
# --- chords Am F C G (one bar each), sidechain pumping
prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
bass_roots = [45, 41, 48, 43]
def saw(fr, n, det=(0, -.12, .12)):
    t = np.arange(n) / SR; out = np.zeros(n)
    for d in det: out += 2 * ((t * fr * 2 ** (d / 12) + rng.random()) % 1) - 1
    return out / len(det)
bar = 4 * B
t_all = np.arange(N) / SR
pump = np.ones(N)
for b in np.arange(DROP, END, B):  # sidechain after the drop
    i = int(b * SR); n = int(B * SR); k = np.minimum(1, np.arange(n) / (SR * .18)) ** 1.5
    pump[i:i + n] = .25 + .75 * k[:max(0, min(n, N - i))]
nbars = int(np.ceil(DUR / bar))
for bi in range(nbars):
    t0 = bi * bar
    if t0 >= END: break
    ch = prog[bi % 4]; n = int(bar * SR)
    pad = sum(saw(f(m), n) for m in ch) / 4
    cut = .06 if t0 < DROP else .16
    pad = lp(pad, cut) * env(n, .03, 9, .8, .08)
    add(pad, t0, -.3, .30); add(pad, t0 + .012, .3, .30)
    if t0 >= DROP:
        # sub bass on the off-beats (pop house feel)
        for s in range(8):
            bt = t0 + s * B / 2
            if s % 2 == 1:
                m = int(B / 2 * SR); tt = np.arange(m) / SR
                add(np.sin(2 * np.pi * f(bass_roots[bi % 4]) * tt) * env(m, .004, .2, .5, .03) * .55 + np.tanh(3 * np.sin(2 * np.pi * f(bass_roots[bi % 4] + 12) * tt)) * env(m, .004, .08) * .12, bt)
        # pluck arpeggio, 16ths
        pat = [0, 2, 1, 3, 2, 1, 3, 2, 0, 3, 1, 2, 3, 2, 1, 0]
        for s, p in enumerate(pat):
            m = int(.22 * SR); tt = np.arange(m) / SR
            nt = ch[p] + 12
            sig = lp(saw(f(nt), m, (0, .07)), .35) * env(m, .002, .07, 0, .02)
            add(sig, t0 + s * B / 4, .4 if s % 2 else -.4, .16)
# --- drum pattern
for b in np.arange(0, END, B):
    beat = int(round(b / B))
    if b >= DROP:
        add(K, b, 0, .95)
        if beat % 2 == 1: add(C, b, 0, .8)
        add(H, b + B / 2, .25, 1.0); add(H, b + B / 4, -.2, .45); add(H, b + 3 * B / 4, -.2, .45)
        if beat % 4 == 3: add(HO, b + B / 2, .3, .7)
    else:
        add(H, b + B / 2, .2, .6)
        if beat >= 4 and beat % 2 == 1: add(C, b, 0, .35)
# snare roll + riser into the drop
for k in range(16):
    tt = DROP - 2 * B + k * B / 8; add(C, tt, 0, .15 + .4 * k / 16)
m = int(2 * B * SR); tt = np.arange(m) / SR; nz = rng.standard_normal(m)
add(lp(nz, .02 + .4 * (tt / tt[-1]) ** 2) * (tt / tt[-1]) ** 2 * .5, DROP - 2 * B)
# final hit + tail
m = int(2.0 * SR); add(K, END, 0, 1.0); add(C, END, 0, .7)
pad = sum(saw(f(x), m) for x in [57, 60, 64, 69, 45]) / 5
add(lp(pad, .12) * env(m, .005, .7, 0, .3), END, 0, .5)
# apply sidechain to everything except the kick (approx: whole mix, kicks are transient)
L *= np.where(t_all >= DROP, .6 + .4 * pump, 1); R *= np.where(t_all >= DROP, .6 + .4 * pump, 1)
# fade in/out, master
fi = int(.05 * SR); L[:fi] *= np.linspace(0, 1, fi); R[:fi] *= np.linspace(0, 1, fi)
fo = int(.4 * SR); L[-fo:] *= np.linspace(1, 0, fo); R[-fo:] *= np.linspace(1, 0, fo)
mix = np.stack([L, R], 1); mix = np.tanh(mix * 1.3 / np.max(np.abs(mix)) * 1.4) * .89
with wave.open(sys.argv[2] if len(sys.argv) > 2 else 'welcome-music.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype('<i2').tobytes())
print('ok', DUR)
