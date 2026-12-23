"""BELLCUTTER animation engine: vector cel drawing (Skia), cloth sim, painted FX, film post."""
import os, math, random
import numpy as np, cv2, skia
cv2.setNumThreads(1)
W, H, FPS, BAR = 1920, 1080, 24, 40          # design units; 144 BPM => 40 frames per bar
HERE = os.path.dirname(os.path.abspath(__file__))
SC = float(os.environ.get('SC', '2'))        # 2 => 3840x2160
PW, PH = int(W*SC), int(H*SC)
TAU = math.tau
sin, cos, pi = math.sin, math.cos, math.pi

# ---------- maths ----------
def clamp(x, a=0., b=1.): return a if x < a else b if x > b else x
def lerp(a, b, t): return a+(b-a)*t
def seg(t, a, b): return clamp((t-a)/(b-a)) if b != a else float(t >= a)
def ss(t, a=0., b=1.): x = seg(t, a, b); return x*x*(3-2*x)
def eo(t, a=0., b=1., p=3): return 1-(1-seg(t, a, b))**p
def ei(t, a=0., b=1., p=3): return seg(t, a, b)**p
def eio(t, a=0., b=1., p=3):
    x = seg(t, a, b); return .5*(2*x)**p if x < .5 else 1-.5*(2-2*x)**p
def back(t, a=0., b=1., s=1.7): x = seg(t, a, b)-1; return 1+x*x*((s+1)*x+s)
def h1(*k):
    n = 2166136261
    for v in k: n = ((n ^ (int(v*1000) & 0xffffffff))*16777619) & 0xffffffff
    n ^= n >> 13; n = (n*0x5bd1e995) & 0xffffffff; n ^= n >> 15
    return n/4294967296
def hr(a, b, *k): return a+(b-a)*h1(*k)
def wob(t, s=0.): return sin(t*1.7+s*5.1)*.5+sin(t*2.9+s*3.3)*.3+sin(t*5.3+s*1.7)*.2
def rot(x, y, a): c, s = cos(a), sin(a); return x*c-y*s, x*s+y*c
def add(a, b): return (a[0]+b[0], a[1]+b[1])
def mix(a, b, t): return tuple(lerp(x, y, t) for x, y in zip(a, b))

# ---------- colour ----------
def rgb(c):
    if isinstance(c, str):
        c = c.lstrip('#'); c = ''.join(x*2 for x in c) if len(c) == 3 else c; return tuple(int(c[i:i+2], 16)/255 for i in (0, 2, 4))
    return c
def C(c, a=1.): r = rgb(c); return skia.Color4f(r[0], r[1], r[2], clamp(a))
def cm(a, b, t): return mix(rgb(a), rgb(b), clamp(t))
def P(c='#fff', a=1., w=None, blur=0, mode=None, cap=True, shader=None):
    p = skia.Paint(AntiAlias=True, Color4f=C(c, a)) if shader is None else skia.Paint(AntiAlias=True, Color4f=C(c, a), Shader=shader)      # setShader() re-encodes the whole texture: 100 ms
    if w is not None:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if mode: p.setBlendMode(mode)
    return p
PLUS, MUL, SCR, OVER = skia.BlendMode.kPlus, skia.BlendMode.kMultiply, skia.BlendMode.kScreen, skia.BlendMode.kOverlay
def lin(p0, p1, cols, pos=None):
    cs = [skia.Color4f(*rgb(c[0]), c[1]).toColor() if isinstance(c, tuple) and len(c) == 2 else C(c).toColor() for c in cols]
    return skia.GradientShader.MakeLinear([skia.Point(*p0), skia.Point(*p1)], cs, pos)
def rad(c, r, cols, pos=None):
    cs = [skia.Color4f(*rgb(x[0]), x[1]).toColor() if isinstance(x, tuple) and len(x) == 2 else C(x).toColor() for x in cols]
    return skia.GradientShader.MakeRadial(skia.Point(*c), r, cs, pos)

