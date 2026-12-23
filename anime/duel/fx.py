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
def slash(f, cx, cy, r, a0, a1, p, w=70, c='#ffb52e', core='#fff8dc', back='#c22a1f', sq=1., r0=0., n=130, glow=1., tx=0):
    """an arc of light: razor-bright outer edge, streaked energy dragging behind it. p 0..1 life: sweeps, then burns off"""
    if p <= 0 or p >= 1: return
    hd = eo(p, 0, .34, 3); tl = ei(p, .12, 1., 1.6); a0_, a1_ = lerp(a0, a1, tl*.8), lerp(a0, a1, hd); im = slashtex(back, c, core, int(clamp(p*1.25-.2)*12), int(r) % 3); tw, th = im.width(), im.height(); sh = im.makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, LINEAR); pos, tc, edge = [], [], []
    for i in range(n):
        u = i/(n-1); an = lerp(a0_, a1_, u); q1 = r*(1+.05*p)+w*.55; q0 = q1-w*3.1*(sin(pi*u**.72)**.7*.93+.07); ca, sa = cos(an), sin(an)*sq
        for q, v in ((q1, th-1), (max(q0, 4), 1)): x, y = rot(ca*q, sa*q, r0); pos.append(skia.Point(cx+x, cy+y)); tc.append(skia.Point(u*(tw-1), v))
        x, y = rot(ca*(q1-w*.10), sa*(q1-w*.10), r0); edge.append((cx+x, cy+y))
    v = skia.Vertices(skia.Vertices.kTriangleStrip_VertexMode, pos, tc); f.c.drawVertices(v, P(shader=sh)); f.g.drawVertices(v, P(a=min(1, .30*glow), mode=PLUS, shader=sh))
    ln = [w*.075*sin(pi*(i/(n-1))**.8)*(1-p)**.7+.3 for i in range(n)]; f.em(taper(edge, ln), core, 1, gk=.8*glow)
_sl = {}
def slashtex(back, c, core, e, sd):
    k = (back, c, core, e, sd)
    if k not in _sl:
        if len(_sl) > 60: _sl.clear()
        w, h = 1024, 256; u, v = np.meshgrid(np.linspace(0, 1, w, dtype=np.float32), np.linspace(0, 1, h, dtype=np.float32)); N, M = tile(sd), tile(sd+2); st = smp(N, u*.10+sd*.3, v*1.5)*.55+smp(M, u*.16, v*4.2)*.30+smp(N, u*.05+.4, v*.35)*.35; q = e/12
        x = 1.15*np.exp(-((1-v)/.05)**1.2)+.74*v**2.6*clip01(st*1.9-.45)+.42*v**1.3*clip01(st*1.6-.35)+.10*v**5; x *= clip01(v*7)*clip01((1-v)*60)*clip01(u*5)**1.3*(.45+.55*u)*clip01((1-u)*22); x -= q*(1.25-.9*clip01(st*1.8-.35))*(1.15-.4*u)
        _sl[k] = img_from(cel(x, (.02, .16, .42, .68, .95), ((back, 0.), (back, .55), (c, .85), (core, .97), ('#ffffff', 1.)), 0, k[:3]))
    return _sl[k]
def ring(f, x, y, r, w, c='#ffcf5a', a=1., sq=1., rough=0., rot_=0., n=90, seed=0):
    """shock front: a thin hot rim with light trailing inside it"""
    if a <= 0 or r <= 1: return
    f.push(x, y, 1, rot_, 1, sq); R = r*1.04; k = clamp(w*3.2/r, .05, .5); q = [lambda v, a_=a: skia.Color4f(*rgb(c), clamp(v*a_)).toColor()][0]
    sh = skia.GradientShader.MakeRadial(skia.Point(0, 0), R, [q(0), q(.10), q(.55), q(1.), q(0)], [0, 1-k, 1-k*.28, .955, 1.])
    f.c.drawCircle(0, 0, R, P(a=1, mode=PLUS, shader=sh)); f.g.drawCircle(0, 0, R, P(a=.8, mode=PLUS, shader=sh)); f.pop()
def sparks(f, x, y, p, n=26, sp=520, seed=0, c='#ffd2c4', g=700, dirn=None, spread=pi, w=5, life=.6):
    t = p*life
    for i in range(n):
        a = (dirn if dirn is not None else 0)+hr(-spread, spread, i, seed); v = sp*hr(.35, 1.4, i, seed, 1); l = hr(.5, 1, i, seed, 2)
        if p > l: continue
        dr = 1-math.exp(-3.2*t); x1, y1 = x+cos(a)*v*dr*.6, y+sin(a)*v*dr*.6+g*t*t*.5; dr0 = 1-math.exp(-3.2*max(0, t-.045)); x0, y0 = x+cos(a)*v*dr0*.6, y+sin(a)*v*dr0*.6+g*max(0, t-.045)**2*.5
        f.em(poly([(x0, y0), (x1, y1)], False), c, 1-p/l*.5, w*(1-p/l)+1, gw=6)
