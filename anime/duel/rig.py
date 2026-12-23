"""Puppet rig: the reference painting, cut into layers, drawn as deforming meshes. World units = reference pixels (1672x941)."""
from engine import *
ART = os.environ.get('ART', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art')); K = W/1672
_im = {}
def art(n):
    if n not in _im:
        a = np.load(f'{ART}/{n}.npy', mmap_mode='r'); im = skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType, copy=True)
        _im[n] = im.withDefaultMipmaps() if hasattr(im, 'withDefaultMipmaps') and n[0] == 'T' else im
    return _im[n]
MIP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def tintf(mul=None, add=None, sat=None):
    """colour grade as a skia colour filter. mul/add = hex or rgb"""
    m = rgb(mul) if mul is not None else (1, 1, 1); q = rgb(add) if add is not None else (0, 0, 0); s = 1. if sat is None else sat; L = (.30, .59, .11); M = []
    for i in range(3): M += [m[i]*(L[j]*(1-s)+(s if i == j else 0)) for j in range(3)]+[0, q[i]]
    return skia.ColorFilters.Matrix(M+[0, 0, 0, 1, 0])
# ------------------------------------------------------------- camera
class Cam:
    def __init__(s, x=836, y=470.5, z=1., r=0., sx=0., sy=0., px=0., py=0.): s.x, s.y, s.z, s.r, s.sx, s.sy, s.px, s.py = x, y, z, r, sx, sy, px, py
def shake(f, amp, k=0): return amp*(h1(f.n, 1, k)-.5)*2, amp*(h1(f.n, 2, k)-.5)*2
def enter(f, cam, d=1.):
    """push the transform for a layer at depth d (0 = infinitely far, 1 = the characters' plane)."""
    z = K*max(.05, 1+(cam.z-1)*(.25+.75*d))
    for c in (f.c, f.g):
        c.save(); c.translate(W/2+cam.px+cam.sx*(.3+.7*d), H/2+cam.py+cam.sy*(.3+.7*d)); c.rotate(math.degrees(cam.r)); c.scale(z, z); c.translate(-(836+(cam.x-836)*d), -(470.5+(cam.y-470.5)*d))
def leave(f): f.c.restore(); f.g.restore()
# ------------------------------------------------------------- the set
BX0, BY0, BP = -520, -160, 2.0
DEP = dict(sky=.05, moon=.08, cloud=.14, far=.30, mid=.52, near=.74)
_tl = {}; _np = {}
def raw(n, im):
    if id(im) not in _np: _np[id(im)] = np.ascontiguousarray(np.load(f'{ART}/L_{n}.npy'))
    return _np[id(im)]
def graded(n, q, sat):
    k = (n, tuple(round(v, 2) for v in q), sat)
    if k not in _tl:
        if len(_tl) > 6: _np.pop(id(_tl.pop(next(iter(_tl)))), None)
        im = art('L_'+n); s_ = skia.Surface(im.width(), im.height()); p = P(); p.setColorFilter(tintf(q, sat=sat)); s_.getCanvas().drawImage(im, 0, 0, LINEAR, p); _tl[k] = s_.makeImageSnapshot(); _np[id(_tl[k])] = s_.toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType)
    return _tl[k]
def layer(f, cam, n, cf=None, a=1., dx=0., dy=0., d=None):
    im = art('L_'+n) if not isinstance(cf, tuple) else graded(n, *cf); enter(f, cam, DEP[n] if d is None else d); p = P(a=a)
    if cf is not None and not isinstance(cf, tuple): p.setColorFilter(cf)
    x, y, w, h = (830, 0, 220, 216) if n == 'moon' else (BX0, BY0, im.width()/BP, im.height()/BP)
    if n == 'sky': f.c.drawImageRect(im, skia.Rect.MakeWH(im.width(), 3), skia.Rect.MakeXYWH(x, y-1500, w, 1501), LINEAR, p, skia.Canvas.kFast_SrcRectConstraint)
    if n == 'moon' or SC < 1 or not hasattr(f, 'post'): f.c.drawImageRect(im, skia.Rect.MakeXYWH(x+dx, y+dy, w, h), LINEAR, p); leave(f); return
    m = f.c.getTotalMatrix(); s = 1/BP; A = np.array([[m.getScaleX(), m.getSkewX(), m.getTranslateX()], [m.getSkewY(), m.getScaleY(), m.getTranslateY()]]); B = A[:, :2]*s; t_ = A[:, :2] @ np.array([x+dx, y+dy])+A[:, 2]+B @ np.array([.5, .5])-.5
    o = cv2.warpAffine(raw(n, im), np.column_stack([B, t_]), (PW, PH), flags=cv2.INTER_LINEAR); f.c.resetMatrix(); f.c.drawImage(skia.Image.fromarray(o, colorType=skia.kRGBA_8888_ColorType, copy=False), 0, 0, skia.SamplingOptions(), p); leave(f)