# ---------- paths ----------
def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p
def smooth(pts, close=True, k=1/6):
    """Catmull-Rom through points. A point given as (x,y,0) is a sharp corner."""
    n = len(pts); p = skia.Path(); p.moveTo(pts[0][0], pts[0][1])
    for i in range(n if close else n-1):
        a, b = pts[i], pts[(i+1) % n]
        z = pts[i-1] if (close or i > 0) else a
        d = pts[(i+2) % n] if (close or i < n-2) else b
        c1 = (a[0], a[1]) if len(a) > 2 else (a[0]+(b[0]-z[0])*k, a[1]+(b[1]-z[1])*k)
        c2 = (b[0], b[1]) if len(b) > 2 else (b[0]-(d[0]-a[0])*k, b[1]-(d[1]-a[1])*k)
        p.cubicTo(*c1, *c2, b[0], b[1])
    if close: p.close()
    return p
def normals(pts):
    a = np.asarray(pts, float); d = np.gradient(a, axis=0)
    l = np.hypot(d[:, 0], d[:, 1])+1e-6
    return a, np.stack([-d[:, 1]/l, d[:, 0]/l], 1)
def taper(pts, ws, tip=False):
    """Closed tapered shape along a spine."""
    a, n = normals(pts); ws = np.asarray(ws)[:, None]
    L, R = a+n*ws, (a-n*ws)[::-1]
    out = [tuple(x) for x in L]+[tuple(x) for x in (R[1:] if tip else R)]
    if tip: i = len(a)-1; out[i] = (a[-1][0], a[-1][1], 0)
    return smooth(out)
def union(*ps):
    r = ps[0]
    for q in ps[1:]:
        o = skia.Op(r, q, skia.PathOp.kUnion_PathOp); r = o if o is not None else r
    return r
def circ(x, y, r): p = skia.Path(); p.addCircle(x, y, r); return p
def oval(x, y, rx, ry): p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(x-rx, y-ry, x+rx, y+ry)); return p
def moved(p, dx, dy): q = skia.Path(p); q.offset(dx, dy); return q
def ik(a, b, l1, l2, bend=1):
    dx, dy = b[0]-a[0], b[1]-a[1]; d = clamp(math.hypot(dx, dy), 1, l1+l2-.5)
    base = math.atan2(dy, dx); k = clamp((l1*l1+d*d-l2*l2)/(2*l1*d), -1, 1)
    an = base+bend*math.acos(k); m = (a[0]+l1*cos(an), a[1]+l1*sin(an))
    e = (a[0]+d*cos(base), a[1]+d*sin(base)); return m, e

# ---------- noise / textures ----------
def vnoise(w, h, fx, fy, seed):
    r = np.random.RandomState(seed).rand(max(2, fy)+3, max(2, fx)+3).astype(np.float32)
    big = cv2.resize(r, (int(w*(fx+3)/fx)+1, int(h*(fy+3)/fy)+1), interpolation=cv2.INTER_CUBIC)
    oy, ox = int(h/fy), int(w/fx); return big[oy:oy+h, ox:ox+w]
