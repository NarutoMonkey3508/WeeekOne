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
def gradbg(f, cols, x=W/2, y=H/2, r=1250): f.c.drawPaint(P(shader=rad((x, y), r, cols)))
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
