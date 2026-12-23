"""Original score + synthesised sound design for BELLCUTTER. 144 BPM, 180 bars, 48 kHz."""
import sys, os, subprocess, math
import numpy as np, mido, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; BPM = 144; BEAT = 60/BPM; BAR = 4*BEAT; LEN = 300.0; N = int(LEN*SR)
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(OUT, exist_ok=True)
SF = '/usr/share/sounds/sf2/FluidR3_GM.sf2'; rng = np.random.RandomState(7)
# ------------------------------------------------------------------ notes
class Tr:
    def __init__(s, prog, drums=False): s.prog, s.drums, s.ev = prog, drums, []
    def n(s, bar, beat, dur, p, v=90, hum=.012):
        t = (bar*4+beat)*BEAT+rng.uniform(-hum, hum)*(.4); s.ev.append((max(0, t), dur*BEAT, p, int(max(1, min(127, v+rng.uniform(-5, 5))))))
T = {k: Tr(*a) for k, a in dict(shami=(106,), koto=(107,), shaku=(77,), taiko=(116,), tom=(117,), str=(48,), trem=(44,), choir=(52,), oohs=(53,), bass=(34,), cb=(43,), gtr=(30,), gtr2=(29,), horn=(60,), bone=(57,), piano=(0,), harp=(46,), kit=(0, True), timp=(47,), vln=(40,), glock=(9,)).items()}
# theme: 8 bars (start beat, length, pitch)
TH = [(0,1.5,74),(1.5,.5,76),(2,2,77), (4,1.5,81),(5.5,.5,79),(6,2,76), (8,1,77),(9,1,76),(10,1,74),(11,1,72), (12,3,69),(15,1,72), (16,1.5,74),(17.5,.5,76),(18,1,77),(19,1,81), (20,2,82),(22,1,81),(23,1,79), (24,1.5,81),(25.5,.5,77),(26,1,76),(27,1,73), (28,4,74)]
CH = [(38,(62,65,69)),(36,(60,64,67)),(34,(58,62,65)),(33,(57,60,64)),(34,(58,62,65)),(31,(58,62,67)),(33,(57,61,64)),(38,(62,65,69))]
CW = [(34,(58,62,65)),(41,(57,60,65)),(36,(60,64,67)),(38,(57,62,65)),(34,(58,62,65)),(36,(58,60,64)),(33,(57,61,64)),(34,(58,62,65))]   # hopeful reharmonisation
def theme(tr, bar, v=90, tr_=0, stretch=1, a=0, b=32, leg=.96):
    for s, l, p in TH:
        if a <= s < b: tr.n(bar, (s-a)*stretch, l*stretch*leg, p+tr_, v+(6 if s % 4 == 0 else 0))
def pad(tr, bar, ch, v=60, stretch=1, tr_=0, a=0, b=8, octave=0):
    for i in range(a, b): [tr.n(bar, (i-a)*4*stretch, 4*stretch*1.02, p+tr_+octave, v) for p in ch[i][1]]
def low(tr, bar, ch, v=70, stretch=1, tr_=0, a=0, b=8, pat=None):
    for i in range(a, b):
        for q in (pat or [(0, 4)]): tr.n(bar, (i-a)*4*stretch+q[0]*stretch, q[1]*stretch*.95, ch[i][0]+tr_, v)
INS = [62, 63, 67, 69, 70, 74, 75, 79]
RIFF = [0, 0, 5, 0, 4, 3, 0, 2, 0, 1, 0, 3, 4, 3, 2, 1]; RIFF2 = [5, 4, 3, 5, 4, 3, 2, 4, 3, 2, 1, 3, 2, 1, 0, 1]
def shamiriff(bar, bars, v=100, tr_=0):
    for b in range(bars):
        r = RIFF2 if b % 4 == 3 else RIFF
        for i, d in enumerate(r): T['shami'].n(bar+b, i*.25, .24, INS[d]+tr_, v+(16 if i % 4 == 0 else 0)-(12 if i % 2 else 0))
def chug(bar, bars, roots, v=100, tr_=0, half=False):
    for b in range(bars):
        r = roots[b % len(roots)]+tr_; hits = [0, .5, .75, 1.5, 2, 2.5, 2.75, 3.5] if not half else [0, 1.5, 2, 3.5]
        for h in hits:
            for g in ('gtr', 'gtr2'): T[g].n(bar+b, h, .42 if not half else 1.2, r+12, v); T[g].n(bar+b, h, .42 if not half else 1.2, r+19, v-6)
            T['bass'].n(bar+b, h, .45 if not half else 1.3, r if r >= 28 else r+12, v+8)