def fbm(w, h, fx, fy, oct=5, seed=0, gain=.5):
    o = np.zeros((h, w), np.float32); a, s = 1., 0.
    for i in range(oct):
        o += a*vnoise(w, h, min(fx*2**i, w//2), min(fy*2**i, h//2), seed+i*17); s += a; a *= gain
    o /= s; return clip01((o-o.min())/(o.max()-o.min()+1e-6))
def clip01(a): return np.clip(a, 0, 1)
def sstep(x, a, b): x = clip01((x-a)/(b-a)); return x*x*(3-2*x)
_tex = {}
def img_from(arr):
    return skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType, copy=True)
def white_a(alpha):  # premultiplied white w/ alpha
    a = (clip01(alpha)*255).astype(np.uint8); return img_from(np.dstack([a]*4))
CACHE = os.environ.get('BC_CACHE', '/tmp/bc_cache'); os.makedirs(CACHE, exist_ok=True)
def tex(name):
    if name in _tex: return _tex[name]
    fp = f'{CACHE}/{name}.npy'
    if os.path.exists(fp): _tex[name] = img_from(np.load(fp)); return _tex[name]
    if name.startswith('brush'):       # dry-brush stroke, eroded in 12 steps: brush0..brush11
        k = int(name[5:]); w, h = 1024, 256
        st = .55*fbm(w, h, 3, 40, 3, 5)+.45*fbm(w, h, 9, 90, 2, 9)
        u = np.linspace(0, 1, w)[None, :]; v = np.linspace(-1, 1, h)[:, None]
        edge = 1-np.abs(v)**3.2
        head = sstep(u, 0., .05+.0*v)*(1-sstep(u+.16*(fbm(w, h, 2, 26, 3, 3)-.5), .72, 1.))
        val = st*.75+.55*edge*head-.30-(1-head)*.55
        th = k/11*.62
        a = sstep(val, th, th+.10)*sstep(edge, 0.02, .25)
        t = white_a(a)
    elif name == 'soft':
        y, x = np.mgrid[-1:1:256j, -1:1:256j]; t = white_a(clip01(1-np.hypot(x, y))**2.2)
    elif name == 'mist':
        w, h = 1024, 512; n = fbm(w, h, 4, 4, 6, 21)
        y = np.linspace(-1, 1, h)[:, None]; x = np.linspace(-1, 1, w)[None, :]
        t = white_a(sstep(n, .35, .9)*(1-y**2)**1.5*(1-x**4))
    elif name == 'ink':
        w = h = 1024; n = fbm(w, h, 5, 5, 6, 77, .62); y, x = np.mgrid[-1:1:1024j, -1:1:1024j]
        t = white_a(sstep(1.05-np.hypot(x, y)*1.15+(n-.5)*1.1, .42, .52))
    elif name == 'paper':
        n = fbm(1024, 1024, 180, 180, 3, 4)*.5+fbm(1024, 1024, 5, 5, 5, 8)*.5
        g = (150+n*105).clip(0, 255).astype(np.uint8); t = img_from(np.dstack([g, g, g, np.full_like(g, 255)]))
    elif name == 'wash':
        n = fbm(1024, 1024, 4, 6, 7, 31, .6); g = (90+n*165).clip(0, 255).astype(np.uint8)
        t = img_from(np.dstack([g, g, g, np.full_like(g, 255)]))
    np.save(f'{fp}.{os.getpid()}.npy', t.toarray(colorType=skia.kRGBA_8888_ColorType)); os.replace(f'{fp}.{os.getpid()}.npy', fp); _tex[name] = t; return t
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)
_tint = {}
def tinted(name, c):
    k = (name, tuple(round(v, 2) for v in rgb(c)))
    if k not in _tint:
        t = tex(name).toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, 3].astype(np.float32)
        s_ = skia.Surface(t.shape[1], t.shape[0]); s_.getCanvas().drawImage(tex(name), 0, 0, LINEAR, P()); s_.getCanvas().drawPaint(P(c, mode=skia.BlendMode.kSrcIn)); _tint[k] = s_.makeImageSnapshot()
    return _tint[k]
def texshader(name, sx=1., sy=1., ox=0., oy=0., mirror=True):
    m = skia.Matrix(); m.setScaleTranslate(sx, sy, ox, oy)
    tm = skia.TileMode.kMirror if mirror else skia.TileMode.kDecal
    return tex(name).makeShader(tm, tm, LINEAR, m)

# ---------- frame ----------
class Em:
    pass
