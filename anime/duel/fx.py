"""Effects: brush slashes, cel fire, petals, bolts, distant fighters."""
from rig import *
def petals(f, n=60, seed=0, wind=(-160, 90), size=17, a=1., c='#ff7fa6', cs='#b5265c', t=None, up=False, dark=False):
    t = f.t if t is None else t
    for i in range(n):
        z = hr(.45, 1.6, i, seed); x = (hr(0, W+300, i, seed, 1)+wind[0]*z*t+50*sin(t*1.3+i)) % (W+300)-150; y = (hr(0, H+300, i, seed, 2)+wind[1]*z*t*(1+.2*h1(i))) % (H+300)-150
        petal1(f, x, y, size*z, t*hr(-3, 3, i)+i, t*hr(2, 5, i)+i, a, c, cs)
def petal1(f, x, y, s, a, fl, al=1., c='#ff7fa6', cs='#b5265c'):
    k = cos(fl); f.c.save(); f.c.translate(x, y); f.c.rotate(math.degrees(a)); f.c.scale(s/50, s/50*(abs(k)*.85+.15))
    f.c.drawPath(PET, P(c if k > 0 else cs, al)); f.c.drawPath(PETS, P(cs, al*.8)); f.c.restore()
def embers(f, n=50, seed=0, c='#ff4a3a', v=-190, wind=60, a=1., size=1., x0=0, x1=W, y0=0, y1=H):
    w, h = x1-x0, y1-y0
    for i in range(n):
        z = hr(.4, 1.5, i, seed); x = x0+(hr(0, w, i, seed, 1)+wind*z*f.t+30*sin(f.t*2.3+i)) % w; y = y0+(hr(0, h, i, seed, 2)+v*z*f.t) % h
        k = a*(.5+.5*sin(f.t*9*z+i)); f.em(oval(x, y, 3.2*z*size, 3.2*z*size), c, k)
        f.g.drawCircle(x, y, 8*z*size, P(c, k*.5, mode=PLUS))
def mist(f, y, h, c='#b7c9ee', a=.4, v=20, seed=0):
    for i in range(3): x = ((i*900+v*f.t*(1+i*.3)+seed*311) % 2900)-900; f.timg('mist', x, y-h/2, x+1300, y+h/2, c, a)
def slash(f, cx, cy, r, a0, a1, p, w=70, c='#ffb52e', core='#fff8dc', back='#c22a1f', sq=1., r0=0., n=44, glow=1., tx=0):
    """calligraphic crescent. p 0..1 life: sweeps, then erodes."""
    if p <= 0 or p >= 1: return
    hd = eo(p, 0, .34, 3); tl = ei(p, .12, 1., 1.6); e = int(clamp(p*1.25-.22)*11); a0_, a1_ = lerp(a0, a1, tl*.8), lerp(a0, a1, hd)
    def arc(k, dw): 
        pts, ws = [], []
        for i in range(n): u = i/(n-1); an = lerp(a0_, a1_, u); q = (r+k)*(1+.05*p); x, y = cos(an)*q, sin(an)*q*sq; x, y = rot(x, y, r0); pts.append((cx+x, cy+y)); ws.append(dw*sin(pi*u**.72)**.8+.5)
        return pts, ws
    q, ws = arc(-w*.34, w*1.5); f.ribbon(q, ws, back, .95, f'brush{min(11, e+4)}', 1, 0, glow=.20*glow)
    q, ws = arc(-w*.1, w*1.12); f.ribbon(q, ws, cm(back, c, .55), 1, f'brush{min(11, e+3)}', 1, 0)
    q, ws = arc(w*.08, w*.80); f.ribbon(q, ws, c, 1, f'brush{min(11, e+2)}', 1, 0, glow=.24*glow)
    q, ws = arc(w*.34, w*.26*(1-p*.6)); f.ribbon(q, ws, core, 1, f'brush{min(11, e+2)}', 1, 0, glow=.24*glow)
    if p < .5: q, ws = arc(w*.55, 3.4); f.em(smooth(q[4:], False), core, 1-p*2, 3.4, gw=8)
