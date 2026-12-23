from fx import *
SHOTS, CUES = [], []
def shot(bar, bars, cues=()):
    def d(fn):
        SHOTS.append((fn.__name__, bar*BAR, bars*BAR, fn))
        for c in cues: CUES.append((bar*BAR+c[0], c[1], c[2] if len(c) > 2 else 1.))
        return fn
    return d
def panel(f, n, cam, a=1.):      # 16x art for extreme close-ups
    x0, y0 = dict(E_d=(470, 40), E_r=(1080, 235))[n]; enter(f, cam); r = skia.Rect.MakeXYWH(x0, y0, 250, 160); f.c.drawImageRect(art(n), r, LINEAR, P(a=a)); f.g.drawRect(r, P('#000000', a)); leave(f)
def eyecam(n, z=1., dx=0., dy=0., r=0.):
    z = max(z, (254+2*abs(dx)+150*abs(r))/250, (144+2*abs(dy)+254*abs(r))/160)      # never show the edge of the panel
    x0, y0 = dict(E_d=(470, 40), E_r=(1080, 235))[n]; return Cam(x0+125+dx, y0+80+dy, 6.72*z, r)
def hitk(n, hits, d=10): return max([1-seg(n, h, h+d) for h in hits if n >= h]+[0.])
def imp(n, hits, a=1, b=2, extra=()):
    m = {}
    for h in hits: m[h] = a; m[h+1] = b
    for h in extra: m.update({h: a, h+1: b, h+2: a, h+3: b})
    return m.get(n, 0)
def duo(f, cam, d=None, r=None, dk=None, rk=None, order='dr', fit=True):
    if fit:      # keep the cropped edges of the cut-outs outside the frame
        hw, hh, m = W/2/K/cam.z, (H/2-(f.barh if f.barh else 0))/K/cam.z, 14+abs(cam.r)*330
        if r is not None: g = m+abs(r.r)*330+18; r.dx += max(0, cam.x+hw+g-(1672+r.dx)); r.dy += max(0, cam.y+hh+g*.6-(941+r.dy))
        if d is not None: g = m+abs(d.r)*330; d.dx -= max(0, d.dx-(cam.x-hw-g)) ; d.dy += max(0, cam.y+hh+g*.6-(941+d.dy))
    enter(f, cam)
    for o in order:
        if o == 'd' and d is not None: demon(f, d, **(dk or {}))
        if o == 'r' and r is not None: ronin(f, r, **(rk or {}))
    leave(f)
def rfire(f, k=1., x=280, y=430, r=820, **kw): fire(f, np.maximum(mrad(x, y, r, .8), mbottom(840, 300)*mside(1100, 500))*k, **kw)
def gradbg(f, cols, x=W/2, y=H/2, r=1250):
    """an energy void instead of a flat burst: plasma streaming outward from (x, y). cols picks the hue"""
    c = rgb(cols[1]); pal = BLUE if c[2] > c[0] else RED; f.solid('#05051c' if pal is BLUE else '#0e0318'); f.soft(x, y, r*1.1, '#2a5cff' if pal is BLUE else '#c0145a', .75)
    tunnel(f, x, y, 1.5, hole=-40, cols=pal, gain=.78, spin=.12, a=.7); f.soft(x, y, r*.30, '#a8e0ff' if pal is BLUE else '#ff7ab0', .30); motes(f, 40, 3, '#bfe6ff' if pal is BLUE else '#ff9ac8')
def diag(f, x=W/2, sl=.34, side=1, gap=0):       # clip to one side of a slanted cut
    s_ = sl*H/2; p = poly([(x+s_+gap*side, -10), (x-s_+gap*side, H+10), (x-s_+side*3000, H+10), (x+s_+side*3000, -10)]); f.c.save(); f.c.clipPath(p, True); f.g.save(); f.g.clipPath(p, True)