LAMPS = [(927, 797, 26, .52), (1034, 754, 20, .52), (736, 760, 20, .52), (508, 762, 34, .52), (1355, 772, 34, .52), (1625, 430, 40, .74), (1719, 430, 40, .74), (-43, 424, 48, .74), (71, 424, 48, .74)]
def moonpos(cam): d = DEP['moon']; z = K*(1+(cam.z-1)*(.25+.75*d)); x, y = rot((940.5-836-(cam.x-836)*d)*z, (107.5-470.5-(cam.y-470.5)*d)*z, cam.r); return W/2+cam.px+cam.sx*.36+x, H/2+cam.py+cam.sy*.36+y, 104*z
def mooncam(X=960, Y=540, z=3., r=0., sx=0., sy=0., x=836, y=470.5):      # tilt up until the moon sits at (X, Y)
    c = Cam(x, y, z, r); mx, my, _ = moonpos(c); return Cam(x, y, z, r, sx, sy, X-mx, Y-my)
def scene(f, cam, t=None, tint=None, dim=1., red=0., lamps=1., moonc=None, skip=(), drift=6., lampred=0.):
    """whole background with parallax. red: 0..1 blood-moon grade. lamps: float or list per lamp."""
    t = f.t if t is None else t; q = mix((.80, .84, 1.14), (.98, .36, .84), red); dk = 1.
    if dim < 1: dk = dim
    else: q = tuple(v*dim for v in q)
    if tint: q = tuple(a*b for a, b in zip(q, rgb(tint)))
    cf = (None if False else (q, 1-.25*red)) if red in (0, 1) else tintf(q, sat=1-.25*red)
    layer(f, cam, 'sky', cf); mq = cm(moonc or '#ffffff', '#ff2a30', red); x, y, r = moonpos(cam); lk = min(1, 150/r); f.soft(x, y, r*3.4, cm('#8fa6ff', '#ff1428', red), .55*dim*lk)
    layer(f, cam, 'moon', tintf(tuple(v*min(1, dim*1.25) for v in mq))); f.g.drawCircle(x, y, r, P(mq, .30*dim*lk**1.5, mode=PLUS))
    for n, sp in (('cloud', drift), ('far', 0), ('mid', 0), ('near', 0)):
        if n not in skip: layer(f, cam, n, cf, dx=sp*t % 900-200 if sp else 0)
        if n == 'near' and dk < 1: f.solid('#030108', 1-dk)
        if n in ('mid', 'near') and n not in skip and lamps != 0:
            enter(f, cam, DEP[n])
            for i, (lx, ly, lr, d) in enumerate(LAMPS):
                k = lamps[i] if isinstance(lamps, (list, tuple)) else lamps
                if d != DEP[n]: continue
                if k < .99: f.c.drawImageRect(tinted('soft', '#0a0512'), skia.Rect.MakeLTRB(lx-lr*2.0, ly-lr*1.9, lx+lr*2.0, ly+lr*1.9), LINEAR, P(a=.96*(1-k))); f.c.drawImageRect(tinted('soft', '#0a0512'), skia.Rect.MakeLTRB(lx-lr*2.0, ly-lr*1.9, lx+lr*2.0, ly+lr*1.9), LINEAR, P(a=.9*(1-k)))
                fl = k*(.85+.15*sin(t*7+i*3)*sin(t*3.1+i))
                if k > .02:
                    lc = cm('#ff9a3a', '#ff1226', lampred)
                    if lampred > .02: f.c.drawRect(skia.Rect.MakeLTRB(lx-lr*.75, ly-lr*.9, lx+lr*.75, ly+lr*.9), P('#ff1020', .75*lampred, blur=lr*.12, mode=PLUS))
                    f.soft(lx, ly, lr*3.6, lc, (.55 if n == 'mid' else .28)*fl); f.soft(lx, ly, lr*1.3, cm('#ffd890', '#ff5a50', lampred), .5*fl)
            leave(f)