def drums(bar, bars, v=108, style='drive', fill=True):
    k = T['kit']
    for b in range(bars):
        B = bar+b
        if style == 'drive':
            for h in (0, .5, 1.5, 2, 2.75, 3.5): k.n(B, h, .2, 36, v)
            for h in (1, 3): k.n(B, h, .2, 38, v+6); k.n(B, h, .2, 40, v-20)
            for h in range(8): k.n(B, h*.5, .2, 42 if h % 2 else 46, v-34)
        elif style == 'double':
            for h in range(16): k.n(B, h*.25, .2, 36, v-(0 if h % 4 == 0 else 18))
            for h in (1, 3): k.n(B, h, .2, 38, v+10)
            for h in range(4): k.n(B, h, .2, 51, v-24)
        elif style == 'half':
            for h in (0, .75, 2.75): k.n(B, h, .3, 36, v+4)
            k.n(B, 2, .3, 38, v+14); k.n(B, 2, .3, 40, v); [k.n(B, h, .2, 51, v-26) for h in range(4)]
        if b % 4 == 0: k.n(B, 0, 1, 49, v)
        if fill and b % 4 == 3: [k.n(B, 3+i*.25, .2, (50, 48, 45, 41)[i], v+2) for i in range(4)]
def taiko(bar, bars, v=100, pat=(0, .75, 1.5, 2, 3, 3.5)):
    for b in range(bars):
        for i, h in enumerate(pat): T['taiko'].n(bar+b, h, .5, 50 if h in (0, 2) else 57, v if h in (0, 2) else v-18); 
        T['tom'].n(bar+b, 0, .5, 43, v-6)
def hitall(bar, beat=0, root=38, v=118, l=1.5):
    T['kit'].n(bar, beat, 1, 49, v); T['kit'].n(bar, beat, 1, 57, v-10); T['kit'].n(bar, beat, .3, 36, 127); T['taiko'].n(bar, beat, 1, 48, 127); T['timp'].n(bar, beat, 1, root, v)
    for g in ('gtr', 'gtr2'): T[g].n(bar, beat, l, root+12, v); T[g].n(bar, beat, l, root+19, v)
    T['bass'].n(bar, beat, l, root, v)
    for p in (0, 7, 12, 15): T['bone'].n(bar, beat, l, root+12+p, v-14); T['str'].n(bar, beat, l, root+24+p, v-8)