def undiag(f): f.c.restore(); f.g.restore()
def streaks(f, c='#c9d8ff', a=.5, sg=1, n=46, seed=3): speed_lines(f, n, c, a, 7600*sg, seed, 7)
def lens(f, x, y, k, c='#9fdcff'): f.soft(x, y, 420*k, c, .7); f.em(poly([(x-900*k, y), (x, y-5*k), (x+900*k, y), (x, y+5*k)]), c, .9*min(1, k)); f.em(poly([(x, y-260*k), (x-4*k, y), (x, y+260*k), (x+4*k, y)]), '#ffffff', .9*min(1, k)); f.soft(x, y, 90*k, '#ffffff', 1.)
def fogfront(f, c='#c0486e', a=.4, y=1000, h=420, v=40): mist(f, y, h, c, a, v)
# ---------------------------------------------------------------- the two of them in flight: real cut-outs on brush trails
def fadeg(a, b): return skia.GradientShader.MakeLinear([skia.Point(*a), skia.Point(*b)], [0xFF000000, 0x00000000])
def fighter(f, x, y, s, p, who='r', vel=(0, 0), flip=False, rim='#8fb4ff', body=None, r=0., glow=1., t=None, front=True, blade=1., trail=True):
    v = math.hypot(*vel)+1e-6; ux, uy = -vel[0]/v, -vel[1]/v; k = s*.40*K; sg = (-1 if flip else 1) if who == 'd' else (1 if flip else -1); cx, cy = (430, 470) if who == 'd' else (1290, 560)
    cols = RED if who == 'd' else BLUE; L = 640*s; ty = 95*s; bx = x+ux*30*s; tt = f.t2; front = front and uy > -.45
    def wake(w0, off, l, sd, a=1.):
        q = [(bx+ux*L*l*u+(-uy)*(off+46*s*u*sin(u*6-tt*9+sd)), y+ty*(1-.3*u)+uy*L*l*u+ux*(off+46*s*u*sin(u*6-tt*9+sd))) for u in np.linspace(-.08, 1, 26)]; flamerib(f, q, [w0*s*(.5+.5*sin(pi*min(1, .3+u*.7)))*(1-u*.3) for u in np.linspace(0, 1, 26)], cols, sd, a, glow=.15*glow)
    if trail: wake(190, 0, 1., 1); wake(110, -60*s, .8, 2)
    b = skia.Rect.MakeXYWH(x-700*s, y-560*s, 1400*s, 1200*s)
    for c in (f.c, f.g): c.saveLayer(b, None)
    for c in (f.c, f.g): c.save(); c.translate(x, y); c.rotate(math.degrees(r)); c.scale(sg*k, k); c.translate(-cx, -cy)
    sw = p.v[9]
    if who == 'd': q = clamp((p.v[2]+130)/160); demon(f, Pose(wind=2.6, hand=lerp(.45, -.6, q), gz=lerp(1, 1.35, q), gx=60*q, gy=-70*q, curl=lerp(.6, -.4, q)), eyes=1.1, occ=.9)
    else: ronin(f, Pose(wind=2.8, arm=clamp(sw*.14, -.2, .36)), occ=.9, eye=.5, bladeglow=.7*blade, blade=blade)
    for c in (f.c, f.g):      # feather the cropped edges of the cut-out
        c.drawPaint(P(shader=fadeg((0, 520 if who == 'd' else 640), (0, 800 if who == 'd' else 890)), mode=skia.BlendMode.kDstIn))
        x0, x1 = (150, 10) if who == 'd' else (1560, 1665); c.drawPaint(P(shader=fadeg((x0, 0), (x1, 0)), mode=skia.BlendMode.kDstIn)); c.restore()
    for c in (f.c, f.g): c.restore()
    if front: wake(66, 60*s, .8, 3)
def dissolve(f, k, fn, edge='#ff5a4a', seed=0):      # burn away whatever fn draws; k 0..1
    if k >= 1: return
    N = tile(seed); y_, x_ = np.mgrid[0:270, 0:480]; m = smp(N, x_/170, y_/170)*.62+(1-y_/270)*.0+x_/480*.12; m = (m-m.min())/(m.max()-m.min()); al = clip01((m-k*1.08+.04)*26); r_ = skia.Rect.MakeWH(W, H)
    a = np.zeros((270, 480, 4), np.uint8); a[..., 3] = al*255; f.c.saveLayer(None, None); f.g.saveLayer(None, None); fn()
    for c in (f.c, f.g): c.drawImageRect(img_from(a), r_, LINEAR, P(mode=skia.BlendMode.kDstIn)); c.restore()
def shard(f, x, y, s, r, i, c, cs, rim):      # a sliver of something broken
    f.push(x, y, s, r); f.cel(poly([(hr(-70, -40, i), hr(-8, 6, i, 1)), (hr(-10, 20, i, 2), hr(-26, -12, i, 3)), (hr(40, 80, i, 4), hr(-6, 10, i, 5)), (hr(-16, 10, i, 6), hr(8, 18, i, 7))]), c, cs, rim, L=(-3, -5), w=2.2); f.pop()