_bl = {}
def blurset(red=0):
    """defocused set for close-ups"""
    if red not in _bl:
        s_ = skia.Surface(W//2, H//2); g = Frame.__new__(Frame); g.surf = s_; g.c = s_.getCanvas(); g.c.scale(.5, .5); g.gsurf = skia.Surface(8, 8); g.g = g.gsurf.getCanvas(); g.n = 0; g.t = 0
        cam = Cam(836, 470, .72)
        for n in ('sky', 'moon', 'cloud', 'far', 'mid', 'near'): layer(g, cam, n, tintf((.98, .36, .84) if red else (.80, .84, 1.14)))
        a = cv2.GaussianBlur(s_.toarray(colorType=skia.kRGBA_8888_ColorType), (0, 0), 9); a[..., 3] = 255; _bl[red] = img_from(a)
    return _bl[red]
def bokeh(f, dx=0., dy=0., z=1.25, tint=None, red=0, a=1.):
    p = P(a=a); p.setColorFilter(tintf(tint or '#ffffff')); w, h = W*z, H*z; f.c.drawImageRect(blurset(red), skia.Rect.MakeXYWH((W-w)/2+dx, (H-h)/2+dy, w, h), LINEAR, p)
# ------------------------------------------------------------- mesh parts
ORG = dict(dhead=(370, 0), dbody=(0, 0), dhand=(80, 370), rhead=(950, 150), rbody=(960, 300), rarm=(560, 640))
def rotp(p, c, a, sx=1., sy=1.): d = (p-c)*[sx, sy]; return np.stack([d[:, 0]*cos(a)-d[:, 1]*sin(a), d[:, 0]*sin(a)+d[:, 1]*cos(a)], 1)+c
def wt(x, a, b): return sstep(x, a, b)
_lv = {}
def level(n, k):      # texture pyramids: 4, 2, 1 px per unit
    if (n, k) not in _lv:
        a = np.load(f'{ART}/T_{n}.npy') if k == 4 else level(n, k*2); a = a if k == 4 else cv2.resize(a, (a.shape[1]//2, a.shape[0]//2), interpolation=cv2.INTER_AREA); _lv[(n, k)] = np.ascontiguousarray(a)
    return _lv[(n, k)]
_rm = {}; RIM = [1.]
def rimtex(n):
    if n not in _rm: _rm[n] = np.ascontiguousarray(np.load(f'{ART}/G_{n}.npy'))
    return _rm[n]
def aff(c=(0, 0), a=0., sx=1., d=(0, 0)):      # rotate+scale about c, then shift
    k, q = cos(a)*sx, sin(a)*sx; return np.array([[k, -q, c[0]-k*c[0]+q*c[1]+d[0]], [q, k, c[1]-q*c[0]-k*c[1]+d[1]], [0, 0, 1.]])
def mesh(f, n, soft, cf=None, a=1., A=None, sil=None, occ=1.):
    """draw a part through the inverse of (soft displacement, then affine A, then the canvas matrix)"""
    if getattr(f, 'muted', False): return
    m = f.c.getTotalMatrix(); M = np.array([[m.getScaleX(), m.getSkewX(), m.getTranslateX()], [m.getSkewY(), m.getScaleY(), m.getTranslateY()], [0, 0, 1.]]); M = M @ (A if A is not None else np.eye(3)); sc = math.sqrt(abs(M[0, 0]*M[1, 1]-M[0, 1]*M[1, 0]))
    k = 4 if sc > 2.05 else 2 if sc > 1.02 else 1; T = level(n, k); x0, y0 = ORG[n]; h, w = T.shape[0]/k, T.shape[1]/k; g = 50
    c = M @ np.array([[x0-g, x0+w+g, x0-g, x0+w+g], [y0-g, y0-g, y0+h+g, y0+h+g], [1, 1, 1, 1.]]); X0, X1 = int(max(0, c[0].min())), int(min(PW, c[0].max())); Y0, Y1 = int(max(0, c[1].min())), int(min(PH, c[1].max()))
    if X1-X0 < 4 or Y1-Y0 < 4: return
    st = max(6., 9*SC); nx, ny = int((X1-X0)/st)+2, int((Y1-Y0)/st)+2; gx, gy = np.meshgrid(np.linspace(X0, X1, nx), np.linspace(Y0, Y1, ny)); I = np.linalg.inv(M); y = np.stack([I[0, 0]*gx.ravel()+I[0, 1]*gy.ravel()+I[0, 2], I[1, 0]*gx.ravel()+I[1, 1]*gy.ravel()+I[1, 2]], 1); p = y.copy()
    if soft is not None:
        for _ in range(9): p = y-(soft(p)-p)
    p = ((p-[x0, y0])*k-.5).astype(np.float32).reshape(ny, nx, 2); w_, h_ = X1-X0, Y1-Y0; R = np.float32([[(nx-1)/w_, 0, 0], [0, (ny-1)/h_, 0]]); mp = cv2.warpAffine(p, R, (w_, h_), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    im = cv2.remap(T, mp, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); pt = P(a=a)
    if sil is not None: pt.setColorFilter(skia.ColorFilters.Blend(C(sil).toColor(), skia.BlendMode.kSrcIn))
    elif cf is not None: pt.setColorFilter(cf)
    f.c.save(); f.c.resetMatrix(); f.c.drawImage(skia.Image.fromarray(im, colorType=skia.kRGBA_8888_ColorType, copy=False), X0, Y0, skia.SamplingOptions(), pt); f.c.restore()
    if occ:
        sm = np.zeros((max(1, h_//4), max(1, w_//4), 4), np.uint8)
        if sil is None: gq = cv2.remap(rimtex(n), cv2.resize(mp, (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_NEAREST)/k, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); sm[..., :3] = gq*RIM[0]
        sm[..., 3] = cv2.resize(im[::2, ::2, 3], (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_AREA); sm[..., :3] = np.minimum(sm[..., :3], sm[..., 3:]); f.g.save(); f.g.resetMatrix(); f.g.drawImageRect(img_from(sm), skia.Rect.MakeXYWH(X0/4, Y0/4, w_/4, h_/4), LINEAR, P(a=occ*a)); f.g.restore()
def ap(A, p): p = np.asarray(p, float); return p @ A[:2, :2].T+A[:2, 2]
def flut(p, t, amp, k=.035, w=6., dx=1., dy=.35, ph=0.):      # travelling cloth wave
    s = np.sin(p[:, 0]*k*.7+p[:, 1]*k-t*w+ph)*.65+np.sin(p[:, 1]*k*1.9-p[:, 0]*k*.5-t*w*1.63+ph*2)*.35; return np.stack([s*amp*dx, s*amp*dy], 1)
class Pose:
    """root: dx,dy,z,r about (px,py). head,hand,arm rotations; wind 0..3; curl -1..1; breath"""
    def __init__(s, **k): s.dx = s.dy = 0.; s.z = 1.; s.r = 0.; s.head = 0.; s.hx = s.hy = 0.; s.hand = 0.; s.curl = 0.; s.gx = s.gy = 0.; s.gz = 1.; s.arm = 0.; s.ax = s.ay = 0.; s.wind = 1.; s.flip = False; s.lean = 0.; s.__dict__.update(k)
def _root(f, o, px, py):
    for c in (f.c, f.g): c.save(); c.translate(px+o.dx, py+o.dy); c.rotate(math.degrees(o.r)); c.scale(-o.z if o.flip else o.z, o.z); c.translate(-px, -py)
def gleam(f, x, y, l, r, w, c, a=1.):
    """eye light: a streak that pinches to nothing at both ends, white-hot in the middle"""
    def pth(k, ww, e):
        u = [i/16 for i in range(17)]; up = []; dn = []
        for (dx, dy), us in ((l, u[::-1]), (r, u[1:])):
            for v in us: h = ww*(1-v)**e*(.35+.65*math.exp(-(v*5)**2)); up.append((x+dx*k*v, y+dy*k*v-h)); dn.append((x+dx*k*v, y+dy*k*v+h))
        return poly(up+dn[::-1])
    f.em(pth(1., w*1.35, 1.6), c, .30*a); f.em(pth(.92, w*.85, 1.8), c, .75*a); f.em(pth(.6, w*.55, 1.8), '#ffffff', .95*a)
def demon(f, o=None, t=None, cf=None, a=1., sil=None, eyes=1., hand=True, occ=1.):
    o = o or Pose(); t = f.t2 if t is None else t; _root(f, o, 480, 700); w = o.wind; br = sin(t*2.1)
    lean = lambda p: np.stack([o.lean*(800-p[:, 1])*.5, 0*p[:, 1]], 1)
    def body(p):
        q = p.copy(); q[:, 1] -= 3.2*br*wt(-p[:, 1], -720, -250); e = np.maximum(wt(p[:, 0], 560, 780)*wt(p[:, 1], 330, 700), wt(-p[:, 0], -150, 0)*wt(p[:, 1], 180, 420)*.8); e = np.maximum(e, wt(p[:, 1], 640, 941)*.8)
        q += flut(p, t, 9*w)*e[:, None]; q[:, 0] += 10*(w-1)*e; return q+lean(p)
    lx = lambda y: o.lean*(800-y)*.5
    def hs(p):
        d = np.hypot(p[:, 0]-585, (p[:, 1]-135)*1.05); h = wt(d, 62, 165)*np.where((p[:, 0] < 530) & (p[:, 1] > 120) & (p[:, 0] > 440), .25, 1); q = p+flut(p, t, 7.5*w, .055, 7.5, .8, .7, 1.)*h[:, None]; q[:, 0] += 13*(w-1)*h; q[:, 1] -= 7*max(0, w-1)*h; return q
    HA = aff((505., 215.), o.head, 1., (o.hx+lx(215), o.hy-3.*br))
    def fs(p):
        fg = wt(p[:, 1], 545, 780); q = p.copy(); q[:, 0] = 225+(p[:, 0]-225)*(1-.42*o.curl*fg); q[:, 1] = p[:, 1]-(p[:, 1]-560)*.30*o.curl*fg; ph = p[:, 0]/48.
        q[:, 0] += 2.6*np.sin(t*3.1+ph*1.7)*fg; q[:, 1] += 3.4*np.sin(t*2.6+ph*2.3)*fg; return q
    if a >= 1: f.c.drawPath(smooth([(420, 118), (470, 96), (500, 150), (492, 214), (452, 204), (426, 184), (410, 160)]), P(sil or '#13060f'))      # hair shadow behind the neck
    mesh(f, 'dbody', body, cf, a, None, sil, occ); mesh(f, 'dhead', hs, cf, a, HA, sil, occ)
    if hand: mesh(f, 'dhand', fs, cf, a, aff((165., 440.), o.hand, o.gz, (o.gx+lx(440), o.gy-2*br)), sil, occ)
    if eyes > 0:
        e = ap(HA, [[575., 110.], [604., 151.]]); k = eyes*(.8+.2*sin(t*13))
        for (x, y), r in zip(e, (13, 9)): f.soft(x, y, r*5.2, '#ff1020', .8*k); f.soft(x, y, r*1.7, '#ff8a70', .75*k)
        if eyes > 1.2:
            for (x, y), r in zip(e, (1., .6)): q = (eyes-1.2)*r; gleam(f, x, y, (-235*q, 14*q), (265*q, -16*q), 7*q, '#ff4038', 1.)
    for c in (f.c, f.g): c.restore()
def ronin(f, o=None, t=None, cf=None, a=1., sil=None, arm=True, eye=0., hat=True, occ=1., eyec='#9fdcff', bladeglow=0., blade=1.):
    o = o or Pose(); t = f.t2 if t is None else t; _root(f, o, 1300, 760); w = o.wind; br = sin(t*1.9+1)
    lean = lambda p: np.stack([-o.lean*(860-p[:, 1])*.5, 0*p[:, 1]], 1)
    def body(p):
        q = p.copy(); q[:, 1] -= 2.6*br*wt(-p[:, 1], -760, -380); e = np.maximum(wt(p[:, 0], 1430, 1660)*wt(p[:, 1], 430, 620), wt(p[:, 1], 760, 941)*.6*wt(-p[:, 0], -1200, -1040)); e = np.maximum(e, .55*wt(-p[:, 0], -1115, -1040)*wt(p[:, 1], 730, 800)); q += flut(p, t, 8*w)*e[:, None]; q[:, 0] += 9*(w-1)*e; return q+lean(p)
    lx = lambda y: -o.lean*(860-y)*.5
    def hs(p):
        h = np.maximum(wt(p[:, 0], 1262, 1335)*wt(p[:, 1], 268, 330)*wt(-p[:, 0], -1352, -1330), .55*wt(-p[:, 0], -1135, -1090)*wt(p[:, 1], 330, 420)); q = p+flut(p, t, 6*w, .07, 8., .9, .5)*h[:, None]; q[:, 0] += 8*(w-1)*h; rim = wt(np.abs(p[:, 0]-1225), 120, 260); q[:, 1] += 2.2*np.sin(t*3+p[:, 0]*.012)*rim*w; return q
    HA = aff((1262., 425.), o.head, 1., (o.hx+lx(425), o.hy-2.4*br)); AA = aff((1442., 650.), o.arm, 1., (o.ax+lx(650), o.ay-1.6*br))
    mesh(f, 'rbody', body, cf, a, None, sil, occ)
    if arm:
        if blade < 1:      # broken or half-forged sword: jagged end at fraction `blade`
            g_, d_, n_ = np.array([1322., 854.]), np.array([-.9785, .2062]), np.array([.2062, .9785]); L = 672*blade; q = [g_-n_*900, g_-n_*60, g_-n_*60+d_*L, g_-n_*10+d_*(L+26), g_+n_*4+d_*(L-6), g_+n_*18+d_*(L+16), g_+n_*70+d_*(L-14), g_+n_*70, g_+n_*400, g_+n_*400-d_*900, g_-n_*900-d_*900]
            pth = poly([tuple(x) for x in ap(AA, np.array(q))]); [(c.save(), c.clipPath(pth, True)) for c in (f.c, f.g)]
        mesh(f, 'rarm', None, cf, a, AA, sil, occ)
        if blade < 1: [c.restore() for c in (f.c, f.g)]
        if bladeglow > 0:
            u = np.linspace(0, 1, 12)[:, None]; e = ap(AA, np.array([[1330., 852.]])*(1-u*blade)+np.array([[668., 988.]])*u*blade); f.g.drawPath(taper([tuple(x) for x in e], [15]*9+[13, 9, 2]), P(eyec, .8*bladeglow, mode=PLUS)); f.em(poly([tuple(x+[0, 9]) for x in e], False), '#f4fbff', bladeglow, 2.6, gw=6)
    if hat: mesh(f, 'rhead', hs, cf, a, HA, sil, occ)
    if eye > 0:
        (x, y), = ap(HA, [[1142., 297.]]); q = eye; f.soft(x, y, 46, eyec, .9*min(1, q)); gleam(f, x, y, (-125*q, 8*q), (75*q, -5*q), 4.2*q, eyec, min(1, q))
    for c in (f.c, f.g): c.restore()
def branches(f, t, side='r', a=1., cf=None, z=1., dx=0., dy=0.):
    """blossom boughs hanging into the top of frame (screen space)"""
    im = art('L_branch'); w, h = 522*K*z, 220*K*z
    for c in (f.c,):
        for s in side:
            c.save(); c.translate(W+dx if s == 'r' else -dx, dy-6); c.scale(1 if s == 'r' else -1, 1); c.rotate(1.1*sin(t*.9+(0 if s == 'r' else 2))); p = P(a=a)
            if cf is not None: p.setColorFilter(cf)
            c.drawImageRect(im, skia.Rect.MakeXYWH(-w, -4, w+14, h), LINEAR, p); c.restore()