def ring(f, x, y, r, w, c='#ffcf5a', a=1., sq=1., rough=0., rot_=0., n=90, seed=0):
    """brushed shock ring: broken, uneven, thins as it spreads"""
    if a <= 0 or r <= 1: return
    sd = int(w*7)+seed
    for k in range(3):
        s0 = hr(0, TAU, k, sd); ln = hr(1.3, 2.0, k, sd, 1); m = 34; q = []
        for i in range(m): an = s0+ln*i/(m-1); rr = r*(1+.035*sin(an*3+sd)+.02*sin(an*7+k)); u, v = rot(cos(an)*rr, sin(an)*rr*sq, rot_); q.append((x+u, y+v))
        f.ribbon(q, [w*1.15*a*sin(pi*(i/(m-1)))**.7*hr(.7, 1.2, i//3, k, sd)+.4 for i in range(m)], c, min(1, a*1.4), f'brush{3+k*2}', 0, 1, glow=.30)
def sparks(f, x, y, p, n=26, sp=520, seed=0, c='#ffd2c4', g=700, dirn=None, spread=pi, w=5, life=.6):
    t = p*life
    for i in range(n):
        a = (dirn if dirn is not None else 0)+hr(-spread, spread, i, seed); v = sp*hr(.35, 1.4, i, seed, 1); l = hr(.5, 1, i, seed, 2)
        if p > l: continue
        dr = 1-math.exp(-3.2*t); x1, y1 = x+cos(a)*v*dr*.6, y+sin(a)*v*dr*.6+g*t*t*.5; dr0 = 1-math.exp(-3.2*max(0, t-.045)); x0, y0 = x+cos(a)*v*dr0*.6, y+sin(a)*v*dr0*.6+g*max(0, t-.045)**2*.5
        f.em(poly([(x0, y0), (x1, y1)], False), c, 1-p/l*.5, w*(1-p/l)+1, gw=6)
def burst(f, x, y, r, p, c='#fff6f2', n=9, seed=0, a=1.):
    """impact flash: a needle star, a torn white core, gone in a few frames"""
    if not 0 <= p < 1: return
    k = eo(p, 0, .35, 2); q = (1-p)**1.2; r = r*.80
    for w_, cc, gk in ((1.9, '#ff3a50', 1.4), (1., c, 1.)):
        for i in range(n):
            an = i*TAU/n+hr(-.30, .30, i, seed)+seed*1.3; ln = r*hr(.30, .75, i, seed, 1)*(2.0 if i % 4 == 0 else 1)*k; b = r*.034*q*w_*hr(.6, 1.3, i, seed, 2); ca, sa = cos(an), sin(an); s0 = r*.10*p; f.em(poly([(x+ca*s0-sa*b, y+sa*s0+ca*b), (x+ca*ln, y+sa*ln), (x+ca*s0+sa*b, y+sa*s0-ca*b)]), cc, a*min(1, q*1.5), gk=gk)
    core = [(x+cos(t_)*r*.13*q*hr(.7, 1.35, int(j_), seed, 5), y+sin(t_)*r*.13*q*hr(.7, 1.35, int(j_), seed, 5)) for j_, t_ in enumerate(np.linspace(0, TAU, 15)[:-1])]; f.em(poly(core), c, a); f.soft(x, y, r*.75*q, '#ff8a90', .55*a*q)
def smoke(f, x, y, r, p, c='#dfe6f7', cs='#8d9cc4', n=9, seed=0, up=.4):
    """cel smoke: puffs billow, then get eaten away from below until only crescents remain"""
    if not 0 < p < 1: return
    A, B = skia.Path(), skia.Path(); eat = ei(p, .25, 1, 1.5)
    for i in range(n):
        an = i/n*TAU+seed; d = r*eo(p, 0, 1, 2.4)*hr(.55, 1.1, i, seed); s = r*hr(.30, .52, i, seed, 1)*(.45+.55*eo(p, 0, .3)); px, py = x+cos(an)*d, y+sin(an)*d*.45-up*r*p; e = hr(-.5, .5, i, seed, 4)
        for q, k, o in ((A, 1., 0), (B, .84, .15)):
            cc = circ(px-o*s, py-o*s, s*k)
            if eat > 0: cc = skia.Op(cc, circ(px+e*s*.9, py+s*(2.05-2.0*eat)*.62, s*(.35+.72*eat)), skia.PathOp.kDifference_PathOp) or cc
            q.addPath(cc)
    f.c.drawPath(A, P(cs, .95)); f.c.drawPath(B, P(c, .95))
def radial_lines(f, x=W/2, y=H/2, r0=430, n=90, c='#ffffff', a=1., seed=None, w=17, glow=0.):
    sd = f.n//2 if seed is None else seed; p = skia.Path()
    for i in range(n):
        an = (i+h1(i, sd))/n*TAU; r = r0*hr(.75, 1.6, i, sd, 1); d = hr(.2, 1, i, sd, 2)*w/1500; p.moveTo(x+cos(an)*r, y+sin(an)*r*.72); p.lineTo(x+cos(an-d)*2300, y+sin(an-d)*2300); p.lineTo(x+cos(an+d)*2300, y+sin(an+d)*2300); p.close()
    f.c.drawPath(p, P(c, a)); 
    if glow: f.g.drawPath(p, P(c, a*glow, mode=PLUS))
def speed_lines(f, n=60, c='#ffffff', a=.8, v=5200, seed=0, w=6, ang=0., y0=-100, y1=H+100, L=700):
    f.c.save(); f.c.translate(W/2, H/2); f.c.rotate(math.degrees(ang)); f.c.translate(-W/2, -H/2)
    for i in range(n):
        z = hr(.4, 1.6, i, seed); l = L*z; x = (hr(0, 1, i, seed, 1)*(W+2*l)-v*z*f.t) % (W+2*l)-l*1.2; y = lerp(y0, y1, h1(i, seed, 2)); q = w*z
        f.c.drawPath(poly([(x, y), (x+l*.2, y-q/2), (x+l, y), (x+l*.2, y+q/2)]), P(c, a*clamp(z*.7)))
    f.c.restore()
def kanji(f, ch, x, y, size, p, c='#fffaf0', back='#c22a1f', font='YujiBoku-Regular', rotz=-.06, glow=.0):
    """stamped brush kanji with an ink blot"""
    if p <= 0: return
    s = 1+1.5*(1-eo(p, 0, .12)); a = eo(p, 0, .08)*(1-ei(p, .78, 1)); f.push(x, y, s, rotz)
    f.timg('ink', -size*.86, -size*.86, size*.86, size*.86, back, a); f.text(ch, 0, size*.36, size, c, a, font, .5, glow=glow); f.pop()
def bars(f, k=1., h=138):
    f.barh = h*k
    if k > 0: f.c.save(); f.c.resetMatrix(); f.c.scale(SC, SC); f.c.drawRect(skia.Rect.MakeWH(W, h*k), P('#000')); f.c.drawRect(skia.Rect.MakeLTRB(0, H-h*k, W, H), P('#000')); f.c.restore()
PET = smooth([(-50, 0, 0), (-20, -30), (24, -34), (50, -8), (46, 6, 0), (52, 16), (18, 32), (-22, 24)]); PETS = smooth([(-50, 0, 0), (-10, 4), (40, 4, 0), (18, 32), (-22, 24)])

# ------------------------------------------------------------- cel fire: advected, domain-warped noise cut into flat bands
_N = {}
def tile(seed=0, n=512):
    if seed not in _N:
        r = np.random.RandomState(seed); fy = np.fft.fftfreq(n)[:, None]; fx = np.fft.fftfreq(n)[None]; k = np.hypot(fx, fy)*n; k[0, 0] = 1; sp = np.fft.fft2(r.randn(n, n))*(k > 1.5)*np.exp(-(k/22)**2)/k**1.5; a = np.real(np.fft.ifft2(sp)); a = (a-a.mean())/a.std(); _N[seed] = clip01(.5+a*.21).astype(np.float32)
    return _N[seed]
def smp(N, u, v): return cv2.remap(N, (u*512 % 512).astype(np.float32), (v*512 % 512).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
LW, LH = 480, 270
_yy, _xx = [a.astype(np.float32)*(W/LW) for a in np.mgrid[0:LH, 0:LW]]
RED = (('#0d0209', .93), ('#5a0616', .96), ('#c00d24', 1.), ('#ff2438', 1.), ('#ff7a5e', 1.)); BLUE = (('#070a24', .8), ('#1c2f8a', .9), ('#4a86ea', 1.), ('#a5dcff', 1.), ('#ffffff', 1.)); GOLD = (('#1a0508', .8), ('#8a2a10', .9), ('#ee7a1e', 1.), ('#ffc648', 1.), ('#fff6d0', 1.))
TH = (.0, .09, .26, .50, .80)
_lut = {}
def cel(X, th, cols, k):      # threshold a field into flat colour bands, softened over one pixel
    key = (tuple(th), id(cols), k)
    if key not in _lut:
        v = np.linspace(-.2, 1.4, 8192, dtype=np.float32); o = np.zeros((8192, 4), np.float32)
        for t_, (c, al) in zip(th, cols): o += (np.array([*[q*al for q in rgb(c)], al], np.float32)-o)*clip01((v-t_)*k+.5)[:, None]
        _lut[key] = (clip01(o)*255).astype(np.uint8).view(np.uint32).ravel()
    q = cv2.max(cv2.min((X+.2)*(8191/1.6), 8191.), 0.).astype(np.uint16); return np.take(_lut[key], q).view(np.uint8).reshape(*X.shape, 4)
def fire(f, mask, vel=(0, -260), size=620, cols=RED, a=1., seed=0, ridge=.38, warp=.20, glow=.42, t=None, gain=1.35, polar=None, st=2.1):
    """mask: 0..1 array on the 480x270 field (design coords _xx,_yy). vel in design px/s."""
    t = f.t2 if t is None else t; N, M = tile(seed), tile(seed+1); x, y = (_xx, _yy) if polar is None else polar; vm = math.hypot(*vel)+1e-6; pol = polar is not None; ex, ey = vel[0]/vm, vel[1]/vm; u, v = (-x*ey+y*ex)/size, (x*ex+y*ey)/size/st; du, dv = (0., vm*t/size/st) if not pol else (vel[0]*t/size, vel[1]*t/size/st); u, v = (u, v) if not pol else (x/size, y/size/st)
    e = .55 if polar is None else 1.; q1 = smp(M, u*e-du*.5, v*e-dv*.5)-.5; q2 = smp(N, u*e+.37-du*.6, v*e+.61-dv*.6)-.5; n = smp(N, u-du+warp*q1*2, v-dv+warp*q2*2); r = 1-np.abs(2*n-1)*2.1; q = ridge*clip01(r)**1.4+(1-ridge)*n; m2 = smp(M, u*2-du*1.7, v*2-dv*1.7)-.5
    x_ = (q+.10*m2)*gain-1.12*(1-mask); x_[mask <= 0] = -1; X = cv2.resize(x_, (W, H), interpolation=cv2.INTER_CUBIC)
    im = cel(X, TH, cols, 34); r_ = skia.Rect.MakeWH(W, H); im = cv2.resize(im, (PW, PH), interpolation=cv2.INTER_LINEAR if SC > 1 else cv2.INTER_AREA) if SC != 1 else im
    f.c.save(); f.c.resetMatrix(); f.c.drawImage(img_from(im), 0, 0, skia.SamplingOptions(), P(a=a)); f.c.restore()
    if glow:
        k = clip01((x_-.2)*6)[..., None]*a*glow; g = (np.dstack([np.broadcast_to(np.array(rgb(cols[2][0]), np.float32), (LH, LW, 3))*k, k])*255).astype(np.uint8); f.g.save(); f.g.resetMatrix(); f.g.scale(SC/4, SC/4); f.g.drawImageRect(img_from(g), r_, LINEAR, P(mode=PLUS)); f.g.restore()
def mrad(cx, cy, r, soft=.5, sy=1.): return clip01((1-np.hypot(_xx-cx, (_yy-cy)/sy)/max(r, 1.))/soft)
def mbottom(y, h): return clip01((_yy-y)/h)
def mside(x, w, sg=1): return clip01(sg*(x-_xx)/w)
def polarc(cx, cy, k=1.):       # coordinates for fire that swirls round a point
    dx, dy = _xx-cx, _yy-cy; r = np.hypot(dx, dy)+1; return (np.arctan2(dy, dx)/TAU*620*3, 900*np.log(r/90)*k), r
def tunnel(f, cx, cy, sp=1.6, hole=150, cols=RED, seed=3, a=1., spin=.35, gain=.95):
    (u, v), r = polarc(cx, cy); (fire)(f, clip01((r-hole)/260), vel=(620*2*spin*.5, 520*sp), size=620, cols=cols, seed=seed, a=a, polar=(u, v), warp=.22, gain=gain)
_ft = {}
def flametex(f, cols=RED, seed=0, L=900., w=60., cut=0.):
    """one animated strip of cel flame: x runs along the whip, y across it"""
    key = (f.n//1, id(cols), seed % 4, round(cut, 1)); 
    if key in _ft: return _ft[key]
    if len(_ft) > 24: _ft.clear()
    tw, th = 768, 128; u, v = np.meshgrid(np.linspace(0, 1, tw, dtype=np.float32), np.linspace(-1, 1, th, dtype=np.float32)); N, M = tile(seed % 4), tile(seed % 4+1); t = f.t2; U = u*1.15-t*1.25+seed*.37
    b = smp(M, u*.9-t*.7, v*.10+t*.1)-.5; v2 = v+b*.75*(.25+u); n = smp(N, U, v2*.17+.5+seed*.21); n2 = smp(M, u*2.6-t*2.2, v2*.30)-.5
    m = clip01(1-np.abs(v2)**1.7)*clip01((1-u)*3.2)**.8*clip01(u*9)**.7; x = m*1.22+(n-.5)*1.7+n2*.36-.66-cut*(1.2+u); x[np.abs(v) > .985] = -1; x[:, -3:] = -1
    X = cv2.resize(x, (tw*2, th*2), interpolation=cv2.INTER_CUBIC); _ft[key] = img_from(cel(X, (.02, .13, .34, .60, .86), cols, 22)); return _ft[key]
def flamerib(f, pts, ws, cols=RED, seed=0, a=1., glow=.4, cut=0.):
    """flame that flows along a path"""
    m = len(pts)
    if m < 3 or a <= 0: return
    im = flametex(f, cols, seed, cut=cut); tw, th = im.width(), im.height(); pa, n = normals(pts); ws = np.asarray(ws, float)[:, None]; A, B = pa+n*ws, pa-n*ws; pos, tc = [], []
    for i in range(m): u = i/(m-1)*(tw-1); pos += [skia.Point(*A[i]), skia.Point(*B[i])]; tc += [skia.Point(u, 1), skia.Point(u, th-1)]
    v = skia.Vertices(skia.Vertices.kTriangleStrip_VertexMode, pos, tc); sh = im.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, LINEAR); f.c.drawVertices(v, P(a=a, shader=sh))
    if glow: f.g.drawVertices(v, P(a=a*glow, mode=PLUS, shader=sh))
def tendril(f, x, y, ang, L, p, w=46, curl=2.2, seed=0, cols=RED, t=None, fade=1.):
    """a whip of flame that grows along a curling path (p 0..1 grow, then burns off)"""
    if p <= 0 or p >= 1: return
    t = f.t2 if t is None else t; n = 48; pts = []; a = ang; px, py = x, y; st = L/n; sg = 1 if h1(seed) > .5 else -1
    for i in range(n): pts.append((px, py)); a += curl/n*(1+1.6*i/n)*sg+.12*sin(i*.45-t*7+seed)+.06*sin(i*.9+t*5); px += cos(a)*st; py += sin(a)*st
    hd = eo(p, 0, .5, 2); tl = ei(p, .45, 1, 1.6); i0, i1 = int(tl*(n-5)), max(int(tl*(n-5))+4, int(hd*n)); q = pts[i0:i1]; m = len(q)
    flamerib(f, q, [w*1.75*(.55+.45*sin(pi*min(1, .25+j/m)))*(1-.35*j/m) for j in range(m)], cols, seed, fade, cut=.55*ss(p, .55, 1), glow=.22)
def claws(f, cx, cy, r, a0, a1, p, w=46, n=4, gap=74, r0=0., sq=1., k=1.):      # parallel rakes, not concentric rings
    am = (a0+a1)/2+r0; R = r*1.25; h = abs(a1-a0)*.36*(1 if a1 > a0 else -1); mid = (a0+a1)/2
    for i in range(n):
        o = gap*1.05*(i-(n-1)/2)-r*.25; e = hr(.75, 1.05, i, 7)*(1-.10*abs(i-(n-1)/2)); slash(f, cx+cos(am)*o, cy+sin(am)*o*sq, R, mid-h*e, mid+h*e, clamp(p-.04*i, 0, 1), w=w*(1.15-.16*abs(i-(n-1)/2)), c='#e0142e', core='#ffb09c', back='#14020a', r0=r0, sq=sq, glow=k*.45)
def moonslash(f, cx, cy, r, a0, a1, p, w=90, r0=0., sq=1., k=1., pet=26, seed=0):
    slash(f, cx, cy, r, a0, a1, p, w=w, c='#86c8ff', core='#ffffff', back='#2434a8', r0=r0, sq=sq, glow=k)
    if 0 < p < 1 and pet:
        for i in range(pet):
            u = h1(i, seed); b = clamp((p-.25*u)/(1-.25*u)); an = lerp(a0, a1, u); q = r*(1+.55*eo(b, 0, 1, 2)*hr(.3, 1.2, i, seed, 2)); x, y = rot(cos(an)*q, sin(an)*q*sq, r0); petal1(f, cx+x, cy+y+160*b*b, hr(12, 34, i, seed, 3), an+b*6, f.t*9+i, 1-ei(b, .6, 1))
def bolt(f, x0, y0, x1, y1, seed=0, c='#ff2a3c', core='#ffe8e2', w=9, amp=70, br=3, a=1., n=16):
    def path(a_, b_, s, am, n): return [(lerp(a_[0], b_[0], i/n)+(hr(-am, am, i, s) if 0 < i < n else 0), lerp(a_[1], b_[1], i/n)+(hr(-am, am, i, s, 1) if 0 < i < n else 0)) for i in range(n+1)]
    q = path((x0, y0), (x1, y1), seed, amp, n); f.em(poly(q, False), c, a, w, gw=w*2.2); f.em(poly(q, False), core, a, w*.36, gw=2)
    for k in range(br): i = 2+int(h1(seed, k)*(n-4)); p = q[i]; d = (x1-x0)*.28, (y1-y0)*.28; b = rot(*d, hr(-1.1, 1.1, seed, k, 1)); r = path(p, add(p, b), seed+k+9, amp*.5, 7); f.em(poly(r, False), c, a, w*.45, gw=w); f.em(poly(r, False), core, a, w*.16)
def pburst(f, x, y, p, n=90, r=900, seed=0, size=30, g=260, dirn=None, spread=pi, c='#ff7fa6', cs='#b5265c'):
    if not 0 < p < 1: return
    for i in range(n):
        an = (dirn or 0)+hr(-spread, spread, i, seed); b = clamp(p*hr(.8, 1.25, i, seed, 4)); d = r*hr(.15, 1.1, i, seed, 1)*eo(b, 0, 1, 3); petal1(f, x+cos(an)*d+40*sin(f.t*3+i)*b, y+sin(an)*d+g*b*b, size*hr(.5, 1.5, i, seed, 2), an+b*7, f.t*8+i, 1-ei(b, .7, 1), c, cs)
def debris(f, x, y, p, n=26, sp=900, seed=0, c='#2a1526', rim='#ff5a4a', s=30, g=1500):
    if not 0 < p < 1: return
    t = p*1.1
    for i in range(n): an = hr(-pi, 0, i, seed); v = sp*hr(.3, 1.2, i, seed, 1); f.push(x+cos(an)*v*t, y+sin(an)*v*t+g*t*t*.5, s/40*hr(.4, 1.5, i, seed, 2), t*hr(-9, 9, i)); f.cel(poly([(-26, -14), (12, -24), (30, 6), (-6, 22)]), c, '#10060f', rim, L=(-6, -8), w=2.5); f.pop()
def cap(f, s, a0, a1, n=None):
    n = f.n if n is None else n; a = ss(n, a0, a0+14)*(1-ss(n, a1-14, a1))
    if a > 0: f.caps.append((s, 1026, 44, a))
# ------------------------------------------------------------- distant fighters (figures against the moon)
class FP:
    def __init__(s, lean=0., hf=(60, -20), hb=(-40, 10), ff=(50, 130), fb=(-50, 130), sw=-.4, head=0.): s.v = [lean, *hf, *hb, *ff, *fb, sw, head]
    @staticmethod
    def mix(a, b, t): o = FP(); o.v = [lerp(x, y, t) for x, y in zip(a.v, b.v)]; return o
RUN = [FP(.75, (-40, 30), (-70, 20), (95, 95), (-110, 70), 2.7), FP(.8, (-46, 26), (-60, 34), (10, 130), (-40, 60), 2.75), FP(.75, (-40, 30), (-70, 20), (-105, 75), (90, 100), 2.7), FP(.8, (-46, 26), (-60, 34), (-40, 62), (12, 130), 2.75)]
def runp(t, sp=2.6): x = t*sp % 1*4; i = int(x); return FP.mix(RUN[i % 4], RUN[(i+1) % 4], x-i)
LEAP = FP(.5, (-60, -60), (-80, -40), (80, 60), (-70, 90), -2.6); CUT0 = FP(-.2, (-40, -130), (-60, -120), (70, 100), (-80, 110), -2.3); CUT1 = FP(.6, (110, 30), (90, 40), (90, 90), (-120, 90), .7); GUARD = FP(.1, (70, -50), (40, -30), (60, 125), (-70, 125), -1.2); FALL = FP(-1.1, (-70, -90), (60, -110), (70, 30), (40, 80), 1.9)
CLAW0 = FP(-.3, (-90, -120), (-100, -60), (80, 80), (-60, 120), 0); CLAW1 = FP(.7, (140, 30), (60, 90), (70, 110), (-130, 70), 0)
def fighter(f, x, y, s, p, who='r', vel=(0, 0), flip=False, rim='#8fb4ff', body=None, r=0., glow=1., t=None):
    t = f.t2 if t is None else t; lean, hfx, hfy, hbx, hby, ffx, ffy, fbx, fby, sw, hd = p.v; f.push(x, y, 1, r, -s if flip else s, s); c0, c1 = body or (('#7a0f1c', '#22060f') if who == 'r' else ('#1c0a18', '#07030a')); vx, vy = (-vel[0] if flip else vel[0]), vel[1]; tl = (-clamp(vx/900, -1, 1)*90, -clamp(vy/900, -1, 1)*70+20)
    ch = rot(0, -92, lean); nk = rot(0, -112, lean); hp = add(nk, rot(6, -26, lean*.5+hd)); wv = lambda k: 10*sin(t*11+k)
    def limb(a, b, l1, l2, bend, w, c=c1): m, e = ik(a, b, l1, l2, bend); f.cel(taper([a, mix(a, m, .5), m, mix(m, e, .5), e], w), c, c1, None, L=(-3, -4), w=2.2); return e
    F2 = ('#17101f', '#0a0610')
    for (fx, fy), sg in (((fbx, fby), 0), ((ffx, ffy), 1)):      # hakama legs
        m, e = ik((sg*14-7, 0), (fx, fy), 72, 72, -1); d = add(e, (tl[0]*.35+wv(sg*2)*.5, tl[1]*.2)); f.cel(smooth([(sg*14-26, -8), (sg*14+16, -8), add(m, (20, 0)), add(e, (17, -8)), add(d, (-24, -4)), add(m, (-24, 6))]), F2[0], F2[1], rim if sg else None, L=(-6, -4), w=2.2)
    if who == 'd':      # long burning coat tails
        for k in range(3): f.cel(smooth([(-20+k*14, -20), (6+k*12, -16), add((18+k*10, 60), mix((0, 0), tl, .7)), (*add((-10+k*8+wv(k), 130), mix((0, 0), tl, 1.7)), 0), add((-26+k*8, 50), mix((0, 0), tl, .8))]), c0, c1, '#d0142a', L=(-5, -3), w=2.2)
    e0 = limb(add(ch, (-8, 4)), add(ch, (hbx, hby)), 58, 56, 1, [15, 14, 12, 10, 8], c1)
    f.cel(smooth([add(nk, (-24, 2)), add(nk, (20, 0)), add(ch, (32, 14)), (24, -6), (22, 12), (-26, 12), (-28, -8), add(ch, (-32, 14))]), c0, c1, rim, L=(-8, -5), w=2.4)
    if who == 'r':
        f.cel(poly([(-26, -6), (24, -6), (24, 6), (-26, 6)]), '#a88a5c', '#5a4430', None, w=2)
        an = sw; a_ = add(ch, (hfx, hfy)); m, e1 = ik(add(ch, (8, 2)), a_, 58, 56, 1); b0 = add(e1, rot(-34, 0, an)); b1 = add(e1, rot(16, 0, an)); b2 = add(e1, rot(178, -7, an)); f.line(poly([b0, b1], False), '#1a0c14', 7); f.em(taper([b1, mix(b1, b2, .6), b2], [4.6, 4.2, .6], True), '#eaf6ff', 1, gk=.8*glow)
        f.g.drawPath(poly([b1, b2], False), P('#6fb4ff', .5*glow, 14, mode=PLUS))
    e1 = limb(add(ch, (8, 2)), add(ch, (hfx, hfy)), 58, 56, 1, [16, 15, 13, 10, 8], c0)
    for e, sg in ((e1, 1), (e0, 0)):      # hanging sleeves
        if sg or who == 'd': sh = add(ch, (8*sg, 0)); mm = mix(sh, e, .55); f.cel(smooth([add(sh, (0, -10)), add(e, (4, -9)), add(e, (0, 9)), (*add(add(mm, (0, 58)), add(tl, (wv(sg), 0))), 0), add(sh, (-10, 16))]), c0, c1, rim if sg else None, L=(-6, -6), w=2.2)
        if who == 'd':
            dr = math.atan2(e[1]-ch[1], e[0]-ch[0])
            for q in (-.55, -.2, .15, .5): f.em(taper([e, add(e, rot(18, 0, dr+q)), add(e, rot(40, 5, dr+q*.7))], [4, 3.4, .5], True), '#ff3040', 1, gk=.8)
    if who == 'r':
        f.cel(circ(*hp, 15), '#c98f86', '#5a2a34', None, w=2); f.push(*add(hp, (-1, -7)), 1, lean*.55+hd); f.cel(smooth([(-64, 8, 0), (0, -36, 0), (64, 8, 0), (0, 15)]), '#b98d5e', '#5a3a2c', '#ffe6c0', L=(-9, -7), w=2.4); f.pop()
        for k in (0, 1): f.cel(taper([add(hp, (-8, 8)), add(add(hp, (-24, 14+k*6)), mix((0, 0), tl, .4)), add(add(hp, (-34, 20+k*12+wv(k))), tl)], [4, 3, .6], True), '#d8c8b0', '#8a7060', None, w=1.6)
    else:
        f.cel(circ(*hp, 15), '#d08a96', '#5c2036', None, w=2)
        for k in range(9): an = -2.9+k*.36; tp = add(add(hp, rot(34+8*h1(k), 0, an)), add(mix((0, 0), tl, .32), (wv(k)*.5, 0))); f.cel(poly([add(hp, rot(15, 0, an-.35)), tp, add(hp, rot(15, 0, an+.35))]), '#22091a', '#0a0308', '#c2142c' if k % 3 == 0 else None, L=(-3, -3), w=1.8)
        ex = add(hp, (9, -1)); f.em(circ(*ex, 3.2), '#ff3040', 1, gk=2); f.soft(*ex, 26, '#ff1020', .8)
    f.pop()