def burst(f, x, y, r, p, c='#fff6f2', n=9, seed=0, a=1., hue=None):
    """impact flash: white-hot core, soft rays of light, one long lens streak"""
    if not 0 <= p < 1: return
    k = eo(p, 0, .35, 2); q = (1-p)**1.3; h = hue or ('#ff3c8c', '#7a5cff', '#3aa8ff')[seed % 3]; f.push(x, y)
    for i in range(n*3):
        an = i*TAU/(n*3)+hr(-.2, .2, i, seed)+seed*1.3; ln = r*hr(.35, 1.0, i, seed, 1)*(1.9 if i % 5 == 0 else 1)*k; b = ln*.045*hr(.5, 1.5, i, seed, 2); ca, sa = cos(an), sin(an); sh = lin((0, 0), (ca*ln, sa*ln), [skia.Color4f(1, 1, 1, .85*q*a).toColor(), skia.Color4f(*rgb(h), .55*q*a).toColor(), skia.Color4f(*rgb(h), 0).toColor()], [0, .30, 1]) if False else skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(ca*ln, sa*ln)], [skia.Color4f(1, 1, 1, .8*q*a).toColor(), skia.Color4f(*rgb(h), .5*q*a).toColor(), skia.Color4f(*rgb(h), 0).toColor()], [0, .28, 1])
        t_ = poly([(0, 0), (ca*ln-sa*b, sa*ln+ca*b), (ca*ln+sa*b, sa*ln-ca*b)]); f.c.drawPath(t_, P(mode=PLUS, shader=sh)); f.g.drawPath(t_, P(a=.5, mode=PLUS, shader=sh))
    sl = r*1.9*k; f.em(taper([(-sl, 0), (-sl*.3, 0), (0, 0), (sl*.3, 0), (sl, 0)], [.2, r*.004*q, r*.016*q, r*.004*q, .2]), c, a*q); f.pop(); f.soft(x, y, r*.34*(.6+k), '#ffffff', min(1, 1.3*q)*a); f.soft(x, y, r*1.6, h, .55*a*q)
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
    """streaks of light flying outward past the lens"""
    for i in range(n):
        an = hr(0, TAU, i, 5); z = hr(.5, 1.5, i, 7); u = (h1(i, 9)+f.t*2.6*z) % 1; q = r0*.8+1500*u**1.7; l = 40+520*u*z; ca, sa = cos(an), sin(an)*.8; b = (1.2+5*u)*z*w/17; k = a*ss(u, 0, .15)*(1-ss(u, .8, 1))*.9
        f.em(poly([(x+ca*q, y+sa*q), (x+ca*(q+l*.8)-sa*b, y+sa*(q+l*.8)+ca*b), (x+ca*(q+l), y+sa*(q+l)), (x+ca*(q+l*.8)+sa*b, y+sa*(q+l*.8)-ca*b)]), c, k, gk=.7)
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
def frc(u): u = np.asarray(u, np.float32); return (u-np.floor(u))*512
def smp(N, u, v): return cv2.remap(N, frc(u), frc(v), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
LW, LH = 480, 270
_yy, _xx = [a.astype(np.float32)*(W/LW) for a in np.mgrid[0:LH, 0:LW]]
RED = (('#22033c', 0.), ('#7a0a5a', .58), ('#ee1450', .84), ('#ff5a9a', .96), ('#fff0f8', 1.)); BLUE = (('#0a0a4a', 0.), ('#1430c0', .55), ('#1c8eff', .82), ('#86e4ff', .95), ('#ffffff', 1.)); GOLD = (('#2a0a08', 0.), ('#8a2a10', .5), ('#ee7a1e', .8), ('#ffc648', .95), ('#fff6d0', 1.)); VIO = (('#12033c', 0.), ('#4a10b8', .60), ('#a02cff', .84), ('#f07cff', .95), ('#ffffff', 1.))
TH = (.02, .22, .50, .78, 1.12)
_lut = {}
def cel(X, th, cols, k=0, key=None):      # map a field through a continuous glow ramp (premultiplied, part additive)
    key = (tuple(th), key or id(cols))
    if key not in _lut:
        v = np.linspace(-.2, 1.4, 8192, dtype=np.float32); al = np.interp(v, th, [a for _, a in cols], left=0); al = np.where(v < th[0], 0, al); lum = np.interp(v, th, [.0, .62, 1., 1., 1.], left=0); o = np.stack([np.interp(v, th, [rgb(c)[i] for c, _ in cols])*lum for i in range(3)]+[al*.86+.14*al**3], 1); o[:, :3] = np.minimum(o[:, :3], 1); o[:, 3] = np.clip(o[:, 3], 0, 1)
        o[:, :3] = np.minimum(o[:, :3], np.maximum(o[:, 3:], 1e-6)); _lut[key] = (clip01(o)*255+.5).astype(np.uint8).copy().view(np.uint32).ravel()
    q = cv2.max(cv2.min((X+.2)*(8191/1.6), 8191.), 0.).astype(np.uint16); return np.take(_lut[key], q).view(np.uint8).reshape(*X.shape, 4)
def fire(f, mask, vel=(0, -260), size=620, cols=RED, a=1., seed=0, ridge=.16, warp=.13, glow=.42, t=None, gain=1.35, polar=None, st=3.3):
    """mask: 0..1 array on the 480x270 field (design coords _xx,_yy). vel in design px/s."""
    t = f.t2 if t is None else t; N, M = tile(seed), tile(seed+1); x, y = (_xx, _yy) if polar is None else polar; vm = math.hypot(*vel)+1e-6; pol = polar is not None; ex, ey = vel[0]/vm, vel[1]/vm; u, v = (-x*ey+y*ex)/size, (x*ex+y*ey)/size/st; du, dv = (0., vm*t/size/st) if not pol else (vel[0]*t/size, vel[1]*t/size/st); u, v = (u, v) if not pol else (x/size, y/size/st)
    e = .55 if polar is None else 1.; q1 = smp(M, u*e-du*.5, v*e-dv*.5)-.5; q2 = smp(N, u*e+.37-du*.6, v*e+.61-dv*.6)-.5; n = smp(N, u-du+warp*q1*2, v-dv+warp*q2*2); r = 1-np.abs(2*n-1)*1.7; q = ridge*clip01(r)**1.2+(1-ridge)*n; m2 = smp(M, u*2.3-du*1.7, v*1.5-dv*1.7)-.5
    x_ = (q+.24*m2-.14)*gain-1.05*(1-mask); x_[mask <= 0] = -1; X = cv2.resize(x_, (W, H), interpolation=cv2.INTER_CUBIC)
    im = cel(X, TH, cols, 34); r_ = skia.Rect.MakeWH(W, H); im = cv2.resize(im, (PW, PH), interpolation=cv2.INTER_LINEAR if SC > 1 else cv2.INTER_AREA) if SC != 1 else im
    f.c.save(); f.c.resetMatrix(); f.c.drawImage(img_from(im), 0, 0, skia.SamplingOptions(), P(a=a)); f.c.restore()
    if glow:
        k = clip01((x_-.12)*1.5)[..., None]*a*glow*1.25; g = (np.dstack([np.broadcast_to(np.array(rgb(cols[2][0]), np.float32), (LH, LW, 3))*k, k])*255).astype(np.uint8); f.g.save(); f.g.resetMatrix(); f.g.scale(SC/4, SC/4); f.g.drawImageRect(img_from(g), r_, LINEAR, P(mode=PLUS)); f.g.restore()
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
    tw, th = 768, 128; u, v = np.meshgrid(np.linspace(0, 1, tw, dtype=np.float32), np.linspace(-1, 1, th, dtype=np.float32)); N, M = tile(seed % 4), tile(seed % 4+1); t = f.t2; U = u*.62-t*1.5+seed*.37
    b = smp(M, u*.9-t*.7, v*.10+t*.1)-.5; v2 = v+b*.75*(.25+u); n = smp(N, U, v2*.42+.5+seed*.21); n2 = smp(M, u*1.3-t*2.6, v2*.95)-.5
    m = clip01(1-np.abs(v2)**1.7)*clip01((1-u)*3.2)**.8*clip01(u*9)**.7; x = m*(.92-.50*u)+(n-.5)*1.05*(.6+.4*m)+n2*.34*m-.22-cut*(1.2+u); x[np.abs(v) > .985] = -1; x[:, -3:] = -1
    X = cv2.resize(x, (tw*2, th*2), interpolation=cv2.INTER_CUBIC); _ft[key] = img_from(cel(X, (.0, .22, .50, .80, 1.12), cols)); return _ft[key]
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

# ================================================================ light, glass and sky
def motes(f, n=40, seed=0, c='#bfe6ff', a=1., v=-60, big=1.):
    """out-of-focus specks of light at every depth"""
    for i in range(n):
        z = hr(.3, 1., i, seed)**2; s = (2+26*z**2)*big; x = (hr(0, W+200, i, seed, 1)+(30+160*z)*f.t*(1 if i % 2 else -.5)+20*sin(f.t+i)) % (W+200)-100; y = (hr(0, H+200, i, seed, 2)+v*(1+3*z)*f.t) % (H+200)-100; k = a*(.35+.65*abs(sin(f.t*1.7+i*2.1)))*(1-.72*z)
        f.c.drawCircle(x, y, s, P(c, k*.8, mode=PLUS, blur=s*.35 if s > 5 else None)); f.g.drawCircle(x, y, s*1.3, P(c, k*.55, mode=PLUS))
_ob = {}
def orbtex(n, cols, seed=0, void=False, sz=640):
    """a sphere of plasma: swirling interior, bright shell, crackling core"""
    key = (n, id(cols), seed, void)
    if key in _ob: return _ob[key]
    if len(_ob) > 4: _ob.clear()
    t = n/FPS; y, x = np.mgrid[-1.6:1.6:sz*1j, -1.6:1.6:sz*1j].astype(np.float32); d = np.hypot(x, y); th = np.arctan2(y, x)/TAU; N, M = tile(seed), tile(seed+3); z = np.sqrt(np.clip(1-d*d, 0, 1)); sw = .9*np.exp(-d*1.6); ca, sa = np.cos(sw*3+t*.8), np.sin(sw*3+t*.8); u, v = (x*ca-y*sa)/(1.25+z)*.62, (x*sa+y*ca)/(1.25+z)*.62
    q1, q2 = smp(M, u*.8+t*.10, v*.8)-.5, smp(N, u*.8+.3, v*.8-t*.12)-.5; n1 = smp(N, u+q1*.5+t*.05, v+q2*.5); n2 = smp(M, u*2.6+q2*.8, v*2.6-t*.22+q1*.8); r = clip01(1-np.abs(2*n1-1)*2.4)
    ins = .02+.34*n1+.62*r**2.6*(1-.4*z)+.25*(n2-.5); wob = 1+.030*(smp(N, th*2+t*.2, d*0+.3)-.5)+.02*(smp(M, th*6-t*.5, d*0+.7)-.5); e = d/wob
    shell = np.exp(-np.abs(e-.965)/.030)*.75+np.where(e < 1, clip01(e)**7*.55, 0); core = 1.75*np.exp(-(d/(.17+.05*(n2-.5)))**1.3)+.55*np.exp(-(d/.42)**2)*(.6+1.2*(n2-.3)); X = np.where(e < 1, ins*(1-.45*z)+core+.0, 0)+shell
    if void: X = np.where(e < 1, clip01((d-.55)/.45)**2.2*(ins+.5), 0)+shell*1.3
    fl = smp(N, th*3-t*.12, np.log(d+.05)*.35-t*.35); X = X+np.where(e >= 1, np.exp(-(e-1)/.16)*(.15+.85*fl)*.85, 0)*clip01((1.58-d)*5); a = cel(X, (.0, .24, .56, .92, 1.38), cols).copy()
    if void: k = clip01((.92-e)*9)[..., None]; a = a.astype(np.float32); a[..., :3] *= 1-k*clip01(1-X)[..., None]*.9; a[..., 3:] = np.maximum(a[..., 3:], k*255); a = a.astype(np.uint8)
    _ob[key] = img_from(a); return _ob[key]
def orb(f, x, y, r, cols=VIO, a=1., seed=0, void=False, light=1.):
    if r < 2 or a <= 0: return
    im = orbtex(f.n, cols, seed, void); R = r*1.6; rc = skia.Rect.MakeLTRB(x-R, y-R, x+R, y+R); light *= .6 if void else 1; f.soft(x, y, r*5.2, cols[2][0], .42*a*light); f.soft(x, y, r*2.2, cols[2][0], .16*a*light); f.g.drawCircle(x, y, r*.92, P('#000000', a if void else 0)); f.c.drawImageRect(im, rc, CUBIC, P(a=a)); f.g.drawImageRect(im, rc, LINEAR, P(a=a*.30, mode=PLUS))
    if not void: f.soft(x, y, r*.55, '#ffffff', .55*a)
CUBIC = skia.SamplingOptions(skia.CubicResampler.Mitchell())
def orbarcs(f, x, y, r, seed=0, c='#ff8ad0', n=5, a=1.):      # lightning crawling over a sphere
    for k in range(n):
        sd = f.n//3*7+k*13+seed; an = hr(0, TAU, sd); a1 = an+hr(.5, 1.5, sd, 1)*(1 if k % 2 else -1); r1 = r*hr(.95, 1.55, sd, 2); bolt(f, x+cos(an)*r*.92, y+sin(an)*r*.92, x+cos(a1)*r1, y+sin(a1)*r1, sd, c, '#ffffff', max(1.6, r*.012), r*.10, 2, a, 12)
_sh = {}
def shardimg(i, b, cols):
    """one faceted splinter, lit from one side; b = blur level"""
    if (i, b, cols) not in _sh:
        z = 320; s_ = skia.Surface(z, z); c = s_.getCanvas(); c.translate(z/2, z/2); m = 5+i % 3; el = hr(.35, .8, i, 4); rt = hr(0, 3, i, 5); q = [rot(cos(k/m*TAU+hr(-.3, .3, i, k))*105*hr(.65, 1.15, i, k, 1), sin(k/m*TAU+hr(-.3, .3, i, k))*105*el*hr(.65, 1.15, i, k, 1), rt) for k in range(m)]; ct = (hr(-22, 22, i, 8), hr(-16, 16, i, 9))
        for k in range(m):
            p0, p1 = q[k], q[(k+1) % m]; mx, my = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2; l = clamp(.5-.5*(mx*.6+my*.8)/70*1.0+hr(-.25, .25, i, k, 6)); c.drawPath(poly([ct, p0, p1]), P(cm(cols[0], cols[1], l**1.6))); c.drawPath(poly([ct, p0, p1]), P(cols[2], .10+.25*l, 1.2))
            if l > .55: c.drawPath(poly([p0, p1], False), P(cols[2], .95, 4.5))
        a = s_.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType); a = cv2.GaussianBlur(a, (0, 0), (.6, 5, 13)[b]); _sh[(i, b, cols)] = img_from(a)
    return _sh[(i, b, cols)]