# ------------------------------------------------------------------ arrangement
# 0-20 prologue
for b in range(1, 15): T['cb'].n(b, 0, 4.1, 26 if b % 4 < 2 else 38, 52)
for b, q in ((5, (62, 69, 74, 77)), (6, (60, 67, 72, 76)), (7, (58, 65, 70, 74)), (8, (57, 64, 69, 72)), (9, (58, 65, 74, 77)), (10, (55, 62, 70, 74))): [T['koto'].n(b, i*.5+(0 if i < 4 else 0), 2, q[i % 4]+(12 if i >= 4 else 0), 66-i*3) for i in range(8)]
theme(T['shaku'], 5, 74, 0, 1, 0, 24); pad(T['str'], 5, CH, 40, 1, 0, 0, 6)
for b in range(11, 15): [T['trem'].n(b, 0, 4.1, p, 48+(b-11)*14) for p in (62, 63, 69, 70)]
for i in range(8): T['koto'].n(15, .5*4+i*1, 1.2, [81, 79, 77, 75, 74, 70, 69, 67][i], 72-i*4); T['trem'].n(15, 2+i, 1.2, 74-i, 54)
for p in (38, 45, 50, 51, 57, 63): T['choir'].n(18, 1, 7, p+12, 108); T['str'].n(18, 1, 7, p, 92)
# 20-33 ten winters
for b in range(20, 32): T['cb'].n(b, 0, 4.1, (38, 38, 34, 34, 36, 36, 33, 33)[(b-20) % 8], 56)
theme(T['shaku'], 20, 84, 0, 1.5, 0, 32)
for b in range(20, 32): c = CH[int((b-20)/1.5) % 8][1]; [T['koto'].n(b, h, 1.5, c[i % 3]+(12 if i > 2 else 0), 60) for i, h in enumerate((0, 1, 1.5, 2.5, 3))]; [T['str'].n(b, 0, 4.05, p, 34) for p in c]
T['harp'].n(31, 0, 3, 74, 90); T['harp'].n(31, 0, 3, 81, 80)
# 33-44 the bamboo, the arrival
for b in range(33, 44): T['cb'].n(b, 0, 4.1, 26+12, 70); [T['taiko'].n(b, h, .5, 48, 56+(b-33)*5) for h in ((0, .75) if b < 38 else (0, .75, 2, 2.75))]
for b in range(35, 44): [T['trem'].n(b, 0, 4.1, p, 40+(b-35)*7) for p in (62, 63, 68, 69)[:2+(b-35)//3]]
for i in range(20): T['shami'].n(35+i//4, (i % 4)+.5*(i % 3 == 1), .4, INS[[0, 1, 0, 3, 2][i % 5]], 70)
for p in (50, 57, 62, 63, 69): T['choir'].n(41, 3, 9, p, 116)
for i in range(16): T['str'].n(43, i*.25, .3, 62+i, 70+i*3); T['taiko'].n(43, i*.25, .3, 50, 70+i*3)
# 44-50 title
hitall(44); hitall(45, 0, 34); hitall(46, 0, 31); hitall(46, 2, 33); shamiriff(47, 3, 104); chug(47, 3, [38, 34, 33]); drums(47, 3); theme(T['str'], 47, 104, 0, 1, 16, 28); theme(T['horn'], 47, 96, -12, 1, 16, 28)
# 50-62 battle A
shamiriff(50, 4, 112); chug(50, 4, [38, 38, 41, 36], 104); drums(50, 4); taiko(50, 4, 96)
T['shami'].n(54, 0, 2, 62, 90); hitall(55, 0); hitall(55, 1.25, 38, 100, .5); [T['kit'].n(55, 2+i*.25, .2, 38, 70+i*7) for i in range(8)]
shamiriff(56, 4, 116); chug(56, 4, [38, 41, 43, 36], 108); drums(56, 4, 112); taiko(56, 4, 100)
for h in (20, 50, 80, 110, 130, 150): hb, bt = 56+h//40, (h % 40)/10; [T['bone'].n(hb, bt, .5, p, 112) for p in (50, 57, 62, 65)]; T['kit'].n(hb, bt, .5, 57, 104)
for b in (60, 61): [T['str'].n(b, i*.25, .3, 62+[0, 3, 7, 12][i % 4]+(b-60)*5, 74+i*2) for i in range(16)]; [T['taiko'].n(b, i*.5, .3, 50, 70+i*5+(b-60)*8) for i in range(8)]
hitall(62, 0, 38, 124, 6); [T['choir'].n(62, 0, 7.8, p, 118) for p in (62, 65, 69, 74)]; taiko(63, 1, 110)
# 64-76 chorus
for rep, (bar, tr_) in enumerate(((64, 0), (72, 2))):
    n_ = 8 if rep == 0 else 4
    theme(T['str'], bar, 112, tr_, 1, 0, n_*4); theme(T['vln'], bar, 108, tr_+(12 if rep else 0), 1, 0, n_*4); theme(T['horn'], bar, 98, tr_-12, 1, 0, n_*4); pad(T['choir'], bar, CH, 92, 1, tr_, 0, n_)
    chug(bar, n_, [c[0] for c in CH], 106, tr_); drums(bar, n_, 114, 'double' if rep else 'drive'); taiko(bar, n_, 98); shamiriff(bar, n_, 86, tr_)
# 76-84 tunnel, clash, break
for b in range(76, 78): drums(b, 1, 100+(b-76)*10, 'double', False); [T['str'].n(b, i*.25, .3, 64+i//2+(b-76)*6, 90+i) for i in range(16)]; [T['choir'].n(b, 0, 4, p+(b-76)*2, 100+(b-76)*12) for p in (64, 67, 71)]; chug(b, 1, [40+(b-76)*2])
hitall(78, 0, 38, 127, 8); [T['choir'].n(78, 0, 8, p, 122) for p in (62, 69, 74, 77)]
hitall(80, 0, 27, 120, 3); [T['trem'].n(80, 0, 8, p, 90) for p in (63, 64, 70, 71)]; hitall(81, 0, 27, 112, 1); hitall(81, 2, 26, 116, 1); [T['trem'].n(82, 0, 3.9, p, 118) for p in (75, 76, 82, 83)]; hitall(82, 0, 26, 127, 3.5)
# 90-98 one thread of sound; 98-106 memory
for i, (b, p) in enumerate(((92, 74), (93, 76), (94, 77), (96, 69), (97, 72))): T['piano'].n(b, 0, 3, p, 34)
theme(T['piano'], 98, 66, 0, 1); theme(T['harp'], 98, 48, -12, 1); pad(T['str'], 98, CW, 50); low(T['cb'], 98, CW, 50, 1, 12); pad(T['oohs'], 102, CW, 56, 1, 0, 4, 8)
for b in range(8): [T['koto'].n(98+b, i*.5, 1.4, (CW[b][1]*2)[i % 6]+(12 if i % 6 > 2 else 0), 44) for i in range(8)]
# 106-112 wake
for b in range(106, 112): v = 40+(b-106)*13; [T['str'].n(b, i*.5, .45, [50, 57, 62, 65, 64, 62, 57, 53][i], v) for i in range(8)]; [T['trem'].n(b, 0, 4.1, p, v-6) for p in (62, 69)]; [T['taiko'].n(b, h, .5, 48, v+10) for h in ((0, 2) if b < 109 else (0, 1, 2, 3))]
[T['taiko'].n(111, i*.25, .3, 50, 60+i*4) for i in range(16)]; [T['kit'].n(111, 2+i*.125, .1, 38, 60+i*4) for i in range(16)]
# 112-121 triumph (half-time, up a tone)
hitall(112, 0, 40, 127, 3); theme(T['horn'], 112, 118, 2-12, 1); theme(T['bone'], 112, 104, 2-12, 1); theme(T['str'], 112, 116, 2, 1); theme(T['vln'], 112, 110, 14, 1); pad(T['choir'], 112, CH, 112, 1, 2); chug(112, 8, [c[0] for c in CH], 112, 2, True); drums(112, 8, 116, 'half'); taiko(112, 8, 104); hitall(120, 0, 40, 124, 3.5); [T['harp'].n(118+i//16, (i % 16)*.25, 1, 64+[0, 3, 7, 10, 12][i % 5]+12*(i//5 % 3), 80) for i in range(32)]
# 121-126 the bloom
for b, r in zip(range(121, 126), (38, 37, 39, 36, 33)): [T['choir'].n(b, 0, 4.1, r+12+p, 116) for p in (0, 6, 12, 15)]; [T['bone'].n(b, 0, 3.8, r+p, 104) for p in (0, 6, 12)]; T['timp'].n(b, 0, 2, r, 120); T['bass'].n(b, 0, 4, r-0, 110); taiko(b, 1, 108, (0, .5, 1.5, 2, 2.5, 3.5)); [T['trem'].n(b, 0, 4.1, r+36+p, 88) for p in (0, 1, 6)]
# 126-140 battle B
for k_, (bar, tr_) in enumerate(((126, 0), (134, 3))):
    n_ = 8 if k_ == 0 else 6
    shamiriff(bar, n_, 122, tr_); chug(bar, n_, [c[0] for c in CH], 114, tr_); drums(bar, n_, 118, 'double'); taiko(bar, n_, 108); theme(T['str'], bar, 116, tr_, 1, 0, n_*4); theme(T['vln'], bar, 112, tr_+12, 1, 0, n_*4); pad(T['choir'], bar, CH, 100, 1, tr_, 0, n_); theme(T['horn'], bar, 104, tr_-12, 1, 0, n_*4)
hitall(133, 0, 33, 127, 3.8)
# 140-150 storm + the great bell
for b in range(140, 144): [T['str'].n(b, i*.25, .3, 65+[0, 3, 7, 12][i % 4]+(b-140)*2, 92+(b-140)*7) for i in range(16)]; drums(b, 1, 104+(b-140)*6, 'double', False); [T['choir'].n(b, 0, 4.05, p+(b-140)*2, 104+(b-140)*6) for p in (53, 60, 65, 68)]; chug(b, 1, [41+(b-140)*2], 110)
hitall(142, 2, 45, 124, 2)
pad(T['choir'], 144, CW, 104, 1, 0, 0, 4); theme(T['vln'], 144, 104, 0, 1, 0, 16); theme(T['oohs'], 144, 96, 0, 1, 0, 16); pad(T['str'], 144, CW, 88, 1, 0, 0, 4); low(T['cb'], 144, CW, 90, 1, 0, 0, 4); [T['harp'].n(144+i//8, (i % 8)*.5, 1.5, (CW[i//8][1]*2)[i % 6]+12, 78) for i in range(32)]
[T['timp'].n(147, i*.25, .3, 38, 60+i*4) for i in range(16)]; hitall(148, 0, 34, 127, 6); [T['choir'].n(148, 0, 7, p, 124) for p in (58, 62, 65, 70, 77)]
[T['piano'].n(152, 2+i*.02, 4, p, 60) for i, p in enumerate((62, 69, 74))]
hitall(154, 0, 34, 104, 5); [T['choir'].n(154, 0, 8, p, 92) for p in (58, 65, 70, 74)]
# 156-180 dawn
pad(T['str'], 156, CW, 60); pad(T['oohs'], 157, CW, 62, 1, 0, 1, 7); theme(T['piano'], 156, 70, 0, 1, 0, 28); low(T['cb'], 156, CW, 56, 1, 0, 0, 7); [T['glock'].n(156+(50+i*20)//40, ((50+i*20) % 40)/10, 2, [86, 81, 89, 84, 86, 91, 93, 98][i], 62) for i in range(8)]
for b in range(7): [T['harp'].n(156+b, i*.5, 1.4, (CW[b][1]*2)[i % 6]+(12 if i % 6 > 2 else 0), 50) for i in range(8)]
for b in range(163, 171): c = CW[(b-163) % 8]; [T['str'].n(b, 0, 4.05, p, 40+(b-163)*3) for p in c[1]]; T['cb'].n(b, 0, 4.05, c[0], 48)
theme(T['koto'], 163, 62, 0, 1, 0, 8); theme(T['shaku'], 167, 80, 0, 1, 16, 32)
theme(T['str'], 171, 92, 0, 1); theme(T['vln'], 171, 84, 12, 1); theme(T['horn'], 171, 76, -12, 1); pad(T['oohs'], 171, CW, 80); pad(T['str'], 171, CW, 60); low(T['cb'], 171, CW, 74); [T['taiko'].n(171+b, h, .5, 48, 70) for b in range(8) for h in (0, 2.5)]
for b in range(8): [T['koto'].n(171+b, i*.5, 1.4, (CW[b][1]*2)[i % 6]+(12 if i % 6 > 2 else 0), 62) for i in range(8)]
[T['harp'].n(179, i*.25, 4, p, 60-i*3) for i, p in enumerate((46, 53, 58, 62, 65, 70, 74))]; [T['str'].n(179, 0, 3.5, p, 50) for p in (58, 62, 65)]
# ------------------------------------------------------------------ render stems
def render(k):
    tr = T[k]; m = mido.MidiFile(ticks_per_beat=960); t = mido.MidiTrack(); m.tracks.append(t); t.append(mido.MetaMessage('set_tempo', tempo=int(60e6/BPM))); ch = 9 if tr.drums else 0
    t.append(mido.Message('program_change', channel=ch, program=tr.prog)); ev = []
    for a, d, p, v in tr.ev: ev += [(a, 1, p, v), (min(LEN, a+max(.03, d)), 0, p, 0)]
    ev.sort(key=lambda e: (e[0], e[1])); last = 0
    for a, on, p, v in ev: tk = int(a/BEAT*960); t.append(mido.Message('note_on', channel=ch, note=int(p), velocity=v, time=max(0, tk-last))); last = max(last, tk)
    mf, wf = f'{OUT}/{k}.mid', f'{OUT}/{k}.wav'; m.save(mf); subprocess.check_call(['fluidsynth', '-ni', '-g', '.6', '-R', '0', '-C', '0', '-r', str(SR), '-F', wf, SF, mf], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    x, _ = sf.read(wf, dtype='float32'); os.remove(wf); y = np.zeros((N, 2), np.float32); L = min(N, len(x)); y[:L] = x[:L]; return y
def filt(x, f, kind='low', o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x, axis=0).astype(np.float32)
def noise(d): return rng.randn(int(d*SR)).astype(np.float32)
def tt(d): return np.arange(int(d*SR))/SR
def env(d, a=.003, dc=6.): t = tt(d); return np.minimum(1, t/a)*np.exp(-t*dc)
def sweep(d, f0, f1, curve=1.): t = tt(d); f = f0*(f1/f0)**((t/d)**curve); return np.sin(2*np.pi*np.cumsum(f)/SR)
def bp(x, lo, hi): return filt(x, [lo, hi], 'band')
def swept(d, f0, f1, q=.5):       # noise through a moving band: overlap-add
    x = noise(d); n = 2048; w = np.hanning(n); o = np.zeros(len(x)+n); fr = np.fft.rfftfreq(n, 1/SR)
    for i in range(0, len(x)-n, n//2): c = f0*(f1/f0)**(i/len(x)); o[i:i+n] += np.fft.irfft(np.fft.rfft(x[i:i+n]*w)*np.exp(-.5*(np.log((fr+1)/c)/q)**2))
    o = o[:len(x)]; return o/(np.abs(o).max()+1e-9)
def bell(f=138, d=7., br=1., dt=.0025):    # inharmonic temple-bell partials with beating pairs
    t = tt(d); o = np.zeros(len(t))
    for r, a, k in ((.5, .55, .35), (1, 1, .45), (1.19, .55, .7), (1.5, .35, .9), (2.0, .7, 1.), (2.52, .32, 1.6), (2.66, .28, 1.9), (3.01, .3, 2.3), (4.1, .22, 3.4), (5.43, .15, 5), (6.8, .1, 7), (8.2, .07, 10)): o += a*(br if r > 2 else 1)*np.exp(-t*k*6/d)*(np.sin(2*np.pi*f*r*t+r)+.7*np.sin(2*np.pi*f*r*(1+dt)*t))
    o += .6*np.convolve(noise(.02), np.ones(8)/8, 'same').repeat(1)[:1]*0; k = int(.03*SR); o[:k] += noise(.03)[:k]*np.linspace(.5, 0, k); return o/np.abs(o).max()
def boom(d=2.2, f=62): return np.tanh(2.2*(sweep(d, f*2.6, f*.5, .35)*env(d, .002, 2.2)+.35*filt(noise(d), 240)*env(d, .002, 6)*4))
def metal(d, fs, dc): t = tt(d); return sum(np.sin(2*np.pi*f*t+i)*np.exp(-t*dc*(1+i*.25))/(1+i*.3) for i, f in enumerate(fs))
def imp(d=.9): x = np.tanh(3*(sweep(d, 190, 38, .4)*env(d, .001, 6)+.9*bp(noise(d), 300, 5000)*env(d, .001, 22))); return x/np.abs(x).max()
def fx(name):
    r = rng.uniform
    if name == 'bell': return bell(146)*.75
    if name == 'bellbig': return bell(73, 9., .8)*.95+np.pad(boom(2.5, 50)*.5, (0, int(9*SR)-int(2.5*SR)))
    if name == 'tinybell': return bell(1480, 2.6, .7, .004)*.35
    if name == 'drop': return sweep(.35, 600, 1500, .4)*env(.35, .002, 16)*.5
    if name == 'wind': d = 9.; t = tt(d); x = bp(noise(d), 180, 900)*(.5+.3*np.sin(t*.9)+.2*np.sin(t*2.3+1)); return x*np.minimum(1, t/1.5)*np.minimum(1, (d-t)/2.5)*1.1
    if name == 'air': d = 6.; t = tt(d); return bp(noise(d), 80, 400)*np.sin(np.pi*t/d)*.6
    if name == 'crack': x = bp(noise(.7), 900, 9000)*env(.7, .001, 13); [x.__setitem__(slice(k, k+400), x[k:k+400]+noise(400/SR)*r(.4, 1)) for k in rng.randint(0, 12000, 9)]; return x*.9+metal(.7, (740, 1190, 1960), 9)*.25
    if name == 'boom': return boom()
    if name == 'drone': d = 6.; t = tt(d); return filt(np.sin(2*np.pi*55*t)+np.sin(2*np.pi*58.3*t)+.4*np.sign(np.sin(2*np.pi*36.7*t)), 260)*np.sin(np.pi*t/d)*.38
    if name == 'snuff': return bp(noise(.35), 500, 3000)*env(.35, .02, 14)*.8
    if name in ('choir', 'warm', 'voices'):
        d = 5.; t = tt(d); fr = {'choir': (146.8, 155.6, 220, 293.7), 'warm': (233.1, 293.7, 349.2, 466.2), 'voices': (349.2, 440, 523.3, 587.3)}[name]; x = sum(np.sign(np.sin(2*np.pi*f*(1+.004*np.sin(t*5.5+i))*t)) for i, f in enumerate(fr)); x = bp(x, 550, 950)+.5*bp(x, 1000, 1400)+.2*bp(x, 2400, 3100); return x*np.sin(np.pi*np.minimum(1, t/d))**.7*.12
    if name == 'step': return filt(noise(.16), 900)*env(.16, .004, 26)*1.6
    if name == 'cloth': return swept(.35, 700, 2600)*np.hanning(int(.35*SR))*.5
    if name == 'click': return metal(.12, (2300, 3900, 5200), 50)*.35
    if name == 'tick': return metal(.25, (3100, 4650, 6900), 22)*.25
    if name == 'shing': x = metal(1.6, (2350, 3130, 4210, 5630, 7450), 3.2); return x*.12*np.minimum(1, tt(1.6)/.05)+swept(1.6, 2500, 9000)*env(1.6, .05, 5)*.4
    if name == 'light': return bell(r(880, 1100), 2., .5, .003)*.22
    if name == 'lantern': return bp(noise(.6), 200, 1400)*env(.6, .01, 9)*.9+sweep(.6, 160, 90)*env(.6, .01, 8)*.4
    if name in ('swirl', 'petals'): d = 3.5; t = tt(d); return swept(d, 500, 3200)*(.6+.4*np.sin(t*14))*np.sin(np.pi*t/d)*.6
    if name in ('riser', 'charge'): d = 1.67 if name == 'riser' else 1.6; t = tt(d); return (swept(d, 200, 7000)*.7+.25*sweep(d, 80, 880))*(t/d)**2.2
    if name == 'suck': d = 1.; t = tt(d); return swept(d, 5000, 150)*(t/d)**3*1.0
    if name == 'impact': return imp()
    if name == 'slash': x = swept(.42, 5200, 700, .45)*env(.42, .012, 9); return x*1.0+metal(.42, (2900, 4400, 6100), 13)*.10
    if name == 'cut': return swept(1.4, 9000, 1200, .35)*env(1.4, .004, 4)*1.0+metal(1.4, (3520, 5274, 7040), 2.6)*.18
    if name == 'whoosh': d = .6; return swept(d, 300, 2400)*np.hanning(int(d*SR))**1.4*.9
    if name == 'pop': return imp(.4)*.7+bp(noise(.4), 1500, 7000)*env(.4, .001, 16)*.6
    if name == 'clang': k = r(.88, 1.15); return metal(1.1, [f*k for f in (820, 1330, 2140, 2960, 4210, 5700)], 5)*.24+np.pad(imp(.5), (0, int(1.1*SR)-int(.5*SR)))*.5
    if name == 'shatter': x = np.zeros(int(2.4*SR)); [x.__setitem__(slice(k, k+int(.5*SR)), x[k:k+int(.5*SR)]+metal(.5, (r(2000, 7000), r(3000, 9000)), 14)*r(.1, .35)) for k in rng.randint(0, int(1.6*SR), 46)]; x[:int(.9*SR)] += imp(); return x
    if name == 'heart': d = .7; return sweep(d, 70, 42)*env(d, .006, 9)*1.2
    if name == 'splash_mute': return filt(noise(1.6), 380)*env(1.6, .06, 3)*1.8
    if name == 'grab': return imp(.5)*.8+bp(noise(.5), 400, 1800)*env(.5, .001, 20)*.5
    if name == 'spark': return bp(noise(.8), 3000, 11000)*env(.8, .001, 7)*(rng.rand(int(.8*SR)) > .7)*.8
    if name == 'shout': d = 1.6; return (np.tanh(3*bp(sweep(d, 330, 392)+sweep(d, 220, 262), 200, 2600))*.25+swept(d, 900, 3800)*.4)*env(d, .02, 2.6)
    if name == 'shriek': d = 1.8; t = tt(d); return np.tanh(2*(np.sin(2*np.pi*np.cumsum(1800+500*np.sin(t*31)-t*420)/SR)+np.sin(2*np.pi*np.cumsum(1910+450*np.sin(t*27)-t*500)/SR)))*np.sin(np.pi*t/d)*.16
    return np.zeros(10)
def place(buf, x, t, g=1., pan=0.):
    i = int(t*SR); n = min(len(x), N-i)
    if n > 0: th = (pan+1)*np.pi/4; buf[i:i+n, 0] += x[:n]*g*np.cos(th)*1.3; buf[i:i+n, 1] += x[:n]*g*np.sin(th)*1.3
def reverb(x, d=2.4, hf=5200, pre=.02):
    t = tt(d); ir = np.stack([rng.randn(len(t)), rng.randn(len(t))], 1)*np.exp(-t*6.0/d)[:, None]; ir = filt(filt(ir, hf), 180, 'high'); ir /= np.sqrt((ir**2).sum(0)); p = np.zeros((int(pre*SR), 2)); ir = np.vstack([p, ir]); return np.stack([fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1).astype(np.float32)
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    MIX = dict(shami=(.95, -.25, .18), koto=(.95, .25, .35), shaku=(.95, .05, .5), taiko=(1.5, 0, .3), tom=(.8, 0, .3), str=(.85, 0, .35), trem=(.6, .1, .4), choir=(.75, 0, .5), oohs=(.7, 0, .5), bass=(.95, 0, 0), cb=(1.0, 0, .2), gtr=(.42, -.75, .06), gtr2=(.42, .75, .06), horn=(.75, -.2, .4), bone=(.7, .2, .35), piano=(1., 0, .4), harp=(.8, .3, .45), kit=(1.05, 0, .1), timp=(1.1, 0, .35), vln=(.62, -.15, .4), glock=(.6, .3, .5))
    with ThreadPoolExecutor(4) as ex: stems = dict(zip(MIX, ex.map(render, MIX)))
    music = np.zeros((N, 2), np.float32); send = np.zeros((N, 2), np.float32)
    for k, (g, pan, rv) in MIX.items():
        x = stems[k]
        if k in ('gtr', 'gtr2'): x = filt(np.tanh(x*3)*.5, 5200)
        x = x*g*np.array([min(1, 1-pan), min(1, 1+pan)], np.float32); music += x; send += x*rv
    music += reverb(send, 2.6)*.75; 
    os.environ['SC'] = '.25'; import film_b                    # cue sheet lives beside the animation
    sfx = np.zeros((N, 2), np.float32); duck = np.ones(N, np.float32); var = {}
    for start, cues in [(0, [c for c in film_b.CUES if c[1] != 'silence'])]:
        for (n, name, g) in cues:
            k = (name, len([1 for c in var if c[0] == name]) % 4); 
            if (name, 'n') not in var: var[(name, 'n')] = 0
            i = var[(name, 'n')] % 4; var[(name, 'n')] += 1
            if (name, i) not in var: var[(name, i)] = np.asarray(fx(name), np.float32)
            t = (start+n)/24; place(sfx, var[(name, i)], t, g*.62, rng.uniform(-.35, .35) if name in ('slash', 'clang', 'whoosh', 'pop', 'step', 'tick', 'light', 'snuff', 'lantern', 'crack') else 0)
            if name in ('boom', 'impact', 'bellbig') and g >= .7: a = int(t*SR); m = min(N-a, int(.45*SR)); duck[a:a+m] = np.minimum(duck[a:a+m], 1-.38*np.exp(-np.arange(m)/SR*7))
    sfx += reverb(sfx, 2.2, 6500)*.30
    g = np.ones(N, np.float32)                                  # the demon eats the sound
    def gate(b0, f0, b1, f1, lvl, rel=.25):
        a, b = int((b0*40+f0)/24*SR), int((b1*40+f1)/24*SR); g[a:b] = lvl; r = int(rel*SR); g[b:b+r] = np.linspace(lvl, 1, r); q = int(.05*SR); g[a-q:a] = np.linspace(1, lvl, q)
    gate(83, 0, 90, 0, 0., .05); gate(77, 36, 78, 0, .0, .005); gate(149, 34, 152, 20, 0., .05)
    gs = np.ones(N, np.float32); a, b = int(83*40/24*SR), int(84*40/24*SR); gs[a:b] = 0; a, b = int(150*40/24*SR), int((150*40+23)/24*SR); gs[a:b] = 0
    # cross-check: silence is total, then reverb tail is cut with it
    fade = np.ones(N, np.float32); fade[-int(1.2*SR):] = np.linspace(1, 0, int(1.2*SR))
    rms = lambda x: np.sqrt((x**2).mean()); music *= .115/rms(music[int(104*SR):int(124*SR)]); mx = (music*(duck*g)[:, None]+sfx*.42*gs[:, None])*fade[:, None]
    # glue: soft-knee bus compression then look-ahead limiter
    e = np.sqrt(np.convolve((mx**2).mean(1), np.ones(4800)/4800, 'same')); mx *= (np.minimum(1, (.16/np.maximum(e, 1e-6))**.4))[:, None]*1.5
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    pk = np.abs(mx).max(1); gr = np.minimum(1, .78/np.maximum(pk, 1e-6)); gr = uniform_filter1d(minimum_filter1d(gr, 481), 241); mx *= gr[:, None]
    sf.write(f'{OUT}/score.wav', np.clip(mx, -.95, .95), SR, subtype='PCM_24'); print('peak', np.abs(mx).max())
    for b in range(0, 180, 10): s = mx[int(b*BAR*SR):int((b+10)*BAR*SR)]; print(b, 'rms dB %.1f' % (20*np.log10(rms(s)+1e-9)), end=' | ')
