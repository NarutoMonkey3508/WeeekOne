# Original "luxury lounge" background track for the WeeekOne ad v2.
# Everything is synthesised here (no samples, no outside music), so there are no rights issues.
#
#   python make_music.py            -> music.wav next to this file
#
# Needs numpy and soundfile. The track length and the whooshes follow the voiceover timing
# in ../voice/durations.json, using the same LEAD/GAP/TAIL numbers as ../ad.html.
import json, os
import numpy as np
import soundfile as sf

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
BPM = 96
BEAT = 60 / BPM            # 0.625 s
BAR = 4 * BEAT             # 2.5 s
rng = np.random.default_rng(7)

# ---- timeline, same maths as ad.html ----
d = json.load(open(os.path.join(HERE, '..', 'voice', 'durations.json')))
ORDER = ['town', 'kid', 'fail', 'found', 'online', 'grow', 'ask', 'answer', 'noidea', 'finder', 'end']
LEAD, GAP, TAIL = .3, .25, 2.8
starts, cur = {}, LEAD
for k in ORDER:
    starts[k] = cur; cur += d[k] + GAP
DURATION = cur - GAP + TAIL
CUTS = [starts[k] - .3 for k in ORDER[1:]]          # scene changes
END_CARD = starts['end'] - .3
TURN = starts['found'] - .3   # quiet and sad until the turn in the story, then the beat comes in
N = int(DURATION * SR) + SR
t_all = np.arange(N) / SR
L = np.zeros(N); R = np.zeros(N)

def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

def add(sig, at, gain_l=1.0, gain_r=1.0):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    L[i:j] += sig[:j - i] * gain_l
    R[i:j] += sig[:j - i] * gain_r

def env(n, a, d_, s, r, hold):
    """ADSR envelope, times in seconds; hold = time before release starts."""
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), 1.0)
    e = np.where((t >= a) & (t < a + d_), 1 - (1 - s) * (t - a) / max(d_, 1e-4), e)
    e = np.where((t >= a + d_) & (t < hold), s, e)
    e = np.where(t >= hold, s * np.exp(-(t - hold) / max(r, 1e-4) * 3), e)
    return e

def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.zeros_like(x); prev = 0.0
    for i in range(len(x)):          # one-pole filter
        prev = (1 - a) * x[i] + a * prev; y[i] = prev
    return y

# ---- harmony: Fmaj9 - Em9 - Dm9 - Cmaj9 (lush, descending) ----
CHORDS = [
    ('F', [53, 57, 60, 64, 67], 41),
    ('Em', [52, 55, 59, 62, 66], 40),
    ('Dm', [50, 53, 57, 60, 64], 38),
    ('C', [48, 52, 55, 59, 62], 36),
]
bars = int(np.ceil(DURATION / BAR))