GLASS_V = ('#1a0f3a', '#b79cff', '#f4e6ff'); GLASS_B = ('#0a1440', '#7cc4ff', '#f0fbff'); STONE = ('#0a0618', '#4a3a78', '#ff8ac8')
def shards(f, n=40, seed=0, cols=GLASS_V, a=1., x=W/2, y=H/2, spread=1500, push=0., t=None, layer=None, size=1., spin=1., up=0.):
    """splinters hanging in the air around (x, y): slow turn, real depth of field. push 0..1 throws them outward. layer 'b' behind / 'f' in front"""
    t = f.t if t is None else t
    for i in range(n):
        z = h1(i, seed); fr = z > .62
        if layer == 'b' and fr or layer == 'f' and not fr: continue
        an = hr(0, TAU, i, seed, 1); d = spread*(.12+.88*math.sqrt(h1(i, seed, 2)))*(.15+.85*push if push else 1)*(1+.10*t*(z+.3)); px, py = x+cos(an)*d*(.7+z*.7), y+sin(an)*d*.72*(.7+z*.7)-up*t*(20+90*z); s = (22+46*z+(150*(z-.62)/.38*2.0 if fr else 0))*size*hr(.6, 1.3, i, seed, 3); b = 2 if z > .86 or z < .10 else 1 if fr or z < .28 else 0
        w, h = s*(.42+.58*abs(cos(t*spin*hr(.3, 1.4, i, seed, 4)+i))), s; k = a*(.72 if b == 2 else 1.); c = f.c; c.save(); c.translate(px, py); c.rotate(math.degrees(t*spin*hr(-.7, .7, i, seed, 5)+i)); c.drawImageRect(shardimg(i % 14, b, cols), skia.Rect.MakeLTRB(-w, -h, w, h), LINEAR, P(a=k)); c.restore()
        tw = max(0, sin(t*2.2*spin+i*1.7))**14
        if tw > .1 and b < 2: f.soft(px, py, s*1.3, cols[2], tw*a)