class Frame:
    def __init__(s, draw=True):
        s.draw = draw; s.occ = 0.; s.post = {}; s.S = Em()
        if draw:
            s.surf = skia.Surface(PW, PH); s.c = s.surf.getCanvas(); s.c.scale(SC, SC)
            s.gsurf = skia.Surface(PW//4, PH//4); s.g = s.gsurf.getCanvas(); s.g.scale(SC/4, SC/4)
        else:
            s.surf = skia.Surface(1, 1); s.gsurf = skia.Surface(1, 1); s.c = s.surf.getCanvas(); s.g = s.gsurf.getCanvas(); s.c.clipRect(skia.Rect.MakeEmpty()); s.g.clipRect(skia.Rect.MakeEmpty())
    def begin(s, n, N, mute=False):
        s.n, s.N, s.t, s.p = n, N, n/FPS, n/max(1, N-1)
        s.t2 = n/FPS                            # full-rate character motion
        s.new = n == 0; s.caps = []; s.barh = 0; s.occ = 0.; s.post = dict(glow=1., grain=1., vig=.35)
        for c in (s.c, s.g): c.restoreToCount(1); c.save()
        s.c.clear(skia.ColorBLACK); s.g.clear(skia.ColorBLACK)
        if s.new: s.S = Em()
        if mute: s.c.clipRect(skia.Rect.MakeEmpty()); s.g.clipRect(skia.Rect.MakeEmpty())
    # -- camera / transforms on both canvases
    def push(s, x=0, y=0, z=1., r=0., sx=None, sy=None):
        for c in (s.c, s.g):
            c.save(); c.translate(x, y); c.rotate(math.degrees(r)); c.scale(z if sx is None else sx, z if sy is None else sy)
    def cam(s, cx=W/2, cy=H/2, z=1., r=0., shake=0.):
        dx = shake*(h1(s.n, 1)-.5)*2; dy = shake*(h1(s.n, 2)-.5)*2; r += shake*.00025*(h1(s.n, 3)-.5)
        for c in (s.c, s.g):
            c.save(); c.translate(W/2+dx, H/2+dy); c.rotate(math.degrees(r)); c.scale(z, z); c.translate(-cx, -cy)
    def pop(s, k=1):
        for _ in range(k): s.c.restore(); s.g.restore()
    # -- basics
    def fill(s, path, c, a=1., **k): s.c.drawPath(path, P(c, a, **k))
    def line(s, path, c='#0c0b1a', w=4, a=1., **k): s.c.drawPath(path, P(c, a, w, **k))
    def bg(s, *cols, pos=None):
        s.c.drawRect(skia.Rect.MakeLTRB(-W, -H*.0, 2*W, H), P(shader=lin((0, 0), (0, H), cols, pos)))
    def solid(s, c, a=1., mode=None): s.c.save(); s.c.resetMatrix(); s.c.drawPaint(P(c, a, mode=mode)); s.c.restore()
    def glowsolid(s, c, a): s.g.save(); s.g.resetMatrix(); s.g.drawPaint(P(c, a, mode=PLUS)); s.g.restore()
    def em(s, path, c, a=1., w=None, core=True, gw=0, gk=1.):
        """emissive shape: crisp on main, blurred by the glow pass."""
        if core: s.c.drawPath(path, P(c, a, w))
        s.g.drawPath(path, P(c, a*gk, (w+gw) if w else None, mode=PLUS))
    def soft(s, x, y, r, c, a=1., ry=None, mode=PLUS):
        """soft light blob"""
        ry = ry or r; s.g.drawImageRect(tinted('soft', c), skia.Rect.MakeLTRB(x-r, y-ry, x+r, y+ry), LINEAR, P(a=clamp(a*.62), mode=PLUS))
    def timg(s, name, x0, y0, x1, y1, c='#fff', a=1., mode=None):
        s.c.drawImageRect(tinted(name, c), skia.Rect.MakeLTRB(x0, y0, x1, y1), LINEAR, P(a=a, mode=mode))
    def multiply_tex(s, name, a=.35, sc=1.9):
        s.c.save(); s.c.resetMatrix(); s.c.scale(SC, SC)
        s.c.drawRect(skia.Rect.MakeWH(W, H), P(a=a, mode=MUL, shader=texshader(name, sc, sc))); s.c.restore()
    # -- cel shading
    def cel(s, path, base, shade=None, rim=None, L=(-14, -12), R=None, ol='#0c0b1a', w=4., rima=1.):
        c = s.c
        if s.occ: s.g.drawPath(path, P('#000000', s.occ))
        c.drawPath(path, P(shade or base))
        if shade:
            c.save(); c.clipPath(path, True); c.drawPath(moved(path, *L), P(base)); c.restore()
        if rim:
            R = R or (-L[0]*.45, -L[1]*.3)
            c.save(); c.clipPath(path, True); c.clipPath(moved(path, -R[0], -R[1]), skia.ClipOp.kDifference, True); c.drawPaint(P(rim, rima)); c.restore()
        if w: c.drawPath(path, P(ol, 1, w))
    # -- textured ribbon: painterly strokes along a curve
    def ribbon(s, pts, ws, c, a=1., tx='brush0', u0=0., u1=1., mode=None, glow=0., c2=None):
        if len(pts) < 2 or a <= 0: return
        pa, n = normals(pts); ws = np.asarray(ws, float)[:, None]
        L, Rr = pa+n*ws, pa-n*ws; m = len(pa); u = np.linspace(u0, u1, m)*1023
        pos, tc, cols = [], [], []
        k0, k1 = rgb(c), rgb(c2 or c)
        for i in range(m):
            pos += [skia.Point(*L[i]), skia.Point(*Rr[i])]; tc += [skia.Point(u[i], 1), skia.Point(u[i], 255)]
            q = skia.Color4f(*mix(k0, k1, i/(m-1)), clamp(a)).toColor(); cols += [q, q]
        v = skia.Vertices(skia.Vertices.kTriangleStrip_VertexMode, pos, tc, cols)
        sh = tex(tx).makeShader(skia.TileMode.kClamp, skia.TileMode.kClamp, LINEAR)
        s.c.drawVertices(v, P(mode=mode, shader=sh), skia.BlendMode.kModulate)
        if glow: s.g.drawVertices(v, P(a=glow, mode=PLUS, shader=sh), skia.BlendMode.kModulate)
    # -- text
    def text(s, t, x, y, size, c='#fff', a=1., font='ShipporiMincho-Regular', align=0, track=0., glow=0., blur=0):
        f = skia.Font(typeface(font), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias)
        wd = [f.measureText(ch)+track for ch in t]; tot = sum(wd)-track
        x -= tot*align
        for ch, w in zip(t, wd):
            s.c.drawString(ch, x, y, f, P(c, a, blur=blur))
            if glow: s.g.drawString(ch, x, y, f, P(c, a*glow, mode=PLUS))
            x += w
        return tot
    # -- finish: post chain -> BGR uint8
    def finish(s):
        o = s.post
        s.c.restoreToCount(1); s.c.save()
        for (t_, y_, sz_, a_) in s.caps: s.text(t_, W/2, y_, sz_, '#f4efe4', a_, 'ShipporiMincho-Regular', .5, 1.5)
        a = s.surf.toarray(colorType=skia.kBGRA_8888_ColorType)[:, :, :3].copy()
        if o.get('glow', 0) > 0:
            g = s.gsurf.toarray(colorType=skia.kBGRA_8888_ColorType)[:, :, :3]
            if g.any():
                k = SC/2; small = cv2.resize(g, (PW//8, PH//8), interpolation=cv2.INTER_AREA).astype(np.float32)
                g1 = cv2.GaussianBlur(g, (0, 0), 3.2*k+.01).astype(np.float32)
                b = cv2.GaussianBlur(small, (0, 0), 7*k)*.80+cv2.GaussianBlur(small, (0, 0), 26*k)*.95+cv2.resize(cv2.GaussianBlur(cv2.resize(small, (PW//32, PH//32), interpolation=cv2.INTER_AREA), (0, 0), 20*k), (PW//8, PH//8))*.55
                b = cv2.resize(b, (PW//4, PH//4), interpolation=cv2.INTER_LINEAR)+g1*.55
                b = cv2.resize(np.clip(b*o['glow'], 0, 255).astype(np.uint8), (PW, PH), interpolation=cv2.INTER_LINEAR)
                if s.barh: q = int(s.barh*SC); b[:q] = 0; b[-q:] = 0
                a = 255-cv2.multiply(255-a, 255-b, scale=1/255)
        if o.get('sat') is not None:
            g = cv2.cvtColor(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); a = cv2.addWeighted(a, o['sat'], g, 1-o['sat'], 0)
        q = int(s.barh*SC); keep = (a[:q].copy(), a[-q:].copy()) if q else None      # captions stay clean
        if o.get('shock'): a = shock(a, o['shock'], q)
        if o.get('grade', 1): a = cv2.LUT(a, GRADE)
        if o.get('impact'):                      # two-tone impact frame
            m = o['impact']; g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); th = o.get('ith') or min(190, max(34, float(np.median(g[::8, ::8]))*1.22+15))
            g = np.clip((g.astype(np.int16)-th)*9+128, 0, 255).astype(np.uint8)
            if m == 2: g = 255-g
            lo, hi = [np.array(rgb(x)[::-1])*255 for x in o.get('icol', ('#07060f', '#fffaf0'))]
            lut = np.stack([np.linspace(lo[i], hi[i], 256) for i in range(3)], 1).astype(np.uint8); a = lut[g]
        if o.get('ca'):                          # chromatic split
            d = int(o['ca']*SC); b = a.copy()
            if d: b[:, d:, 2] = a[:, :-d, 2]; b[:, :-d, 0] = a[:, d:, 0]; a = b
        if o.get('zoomblur'):
            z = o['zoomblur']; acc = a.astype(np.float32); sm = cv2.resize(a, (PW//2, PH//2))
            cx, cy = o.get('zc', (.5, .5)); q = sm.astype(np.float32)
            for i in range(1, 6):
                k = 1+z*i/5; M = np.float32([[k, 0, cx*PW/2*(1-k)], [0, k, cy*PH/2*(1-k)]]); q += cv2.warpAffine(sm, M, (PW//2, PH//2), borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            a = cv2.addWeighted(a, .4, cv2.resize((q/6).astype(np.uint8), (PW, PH)), .6, 0)
        if o.get('vig'): a = cv2.multiply(a, vignette(round(o['vig'], 2)), scale=1/255)
        if o.get('flash') and not o.get('impact'):
            fc = np.array(rgb(o.get('fcol', '#fff'))[::-1])*255; k = clamp(o['flash']); a = cv2.addWeighted(a, (1+1.8*k) if k < .97 else 0, np.full_like(a, fc.astype(np.uint8)), k**1.6 if k < .97 else 1, 0)      # over-exposure, not a grey veil
        if keep: q = int(s.barh*SC); a[:q], a[-q:] = keep
        if o.get('fade'): a = cv2.convertScaleAbs(a, alpha=1-clamp(o['fade']))
        if o.get('grain'): a = cv2.subtract(cv2.add(a, grain(s.n, 0)), grain(s.n, 1))
        return a
def _grade():      # filmic contrast, indigo blacks, clean neon highlights. BGR
    x = np.linspace(0, 1, 256); s = x*x*(3-2*x); L = np.zeros((256, 1, 3), np.uint8)
    for i, (lift, g, k) in enumerate(((.040, .90, .30), (.004, 1.06, .42), (.016, .98, .38))): v = x**g; L[:, 0, i] = np.clip((lift*(1-x)**3+(1-k)*v+k*s)*255+.5, 0, 255)
    return L
GRADE = _grade()
def shock(a, ws, bar=0):
    """refracting shockwaves: (x, y, radius, width, strength) in design units"""
    w, h = W//8, H//8; y, x = np.mgrid[0:h, 0:w].astype(np.float32)*8+4; dx = np.zeros((h, w), np.float32); dy = dx.copy()
    for cx, cy, r, wd, k in ws: u, v = x-cx, y-cy; d = np.hypot(u, v)+1e-3; q = (d-r)/wd; b = -k*q*np.exp(-q*q)*2.3; dx += u/d*b; dy += v/d*b
    mx = cv2.resize((x+dx)*SC-.5, (PW, PH), interpolation=cv2.INTER_LINEAR); my = cv2.resize((y+dy)*SC-.5, (PW, PH), interpolation=cv2.INTER_LINEAR); my = np.clip(my, bar, PH-1-bar) if bar else my; return cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
_vig = {}
def vignette(k):
    if k not in _vig:
        y, x = np.mgrid[-1:1:270j, -1:1:480j]; r = clip01(1-k*np.clip(np.hypot(x*.92, y*.8)-.35, 0, 9)**1.6*1.5)
        _vig[k] = cv2.cvtColor((cv2.resize(r.astype(np.float32), (PW, PH))*255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
    return _vig[k]
_gr = {}
def grain(n, sgn):
    k = (n//2) % 4
    if k not in _gr:
        q = np.random.RandomState(k).randn(PH//2, PW//2).astype(np.float32)*1.7; q = cv2.resize(q, (PW, PH))
        _gr[k] = [cv2.cvtColor(np.clip(z, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR) for z in (q, -q)]
    return _gr[k][sgn]
_tf = {}
def typeface(n):
    if n not in _tf: _tf[n] = skia.Typeface.MakeFromFile(os.path.join(HERE, 'fonts', n+'.ttf'))
    return _tf[n]

# ---------- cloth / hair chains ----------
class Chain:
    def __init__(s, n, l, p=(0, 0), d=(0, 1), grav=900, drag=.90, stiff=0.):
        s.n, s.l, s.grav, s.drag, s.stiff = n, l, grav, drag, stiff
        s.p = np.array([[p[0]+d[0]*l*i, p[1]+d[1]*l*i] for i in range(n)], float); s.o = s.p.copy()
    def step(s, a, wind=(0, 0), dirv=None, ph=0., t=0., dt=1/24, flap=1.):
        sub = 3; h = dt/sub
        for _ in range(sub):
            v = (s.p-s.o)*s.drag**(1/1.2); s.o = s.p.copy()
            i = np.arange(s.n); w = np.array(wind, float); m = np.hypot(*w)
            wob_ = np.sin(t*9-i*.75+ph)*.55+np.sin(t*5.3-i*.4+ph*2)*.45
            nrm = np.array([-w[1], w[0]])/(m+1e-6)
            f = w[None, :]*(1+.25*np.sin(t*3+ph))+nrm[None, :]*(wob_*m*.55*flap)[:, None]; f[:, 1] += s.grav
            s.p = s.p+v+f*h*h
            if dirv is not None and s.stiff:
                tgt = np.array(a)+np.array(dirv)*s.l*i[:, None]; s.p += (tgt-s.p)*(s.stiff*(1-i/s.n))[:, None]
            s.p[0] = a
            for _ in range(5):
                for j in range(s.n-1):
                    d = s.p[j+1]-s.p[j]; q = math.hypot(d[0], d[1])+1e-6; e = d*(1-s.l/q)
                    if j == 0: s.p[1] -= e
                    else: s.p[j] += e*.5; s.p[j+1] -= e*.5
        return [tuple(x) for x in s.p]
    def shift(s, dx, dy): s.p += (dx, dy); s.o += (dx, dy)