# Pad: soft, wide, detuned additive tones
def pad_note(f, length, detune):
    n = int(length * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for k in range(1, 7):
        s += np.sin(2 * np.pi * f * k * (1 + detune) * t + k) / k ** 1.6
    return s * env(n, .9, .6, .8, 1.2, length - 1.2)

for b in range(bars):
    _, notes, _ = CHORDS[b % 4]
    at = b * BAR
    for i, m in enumerate(notes):
        f = midi(m)
        ln = BAR + 1.2
        add(pad_note(f, ln, +0.0012) * .045, at, 1.0, .55)
        add(pad_note(f, ln, -0.0012) * .045, at, .55, 1.0)

# Electric piano (FM "Rhodes"): chord on beat 1, softer answer on the "and" of 2
def rhodes(f, length, vel):
    n = int(length * SR); t = np.arange(n) / SR
    idx = 1.1 * np.exp(-t * 3.0) + .15     # lower = warmer, less bright
    mod = np.sin(2 * np.pi * f * 1.0 * t) * idx
    tine = np.sin(2 * np.pi * f * 14 * t) * np.exp(-t * 30) * .08
    s = np.sin(2 * np.pi * f * t + mod) + tine
    trem = 1 + .12 * np.sin(2 * np.pi * 4.2 * t)
    return s * np.exp(-t * 1.1) * trem * vel

for b in range(bars):
    _, notes, _ = CHORDS[b % 4]
    at = b * BAR
    if at > END_CARD + .2: break
    for i, m in enumerate(notes[1:]):
        add(rhodes(midi(m + 12), 2.2, .05), at + i * .018, .9 - i * .1, .6 + i * .1)
    for i, m in enumerate(notes[2:]):
        add(rhodes(midi(m + 12), 1.4, .03), at + 1.5 * BEAT + i * .02, .7, .9)

# Bass: warm sine, root on 1 and the "and" of 3
def bass(f, length):
    n = int(length * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * 2 * f * t)
    return s * env(n, .01, .25, .6, .2, length - .2)

for b in range(1, bars):
    _, _, root = CHORDS[b % 4]
    at = b * BAR
    if at >= END_CARD + .4: break
    if at < TURN - .05: continue
    add(bass(midi(root), 1.3) * .16, at)
    add(bass(midi(root), .6) * .11, at + 2.5 * BEAT)

# Drums: soft kick on 1 and 3, finger snap on 2 and 4, swung shaker; enter on bar 2, stop for the end card
def kick():
    n = int(.45 * SR); t = np.arange(n) / SR
    f = 45 + 75 * np.exp(-t * 25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)

def snap():
    n = int(.25 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    hp = noise - lowpass(noise, 1800)
    return hp * np.exp(-t * 28)

def shaker():
    n = int(.08 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    hp = noise - lowpass(noise, 6000)
    return hp * np.sin(np.pi * np.clip(t / .08, 0, 1)) ** 2

drum_from, drum_to = TURN - .05, END_CARD + .1
k_, s_ = kick(), snap()
for b in range(bars):
    for beat in range(4):
        at = b * BAR + beat * BEAT
        if not (drum_from <= at < drum_to): continue
        if beat in (0, 2): add(k_ * .30, at)
        if beat in (1, 3): add(s_ * .05, at, .8, 1.0)
        for e8, gain in ((0, .016), (BEAT * .58, .024)):      # swung 8ths
            add(shaker() * gain, at + e8, .7, 1.0)

# Soft whoosh into each scene change
def whoosh(length=.7):
    n = int(length * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    band = lowpass(noise, 3500) - lowpass(noise, 600)
    shape = (t / length) ** 2.2 * np.exp(-np.maximum(0, t - length * .9) * 40)
    return band * shape
for c in CUTS:
    w = whoosh() * .10
    add(w, c - .62, .8, 1.0)

# End card: a soft bell chord that rings out
for i, m in enumerate([72, 76, 79, 84]):
    add(rhodes(midi(m), 3.5, .035), END_CARD + .35 + i * .06, 1.0 - i * .15, .55 + i * .15)

# ---- sound effects ----
# a rising swell into the turn (when he finds WeeekOne)
n = int(1.4 * SR); tt = np.arange(n) / SR
noise = rng.standard_normal(n); swell = (lowpass(noise, 6000) - lowpass(noise, 300)) * (tt / 1.4) ** 3
add(swell * .16, TURN - 1.4, .9, 1.0)
# a deep thud on each "Nothing" (word timing worked out the same way as the captions in ad.html)
def thud():
    n = int(.6 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (42 + 60 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 7)
ws = "Flyers? Nothing. Knocking on doors? Nothing. Nobody could find him.".split(' ')
wt = [len(''.join(ch for ch in w if ch.isalnum() or ch == "'")) + 2.5 + (3 if w[-1] in '.,:?' else 0) for w in ws]
c = starts['fail'] + .05
for w, x in zip(ws, wt):
    if w.startswith('Nothing'): add(thud() * 1.0, c)
    c += (d['fail'] - .15) * x / sum(wt)
# a bright "ding" each time a customer arrives (same arrival times as ad.html)
def ding():
    n = int(1.0 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1568 * tt) + .5 * np.sin(2 * np.pi * 2349 * tt)) * np.exp(-tt * 6)
Dg = (starts['ask'] - .3) - starts['grow']
for i, f in enumerate([.0, .28, .46, .6, .7, .78, .86]):
    at = starts['grow'] - .3 + Dg * f + 1.12
    if at < starts['ask']: add(ding() * .12, at, 1.0 - (i % 2) * .4, .6 + (i % 2) * .4)

# Before the turn: darker and quieter (lowpassed, about -7 dB), opening up into the turn
turn_n = int(TURN * SR)
for ch in (L, R):
    dark = lowpass(ch[:turn_n].copy(), 1400) * .45
    blend = np.clip((np.arange(turn_n) / SR - (TURN - 1.2)) / 1.2, 0, 1)[:, None][:, 0]
    ch[:turn_n] = dark * (1 - blend) + ch[:turn_n] * blend

# ---- reverb: convolve with a synthetic 2.4 s hall ----
def reverb(x, seconds=2.4, seed=1):
    n = int(seconds * SR); t = np.arange(n) / SR
    ir = np.random.default_rng(seed).standard_normal(n) * np.exp(-t * 3.2 / seconds * 2)
    ir = lowpass(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2))
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x)]

L = L + .32 * reverb(L, seed=1)
R = R + .32 * reverb(R, seed=2)

# ---- master: gentle warmth, fades, trim, normalise ----
mix = np.stack([L, R], axis=1)[: int(DURATION * SR)]
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
fade_in = int(.6 * SR); fade_out = int(2.2 * SR)
mix[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
mix[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None] ** 1.5
mix *= .89 / np.max(np.abs(mix))
out = os.path.join(HERE, 'music.wav')
sf.write(out, mix.astype(np.float32), SR, subtype='PCM_16')
print('wrote', out, f'{DURATION:.2f} s', 'cuts', [round(c, 2) for c in CUTS], 'end card', round(END_CARD, 2))