def _galaxy(L, cx, cy, r, tilt, ang, col, core, sd, arms=2):
    h, w = L.shape[:2]; x0, x1, y0, y1 = int(max(0, cx-r*1.3)), int(min(w, cx+r*1.3)), int(max(0, cy-r*1.3)), int(min(h, cy+r*1.3))
    if x1 <= x0 or y1 <= y0: return
    y, x = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = x-cx, y-cy; u, v = dx*cos(ang)+dy*sin(ang), (-dx*sin(ang)+dy*cos(ang))/tilt; d = np.hypot(u, v)/r+1e-4; th = np.arctan2(v, u); N = tile(sd % 5); sp = .5+.5*np.cos(arms*(th-3.6*np.log(d+.05))); n = smp(N, u/r*.35+.5, v/r*.35+sd*.1); n2 = smp(N, u/r*1.3, v/r*1.3); arm = sp**2.2*np.exp(-d*2.6)*(.35+1.5*n)*(.5+n2)*clip01((1.25-d)*3); co = np.exp(-(d/.13)**1.1)*1.5; st = (np.random.RandomState(sd).rand(*d.shape) > 1-.030*np.exp(-d*2.2)*(.3+sp)).astype(np.float32)*.8
    L[y0:y1, x0:x1] += arm[..., None]*np.array(rgb(col), np.float32)*1.7+co[..., None]*np.array(rgb(core), np.float32)+st[..., None]*np.array([.85, .93, 1.], np.float32)*np.exp(-d)[..., None]