def bladept(f, o, cam, b):      # screen position at fraction b along the ronin's blade
    AA = aff((1442., 650.), o.arm, 1., (o.ax, o.ay-1.6*sin(f.t2*1.9+1))); (x, y), = ap(AA, [[1322-657*b, 854+138.5*b]]); x, y = rot((x+o.dx-cam.x)*K*cam.z, (y+o.dy-cam.y)*K*cam.z, cam.r); return W/2+x+cam.sx, H/2+y+cam.sy

# ---------------------------------------------------------------- staging helpers for the light show
def scr(cam, x, y): return W/2+(x-cam.x)*K*cam.z+cam.sx, H/2+(y-cam.y)*K*cam.z+cam.sy
def shk(n, hits, x=W/2, y=H/2, k=34, d=16, r=1700): return [(x, y, 60+r*eo(n, h, h+d, 1.6), 150, k*(1-seg(n, h, h+d))) for h in hits if h <= n < h+d] or None
def spliteyes(f, kd, kr, z=0., t=0.):
    """slanted split screen: his eye, its eye. kd / kr 0..1 ignite each side"""
    f.solid('#020106')
    for nm, sd, k, c, h, cx, C_ in (('E_d', -1, kd, '#ff1a6a', '#ffd0e6', 480, (583, 118)), ('E_r', 1, kr, '#28a8ff', '#e2f8ff', 1440, (1150, 306))):
        if k <= 0: continue
        diag(f, W/2, .30, sd, 5*sd); f.push(cx-W/2, 0); panel(f, nm, Cam(*C_, 7.6*(1+z), .02*sd)); f.pop(); f.solid('#03020c', .92*(1-ss(k, 0, .55))); f.soft(cx, 520, 760*k, c, .42*k); f.soft(cx, 520, 300*k, h, .30*max(0, sin(pi*k))); motes(f, 16, 3+sd, c, k)
        if sd > 0: q_ = K*7.6*(1+z); lens(f, cx+(1142-C_[0])*q_, 540+(297-C_[1])*q_, .85*k*(.75+.25*sin(f.t*9)))
        else: f.soft(cx-90, 470, 260, '#ff2040', .7*k)
        undiag(f)
    q = min(1, max(kd, kr)*1.4); f.em(poly([(W/2+.30*H/2+3, -10), (W/2+.30*H/2-3, -10), (W/2-.30*H/2-3, H+10), (W/2-.30*H/2+3, H+10)]), '#ffffff', q, gk=.8, gw=6)
def inkcut(f, n, h, seed=0, d=4, rr=-.12, inv=False):      # ink thrown across the frame for a few frames after a hit
    if h <= n < h+d: ink(f, .25+(n-h)/d*.75, seed, rr=rr, inv=inv); f.g.save(); f.g.resetMatrix(); f.g.clear(skia.ColorBLACK); f.g.restore(); f.post.update(impact=0, ca=0, flash=0, shock=None, zoomblur=0, vig=0, grade=0); return True
    return False
def domain(f, cam, kind='b', z=1., keep=('mid', 'near'), r=0.):      # the shrine adrift in another sky
    cosmos(f, kind, z, dx=-(cam.x-836)*.25-8*f.t, dy=-(cam.y-470)*.25, r=r)
    for l in keep: layer(f, cam, l, tintf((.34, .46, 1.0) if kind == 'b' else (.85, .30, .62), sat=.7))
def orbshot(f, x0, y0, x1, y1, p, r=60, cols=None, seed=0):      # a ball of plasma thrown across the frame, dragging light
    if not 0 < p < 1: return
    cols = cols or RED; x, y = lerp(x0, x1, p), lerp(y0, y1, p); a = math.atan2(y1-y0, x1-x0); L = 620*min(1, p*3); flamerib(f, [(x-cos(a)*L*u+18*sin(u*9-f.t*20)*u, y-sin(a)*L*u+22*sin(u*7-f.t*22+seed)*u) for u in np.linspace(-.02, 1, 24)], [r*1.25*(1-u)**.6+2 for u in np.linspace(0, 1, 24)], cols, seed, 1, glow=.4); orb(f, x, y, r, cols, seed=0, light=.7)