def cosmosimg(kind='b'):
    """painted deep space, made once. kind b: the ronin's sky, r: the demon's"""
    fp = f'{CACHE}/cosmos_{kind}3.npy'
    if (kind, 'c') not in _sh:
        if not os.path.exists(fp):
            w, h = 4608, 2592; rs = np.random.RandomState(11 if kind == 'b' else 23); y, x = np.mgrid[0:h//4, 0:w//4].astype(np.float32); x /= w/4; y /= h/4; N, M = tile(6), tile(9); q1, q2 = smp(M, x*.55, y*.35)-.5, smp(N, x*.55+.4, y*.35+.2)-.5; n1 = smp(N, x*.62+q1*.7, y*.40+q2*.7); n2 = smp(M, x*1.5+q2*.9, y*.9+q1*.9); n3 = smp(N, x*3.6+q1, y*2.1+q2); f_ = clip01((n1*.62+n2*.28+n3*.16-.42)*2.6); rd = clip01(1-np.abs(2*n2-1)*2.6)*f_
            c0, c1, c2, c3 = (('#02031a', '#0c2cc8', '#28b4ff', '#8a3cff') if kind == 'b' else ('#08010f', '#5a0a78', '#ff1e5a', '#ff5ad0')); k = [np.array(rgb(c), np.float32) for c in (c0, c1, c2, c3)]; band = np.exp(-((y-.62+.28*(x-.5))/.26)**2); L = k[0]+f_[..., None]**1.2*k[1]*(.45+.9*band[..., None])+(rd**2.2*(.10+.8*band))[..., None]*k[2]*.85+(clip01(n1-.55)*2.2*clip01(n3*1.4-.3))[..., None]*k[3]*.8
            L += (np.exp(-(((x-.56)/.16)**2+((y-.70)/.10)**2))*(.5+n3))[..., None]*np.array([1., .80, .92], np.float32)*.95; L = cv2.resize(L, (w, h), interpolation=cv2.INTER_CUBIC)
            for a_ in ((.24, .24, 560, .45, .35), (.80, .20, 380, .60, -.5), (.90, .66, 300, .35, .9), (.10, .70, 330, .5, -.3), (.47, .12, 170, .4, 1.1), (.64, .40, 150, .7, .2), (.36, .55, 130, .45, -1.0), (.55, .86, 210, .4, .5)): i = int(a_[2]); _galaxy(L, a_[0]*w, a_[1]*h, a_[2], a_[3], a_[4], ('#4aa8ff', '#9a6aff', '#5ad8ff')[i % 3] if kind == 'b' else ('#ff3c7a', '#c040ff', '#ff7a5a')[i % 3], '#fff2f8', i)
            S = np.zeros((h, w), np.float32); m = 9000; S[rs.randint(2, h-2, m), rs.randint(2, w-2, m)] = rs.rand(m)**4*3.2+.35; S = cv2.GaussianBlur(S, (0, 0), 1.0)*3.4; B = np.zeros((h, w), np.float32); m = 170; B[rs.randint(30, h-30, m), rs.randint(30, w-30, m)] = rs.rand(m)**2*900+120; g_ = cv2.GaussianBlur(B, (0, 0), 7)*.42+cv2.GaussianBlur(B, (0, 0), 2)*.10; g_ += cv2.GaussianBlur(B, (0, 0), sigmaX=26, sigmaY=.9)*.16+cv2.GaussianBlur(B, (0, 0), sigmaX=.9, sigmaY=26)*.16
            L += S[..., None]*np.array([.9, .96, 1.], np.float32)+g_[..., None]*np.array([.62, .85, 1.] if kind == 'b' else [1., .62, .82], np.float32); L = 1-np.exp(-L*1.25); o = np.dstack([(clip01(L)*255).astype(np.uint8), np.full((h, w), 255, np.uint8)]); np.save(f'{fp}.{os.getpid()}.npy', o); os.replace(f'{fp}.{os.getpid()}.npy', fp)
        _sh[(kind, 'c')] = np.load(fp)
    return _sh[(kind, 'c')]
def cosmosarr(f, kind='b', z=1., dx=0., dy=0., r=0., dim=1.):
    a = cosmosimg(kind); h, w = a.shape[:2]; s = max(PW/w, PH/h)*1.22*z; M = np.float32([[s*cos(r), -s*sin(r), PW/2-s*(cos(r)*w/2-sin(r)*h/2)+dx*SC], [s*sin(r), s*cos(r), PH/2-s*(sin(r)*w/2+cos(r)*h/2)+dy*SC]]); o = cv2.warpAffine(a, M, (PW, PH), flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return o if dim >= 1 else cv2.convertScaleAbs(o, alpha=dim)
def starfly(f, n=90, seed=0, x=W/2, y=H/2, c='#d8f0ff', v=.25, a=1.):      # near stars drifting past
    for i in range(n): u = (h1(i, seed)+f.t*v*hr(.5, 1.4, i, seed, 3)) % 1; an = hr(0, TAU, i, seed, 1); q = 1500*u**1.6+30; s = .8+3.6*u; px, py = x+cos(an)*q, y+sin(an)*q*.8; k = a*ss(u, 0, .2); f.em(circ(px, py, s), c, k); f.g.drawCircle(px, py, s*3, P(c, k*.5, mode=PLUS))
def cosmos(f, kind='b', z=1., dx=0., dy=0., r=0., dim=1., stars=70):
    o = cosmosarr(f, kind, z, dx, dy, r, dim); o[..., 3] = 255; f.c.save(); f.c.resetMatrix(); f.c.drawImage(img_from(o), 0, 0); f.c.restore()
    g = cv2.resize(o, (PW//4, PH//4), interpolation=cv2.INTER_AREA); g = np.clip((g[..., :3].astype(np.float32)-70)*.55, 0, 255).astype(np.uint8); f.g.save(); f.g.resetMatrix(); f.g.drawImage(img_from(np.dstack([g, np.full(g.shape[:2], 255, np.uint8)])), 0, 0, skia.SamplingOptions(), P(mode=PLUS)); f.g.restore(); starfly(f, stars, 4)
def tear(f, k, ang=-.45, kind='b', seed=0, z=1., cx=W/2, glit=150):
    """the world rips open along a line that sweeps the frame (k 0..1); behind it is another sky"""
    if k <= 0: return
    if k >= 1: cosmos(f, kind, z, dx=-20*f.t); return
    n = np.array([cos(ang), sin(ang)]); y, x = np.mgrid[0:270, 0:480].astype(np.float32)*4+2; N = tile(seed); s = (x-W/2)*n[0]+(y-H/2)*n[1]; tt = -(x-W/2)*n[1]+(y-H/2)*n[0]; q0 = lerp(-1250, 1250, k); e = (smp(N, tt/900, s*0+.2)-.5)*330+(smp(N, tt/260, s/900)-.5)*120+(smp(N, tt/75, s/300)-.5)*46; m = q0-s+e; al = cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC); al = clip01(al/3+.5); al = cv2.resize(al, (PW, PH), interpolation=cv2.INTER_LINEAR) if SC != 1 else al
    o = cosmosarr(f, kind, z, dx=-20*f.t); A = (al*255).astype(np.uint8); o = cv2.multiply(o, cv2.merge([A]*4), scale=1/255); o[..., 3] = A; f.c.save(); f.c.resetMatrix(); f.c.drawImage(img_from(o), 0, 0); f.c.restore(); r_ = skia.Rect.MakeWH(W, H)
    c = np.array(rgb('#7fd8ff' if kind == 'b' else '#ff5aa0'), np.float32); b = np.exp(-np.abs(m)/5)+.50*np.exp(-np.abs(m)/42)+.22*np.exp(-np.abs(m)/190); g = (np.clip(b[..., None]*c, 0, 1)*255).astype(np.uint8); im = img_from(np.dstack([g, g.max(2)])); f.g.drawImageRect(im, r_, LINEAR, P(a=.95, mode=PLUS)); f.c.drawImageRect(im, r_, LINEAR, P(a=.8, mode=PLUS)); cols = GLASS_B if kind == 'b' else GLASS_V
    for i in range(glit):
        t0 = hr(-1250, 1250, i, seed, 1); of = hr(-1, 1, i, seed, 2); of = of*abs(of)*230+30; j = smp(N, np.float32([[t0/900]]), np.float32([[.2]]))[0, 0]-.5; p = q0+j*330+of+16*sin(f.t*2+i); X, Y = W/2+n[0]*p-n[1]*t0, H/2+n[1]*p+n[0]*t0; s_ = hr(6, 40, i, seed, 3)*(1.7 if i % 11 == 0 else 1); f.c.save(); f.c.translate(X, Y); f.c.rotate(math.degrees(f.t*hr(-2, 2, i, 4)+i)); w = s_*(.35+.65*abs(cos(f.t*3+i))); f.c.drawImageRect(shardimg(i % 14, 0 if s_ < 34 else 1, cols), skia.Rect.MakeLTRB(-w, -s_, w, s_), LINEAR, P()); f.c.restore()
        if i % 3 == 0: f.soft(X, Y, s_*1.6, '#e8f8ff', .8*abs(sin(f.t*5+i*2)))
def vortex(f, x, y, r, sq=.30, cols=VIO, a=1., spin=1., rr=0.):
    """a hole in the sky with light falling into it"""
    if a <= 0: return
    t = f.t; w, h = 640, 640; v, u = np.mgrid[-1:1:h*1j, -1:1:w*1j].astype(np.float32); d = np.hypot(u, v)+1e-4; th = np.arctan2(v, u)/TAU; N, M = tile(2), tile(5); L = np.log(d); n = smp(N, th*2-L*.55+t*.10*spin, L*.30+t*.16); n2 = smp(M, th*5-L*1.3+t*.22*spin, L*.8+t*.30); X = (n*.95+n2*.55-.42)*clip01((1-d)*1.5)**1.2*clip01((d-.10)*7)+.8*np.exp(-np.abs(d-.17)/.022)+.35*np.exp(-np.abs(d-.17)/.10); im = img_from(cel(X, (.02, .25, .55, .85, 1.2), cols)); f.push(x, y, 1, rr, 1, sq); rc = skia.Rect.MakeLTRB(-r, -r, r, r); f.c.drawCircle(0, 0, r*.17, P('#04010c', a)); f.c.drawImageRect(im, rc, CUBIC, P(a=a)); f.g.drawImageRect(im, rc, LINEAR, P(a=.26*a, mode=PLUS)); f.pop(); f.soft(x, y, r*1.4, cols[2][0], .22*a, r*1.4*max(sq, .35))
_ik = {}
def inkmask(seed, q):
    k = (seed, q)
    if k not in _ik:
        if len(_ik) > 6: _ik.clear()
        w, h = 1920, 1080; y, x = np.mgrid[0:h, 0:w].astype(np.float32); x -= w/2; y -= h/2; N, M = tile(seed), tile(seed+1); d = np.hypot(x, y)+1; th = np.arctan2(y, x)/TAU; g = q/10
        body = (26+.105*np.abs(x)**1.02)*g*(.55+.9*smp(N, x/1500+.3, y*0+.1))+(smp(M, x/420, y/800)-.5)*90*g; spk = clip01((smp(N, th*9, np.log(d)*.10)-.55)*3.2)*560*g*clip01(np.abs(x)/500+.35); f1 = body+spk*(.35+smp(M, th*31, np.log(d)*.5))-np.abs(y); ld = np.log(d); dr = smp(M, th*24+.02*x/300, ld*.62+smp(N, x/900, y/900)*.5)+.35*smp(N, th*47, ld*1.7+smp(M, x/700, y/700)*.8)-.6*np.exp(-d/90); drp = (dr-1.02+.10*g-np.abs(y)/2600)*260-clip01((np.abs(y)-430*g)/200)*200
        _ik[k] = clip01(np.maximum(f1, drp)/2.2+.5)
    return _ik[k]
def ink(f, p, seed=0, bg='#f6f7fb', fg='#050409', rr=0., inv=False, spread=1.):
    """black ink thrown across white"""
    q = max(1, min(10, int(round(eo(p, 0, .5, 3)*10*spread)))); a = (inkmask(seed, q)*255).astype(np.uint8); f.solid(fg if inv else bg); o = np.zeros((*a.shape, 4), np.uint8); c = rgb(bg if inv else fg); al = a.astype(np.float32)/255
    for i in range(3): o[..., i] = c[i]*al*255
    o[..., 3] = a; z = 1.25+.10*p; f.c.save(); f.c.translate(W/2, H/2); f.c.rotate(math.degrees(rr)); f.c.drawImageRect(img_from(o), skia.Rect.MakeLTRB(-W/2*z, -H/2*z, W/2*z, H/2*z), CUBIC, P()); f.c.restore()
