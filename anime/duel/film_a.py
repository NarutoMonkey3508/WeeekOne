from base import *
# =============================================================== ACT ONE - the blood moon
@shot(0, 5, [(30, 'bell', 1.), (30, 'drop', .7), (110, 'bell', .6)])
def s01(f):
    n = f.n; cam = mooncam(960, lerp(500, 560, f.p), lerp(4.6, 3.4, ss(f.p)), .02*f.p)
    if n < 110 or n >= 116:
        scene(f, cam, skip=('mid', 'near'), lamps=0, drift=16, dim=ss(n, 24, 70)); petals(f, 26, 1, (-120, 60), 20, a=ss(n, 40, 90))
        if 30 <= n < 60: ring(f, *moonpos(cam)[:2], 1500*eo(n, 30, 60, 2), 5, '#cfe0ff', 1-seg(n, 30, 60))
    else: panel(f, 'E_d', eyecam('E_d', 1.08+.02*(n-110), 6, 8)); f.soft(1020, 420, 700, '#ff1020', .5)
    f.post.update(impact={110: 1, 111: 2, 114: 2, 115: 1}.get(n, 0), icol=('#0a0208', '#ff2036'), ca=3*hitk(n, (30, 110), 10), fade=1-ss(n, 18, 60) if n < 60 else 0); bars(f); cap(f, 'They say the moon only bleeds once.', 128, 194)
@shot(5, 6, [(40, 'bell', .8), (120, 'bell', .8), (200, 'bell', .7), (0, 'wind', .5)])
def s02(f):
    n = f.n; q = eio(f.p, 0, 1, 2); cam = Cam(lerp(1050, 836, q), lerp(40, 560, q), lerp(1.45, 1.12, q)); scene(f, cam, drift=14); petals(f, 70, 2, (-190, 95), 20); fogfront(f, '#c0486e', .35*q); branches(f, f.t, 'rl', z=1.25, dy=lerp(-160, 0, ss(n, 0, 120)))
    petals(f, 9, 7, (-420, 190), 70, a=.9); f.post.update(fade=1-ss(n, 0, 16)); bars(f); cap(f, 'On that night, no one at the shrine lights a lantern.', 60, 200)
@shot(11, 4, [(80, 'crack', 1.), (110, 'crack', .8), (130, 'crack', 1.), (80, 'boom', .5), (0, 'drone', .7)])
def s03(f):
    """the moon cracks, then bleeds"""
    n = f.n; H_ = (80, 110, 130); cam = mooncam(960, 500, 4.2+.006*n, -.03*f.p, *shake(f, 16*hitk(n, H_, 14))); rd = ss(n, 84, 150); scene(f, cam, red=rd, skip=('mid', 'near'), lamps=0, drift=22); x, y, r = moonpos(cam)
    for k, h in enumerate(H_):
        if n >= h:
            for j in range(4): a = 1.1+k*2.1+j*1.57+hr(-.4, .4, k, j); p = eo(n, h, h+9); bolt(f, x+cos(a)*r*.05, y+sin(a)*r*.05, x+cos(a)*r*1.02*p, y+sin(a)*r*1.02*p, k*7+j, w=3.4, amp=26*p, br=2, c='#ff1a30')
    if n >= 96:
        for i in range(11): u = hr(-.8, .8, i); q = ei(n, 96+hr(0, 20, i, 1), 160+hr(0, 40, i, 2), 2); f.c.drawPath(taper([(x+u*r, y+r*.55*math.sqrt(1-u*u)+j/8*700*q) for j in range(9)], [9*(1-.7*j/8)*hr(.5, 1.2, i, 3)+1 for j in range(9)]), P('#c80a20')) if q > 0 else None
    if n >= 80: shards(f, 46, 5, GLASS_V, ss(n, 80, 90), x, y, 1300, push=eo(n, 80, 159, 2), t=(n-80)/40, up=-1.5)
    f.post.update(shock=shk(n, H_, x, y))
    petals(f, 30, 3, (-200, 100), 20); f.post.update(impact=imp(n, H_), icol=('#0a0208', '#ff2a3c'), ca=2+7*hitk(n, H_, 12)); bars(f)
@shot(15, 5, [(20+i*10, 'snuff', .8) for i in range(8)]+[(130, 'boom', 1.), (130, 'choir', 1.), (0, 'wind', .6)])
def s04(f):
    """eight lanterns go out; something opens its eyes"""
    n = f.n; L_ = [1-ss(n, 20+i*10, 25+i*10) for i in (5, 4, 6, 7, 3, 0, 2, 1, 1)]; tot = sum(L_)/9; cam = Cam(836, 520, 1.12+.10*f.p, 0, *shake(f, 24*hitk(n, (130,), 30))); scene(f, cam, red=1, lamps=L_, dim=.25+.75*tot if n < 130 else .5+.4*ss(n, 130, 160), lampred=0)
    for i, (lx, ly, lr, d) in enumerate(LAMPS):
        h = 20+(5, 4, 6, 7, 3, 0, 2, 1, 1)[i]*10
        if h <= n < h+22: enter(f, cam, d); smoke(f, lx, ly-20, lr*1.6, (n-h)/22, '#4a2038', '#1c0a18', 6, i, 1.2); leave(f)
    if n >= 104:
        k = ss(n, 104, 124)*(1.2 if n >= 130 else 1); g = Pose(z=1.12, dx=330, dy=90, wind=2.2)
        if n >= 130: fire(f, np.maximum(mrad(960, 560, 1100*eo(n, 130, 170), .7), mbottom(620, 460)*ss(n, 130, 160)), size=760); orb(f, 960, 430, 470*eo(n, 130, 165), RED, void=True); shards(f, 40, 2, STONE, 1, push=eo(n, 130, 199, 2), t=(n-130)/60, layer='b'); enter(f, Cam()); demon(f, g, a=ss(n, 134, 160), eyes=1.6); leave(f); [tendril(f, 960+hr(-300, 300, i), 1050, -pi/2+hr(-.7, .7, i), 1100, (n-130-i*3)/60, 60, 2.4, i) for i in range(8)]
        else: 
            enter(f, Cam(836-330*0, 470.5)); 
            for (ex, ey), r in (((575+355, 110+48), 13), ((604+358, 151+48), 9)): f.em(oval(ex, ey, r*1.5*k, r*.8*k), '#ff2436', 1, gk=2); f.soft(ex, ey, 100*k, '#ff1020', .8)
            leave(f)
    if n >= 130: shards(f, 40, 2, STONE, 1, push=eo(n, 130, 199, 2), t=(n-130)/60, layer='f')
    f.post.update(shock=shk(n, (130,), 960, 430, 60, 24), impact=imp(n, (), extra=(130,)), icol=('#0a0208', '#ff2036'), ca=1+8*hitk(n, (130,), 20), zoomblur=.07*hitk(n, (130,), 18), flash=ei(n, 190, 199, 2)*.0); bars(f, 1-ss(n, 128, 140))
@shot(20, 6, [(0, 'wind', 1.)]+[(12+i*24, 'step', .35) for i in range(10)])
def s05(f):
    """the wanderer comes through the blossoms"""
    n = f.n; x = n*2.6; cam = Cam(1180-x*.55, 500, 1.18); scene(f, cam, red=.0, drift=10); bob = abs(sin((n-12)*pi/24)); fogfront(f, '#7a4a8c', .3)
    duo(f, Cam(1130, 500, 1.18), None, Pose(wind=1.5, dy=9-15*bob, dx=130-60*f.p, r=.012*sin((n-12)*pi/24), head=.02*sin((n-6)*pi/12)))
    petals(f, 60, 4, (330, 110), 22); petals(f, 7, 9, (900, 240), 80); branches(f, f.t, 'l', z=1.5, dx=220-n*2.2); f.post.update(fade=1-ss(n, 0, 14)); bars(f); cap(f, 'No one, except a man with nothing left to lose.', 60, 190)
@shot(26, 3, [(0, 'wind', .7), (70, 'cloth', .6), (80, 'click', 1.)])
def s06(f):
    """thumb on the guard"""
    n = f.n; k = hitk(n, (80,), 16); cam = Cam(lerp(1300, 1385, eio(f.p)), 790, 2.35-.1*f.p, -.04, *shake(f, 5*k)); bokeh(f, 60-n*.6, 0, 1.3, '#a9a0d0'); duo(f, cam, None, Pose(wind=1.3, arm=-.05*eo(n, 80, 86)-.004*sin(f.t*3)), rk=dict(bladeglow=.9*k))
    if n >= 80: q = seg(n, 80, 112); xx = lerp(1330, 700, eo(q, 0, 1, 2)); lens(f, W/2+(xx-cam.x)*K*2.3, H/2+(852+(1330-xx)*.21-cam.y)*K*2.3-10, .8*(1-q))
    petals(f, 16, 5, (260, 120), 40); f.post.update(ca=1+3*k); bars(f)
@shot(29, 4, [(0, 'wind', .6), (78, 'shing', .8), (80, 'tick', .8)])
def s07(f):
    """the hat lifts: one eye"""
    n = f.n; u = ss(n, 30, 86); cam = Cam(lerp(1230, 1185, u), lerp(330, 312, u), lerp(2.0, 3.0, eio(f.p, 0, .75)), 0); bokeh(f, -40+n*.5, 30, 1.35, '#a9a0d0'); duo(f, cam, None, Pose(wind=1.6, head=lerp(-.10, .05, u), hy=lerp(8, 0, u)), rk=dict(eye=1.5*max(0, 1-seg(n, 80, 128)) if n >= 78 else 0))
    petals(f, 20, 6, (300, 130), 34); f.post.update(ca=4*hitk(n, (80,), 14), flash=.25*hitk(n, (80,), 5)); bars(f)
@shot(33, 5, [(0, 'wind', .4), (60, 'drone', .8)]+[(80+i*14, 'lantern', .8) for i in range(7)])
def s08(f):
    """lanterns relight - red. petals fall upward"""
    n = f.n; o_ = (0, 1, 2, 3, 4, 5, 6, 6, 6); L_ = [max(0, ss(n, 80+o_[i]*14, 84+o_[i]*14)) for i in range(9)]; cam = Cam(836+60*sin(f.p*2), 520, 1.0+.16*f.p, .02*sin(f.t)); scene(f, cam, red=1, lamps=L_, lampred=1, dim=.6); vortex(f, 960, 210, 1150*ss(n, 60, 190), .32, RED, .9*ss(n, 60, 140))
    for i, (lx, ly, lr, d) in enumerate(LAMPS):
        h = 80+o_[i]*14
        if n >= h: enter(f, cam, d); f.soft(lx, ly, lr*9, '#ff2036', .8*(1-seg(n, h, h+16))); leave(f)
    fire(f, mbottom(1080-330*ss(n, 90, 199), 420), size=700); duo(f, Cam(960, 500, 1.02), None, Pose(wind=1.9, dx=110), rk=dict(cf=tintf((.75, .45, .55)))); petals(f, 60, 8, (40, -240*ss(n, 40, 110)+60*(1-ss(n, 40, 110))), 22, up=True); bars(f, 1)
@shot(38, 6, [(0, 'swirl', 1.), (150, 'boom', 1.), (150, 'choir', 1.), (200, 'riser', 1.)])
def s09(f):
    """the demon steps out of the fire"""
    n = f.n
    if n < 60: k = f.t; f.solid('#0a0208'); tunnel(f, 960, 540, 1.1+.02*n, hole=60+n*3.0, gain=1.0); embers(f, 60, 3, v=-600)
    elif n < 150:
        q = seg(n, 60, 150); cam = Cam(lerp(210, 250, q), lerp(560, 600, q), lerp(2.0, 2.5, q), -.05+.08*q, *shake(f, 5)); bokeh(f, 0, 0, 1.3, red=1); fire(f, np.maximum(mrad(500, 300, 1300, .8), .55), size=900, vel=(120, -420)); duo(f, cam, Pose(wind=2.4, hand=lerp(.28, -.05, eio(q)), curl=lerp(1.2, -.35, eio(q, .1, .9)), gz=lerp(.85, 1.12, q)), dk=dict(eyes=0)); ox, oy = scr(cam, 212, 680); orb(f, ox, oy, 250*eo(q, .15, 1, 2)*(1+.03*sin(f.t*30)), RED); orbarcs(f, ox, oy, 250*eo(q, .15, 1, 2), 3, '#ff5aa0', 5, ss(q, .2, .5)); embers(f, 70, 4, v=-520)
        for i in range(5): tendril(f, -40+i*60, 1100, -1.2+.15*i, 1300, (n-66-i*12)/62, 54, 2.0+.3*i, i+20)
    else:
        q = eo(n, 150, 200); cam = Cam(lerp(560, 520, q), lerp(240, 400, q), lerp(2.3, 1.22, q), .05*(1-q), *shake(f, 5+34*hitk(n, (150,), 26))); scene(f, cam, red=1, lampred=1); vortex(f, 1000, 230, 1250, .30, RED); shards(f, 44, 4, STONE, 1, up=.9, layer='b'); fire(f, np.maximum(mrad(420, 480, 1200, .8), mbottom(760, 380)), size=760, vel=(60, -480)); duo(f, cam, Pose(wind=2.6, hand=-.06, head=.03*sin(f.t*2)), dk=dict(eyes=1.2+1.4*hitk(n, (150,), 40)))
        for i in range(6): tendril(f, 200+i*110, 1120, -1.9+.32*i, 1500, (n-150-i*4)/85, 70, 2.3, i+3)
        if n % 14 < 4 and n > 160: bolt(f, hr(900, 1800, n//14), -20, hr(700, 1700, n//14, 2), hr(500, 900, n//14, 3), n//14, w=8)
        kanji(f, '鬼', 1470, 420, 520, (n-154)/84, back='#b00a1e'); embers(f, 90, 5, v=-520); shards(f, 44, 4, STONE, 1, up=.9, layer='f')
    f.post.update(impact=imp(n, (60,), extra=(150,)), icol=('#0a0208', '#ff2036'), ca=2+8*hitk(n, (150,), 20), zoomblur=.03 if n < 60 else .08*hitk(n, (150,), 18), flash=ei(n, 228, 239, 2))
@shot(44, 6, [(0, 'impact', 1.), (40, 'impact', 1.), (40, 'bell', 1.), (80, 'slash', 1.), (80, 'impact', .8), (200, 'riser', 1.)])
def s10(f):
    """face / face / title"""
    n = f.n
    if n < 80: spliteyes(f, eo(n, 0, 16, 2), eo(n, 40, 56, 2) if n >= 40 else 0, .0016*n)
    else:
        m = n-80; cam = Cam(836, 470.5, 1.10-.0004*m, 0, *shake(f, 22*hitk(n, (80,), 16))); scene(f, cam, red=1, lampred=1); rfire(f, 1.); duo(f, cam, Pose(wind=2.), Pose(wind=2.), dk=dict(eyes=1.3)); f.solid('#050108', .62*ss(m, 6, 30)); q = eo(m, 4, 22)
        pts = [(lerp(150, 1790, j/20), 560-60*j/20+18*sin(j*.7)) for j in range(21)]; f.ribbon(pts[:max(2, int(21*q))], [190*(.7+.3*sin(pi*j/20)) for j in range(21)][:max(2, int(21*q))], '#b00a1e', 1, 'brush2', 0, q, glow=.12)
        for i, ch in enumerate('月下ノ鬼'):
            a = eo(m, 10+i*8, 16+i*8); s = 1+.9*(1-a)
            if a > 0: f.push(500+i*300, 548-20*i, s, -.03); f.text(ch, 0, 120, 330 if ch != 'ノ' else 230, '#fff6ee', a, 'YujiBoku-Regular', .5, glow=.18); f.pop()
        f.text('DEMON  BENEATH  THE  MOON', 965, 868, 62, '#ffe6d8', ss(m, 48, 66), 'Cinzel%5Bwght%5D', .5, 14, glow=.4)
        if m < 26: p = m/26; f.em(poly([(-60, 900-60), (2000, 150), (2000, 162), (-60, 900-44)]), '#ffffff', 1-p, gk=2)
        petals(f, 40, 12, (-300, 130), 24); embers(f, 60, 3)
    f.post.update(impact=imp(n, (0, 40), extra=(80,)), icol=('#060820', '#dff0ff') if 40 <= n < 80 else ('#0a0208', '#ff2036'), ca=1+7*hitk(n, (0, 40, 80), 12), shock=shk(n, (80,), 960, 540, 50, 20), flash=.9*hitk(n, (80,), 6)+ei(n, 224, 239, 2))
# =============================================================== ACT TWO - the duel
@shot(50, 4, [(0, 'impact', .9)]+[(i*8, 'step', .7) for i in range(20)]+[(60, 'whoosh', .8), (100, 'whoosh', .8), (130, 'whoosh', 1.)])
def s11(f):
    """he runs"""
    n = f.n
    if n < 60:
        cam = Cam(836+((-n*26) % 700)*1.-350, 560, 1.35, -.04, *shake(f, 5)); scene(f, cam, red=1, lampred=1, skip=('near',)); streaks(f, '#ffc0c8', .55, -1); x = lerp(1500, 860, eo(n, 0, 60, 2))
        for i in range(4, 0, -1): fighter(f, x+i*70, 720, 2.3, runp((n-i*2)/24), 'r', (-900, 0), True, body=('#ff3a50', '#8a1022'), glow=.3) if n > i*3 and False else None
        fighter(f, x, 740+10*sin(n*.9), 2.5, runp(f.t2), 'r', (-900, 0), True, '#ffb0b0'); fire(f, mbottom(900, 240), vel=(900, -300), size=700); petals(f, 40, 3, (1300, 80), 26)
    elif n < 130:
        q = seg(n, 60, 130); bokeh(f, (n*40) % 500-250, 0, 1.6, red=1); streaks(f, '#ffd0d0', .7, -1, 70); b = abs(sin(n*pi/8)); duo(f, Cam(1215-30*q, 400, 1.75+.25*q, -.05, *shake(f, 7)), None, Pose(wind=3.6, dy=-12*b, r=-.05, head=.07), rk=dict(eye=.9*ss(n, 96, 104))); petals(f, 34, 5, (1700, 120), 44)
    else:
        q = seg(n, 130, 160); cam = Cam(500, 380, 1.3+.5*ei(q)); scene(f, cam, red=1, lampred=1); fire(f, np.maximum(mrad(520, 480, 1000, .8), mbottom(700, 400)), size=760); duo(f, cam, Pose(wind=2.6, hand=lerp(.1, -.35, eo(q)), curl=-.3, gz=1+.4*q, dx=150*q), dk=dict(eyes=1.7)); radial_lines(f, 900, 480, 640, 80, '#ff8c80', .6)
    f.post.update(impact=imp(n, (0, 130)), icol=('#0a0208', '#ff2036'), ca=3, zoomblur=.05 if n >= 130 else .02, flash=.8*hitk(n, (0,), 6))
@shot(54, 2, [(0, 'shing', 1.), (40, 'slash', 1.), (40, 'impact', 1.), (52, 'boom', .8)])
def s12(f):
    """first cut"""
    n = f.n
    if n < 40: q = n/40; f.solid('#04020a'); duo(f, Cam(1190, 312, 2.7+.5*q), None, Pose(wind=.4, head=.02), rk=dict(eye=1.6*ss(n, 6, 16), cf=tintf((.32, .36, .62)))); f.post.update(vig=.7, ca=1)
    elif n < 52:
        p = seg(n, 40, 46); f.solid('#a80a1c'); enter(f, Cam(836, 480, 1.05)); demon(f, Pose(wind=2.5, dx=-30), sil='#0a0208', eyes=0); ronin(f, Pose(wind=3, dx=-90, arm=.30), sil='#0a0208'); leave(f); f.em(poly([(-50, 780), (lerp(-50, 2000, p), lerp(780, 300, p)), (lerp(-50, 2000, p*.5), lerp(780, 300, p*.5)+16)]), '#ffffff', 1, gk=1.6); f.post.update(impact=imp(n, (40,)), ca=5, vig=0)
    else:
        m = n-52; cam = Cam(700, 470, 1.15, .03, *shake(f, 30*hitk(n, (52,), 22))); scene(f, cam, red=1, lampred=1); rfire(f, .9); duo(f, cam, Pose(wind=3, dx=-60-60*eo(m, 0, 20), r=-.06*eo(m, 0, 12), head=-.10*eo(m, 0, 8)), dk=dict(eyes=.8)); moonslash(f, 700, 560, 620, -2.7, .6, (m+3)/34, 150); burst(f, 760, 520, 620, m/14); sparks(f, 760, 520, m/24, 60, 1500, 4, '#ffb0a0'); pburst(f, 760, 520, m/40, 70, 1100, 5); f.post.update(ca=2+6*hitk(n, (52,), 12), zoomblur=.08*hitk(n, (52,), 12), flash=.7*hitk(n, (52,), 5))
HK = [20, 50, 80, 110, 130, 150]
def cut_ronin(f, m, seed=0, flip=False, big=1.05):      # he swings: anticipation -> smear -> follow-through
    a = lerp(-.12, .34, eo(m, 0, 4)); gradbg(f, ['#9cc8ff', '#2c3f9c', '#0a0a2a'], 900, 560); radial_lines(f, 800, 620, 560, 80, '#d8eaff', .45)
    if flip: f.push(W, 0, 1, 0, -1, 1)
    duo(f, Cam(960, 540, 1.18*big+.008*m, .05, *shake(f, 22*hitk(m, (0,), 10))), None, Pose(wind=3, arm=a, dx=-60*eo(m, 0, 6), r=-.05*eo(m, 0, 5)), rk=dict(bladeglow=1, eye=.8)); moonslash(f, 610, 640, 540*big, -2.9, .5, (m+3)/22, 150, seed=seed, r0=.1); burst(f, 420, 560, 560, m/8, seed=seed); sparks(f, 420, 560, m/20, 40, 1300, seed, '#dff0ff'); shards(f, 34, seed, GLASS_B, 1, 420, 560, push=eo(m, 0, 30, 2), t=m/20)
    if flip: f.pop()
def cut_demon(f, m, seed=0, flip=False):
    gradbg(f, ['#ff5040', '#8a0a1c', '#14030c'], 700, 560); radial_lines(f, 760, 560, 560, 80, '#ff9a88', .45)
    if flip: f.push(W, 0, 1, 0, -1, 1)
    q = eo(m, 0, 6); duo(f, Cam(560, 440, 1.35+.01*m, -.06, *shake(f, 22*hitk(m, (0,), 10))), Pose(wind=3, hand=lerp(.35, -.38, q), curl=lerp(.7, -.35, q), gz=lerp(1, 1.42, q), gx=40*q, gy=-20*q, dx=60*q, r=.05*q), dk=dict(eyes=1.6)); claws(f, 720, 560, 560, -2.5, .7, (m+3)/22, 74, 4, 105); sparks(f, 1050, 600, m/20, 40, 1300, seed, '#ff8a70'); shards(f, 34, seed, STONE, 1, 1050, 600, push=eo(m, 0, 30, 2), t=m/20)
    if flip: f.pop()
def cut_clash(f, m, seed=0, big=1.):      # blade against claw, nose to nose
    cam = Cam(850, 500, 1.22*big+.012*m, .04*sin(seed), *shake(f, 30*hitk(m, (0,), 14)+5)); scene(f, cam, red=1, lampred=1); rfire(f, 1.); duo(f, cam, Pose(wind=3, dx=110, hand=-.42, gz=1.12, r=.05, head=.05), Pose(wind=3, dx=-110, arm=.24, r=-.05), dk=dict(eyes=1.5), rk=dict(bladeglow=1, eye=.7)); x, y = 800, 560; burst(f, x, y, 520*big, m/12, seed=seed); sparks(f, x, y, m/22, 60, 1600, seed); ring(f, x, y, 1300*eo(m, 0, 16, 2), 14, '#ffd8d0', 1-seg(m, 0, 16), sq=.5, rot_=seed); shards(f, 46, seed, GLASS_V, 1, x, y, push=eo(m, 0, 30, 2), t=m/20)
def cut_air(f, m, seed=0):      # both figures against the moon
    s_ = 1 if seed % 2 else -1; cam = mooncam(960-s_*m*3, 500, 3.0, .10*s_, *shake(f, 18*hitk(m, (0,), 12))); scene(f, cam, red=1, skip=('near',), lamps=0); x, y, r = moonpos(cam); vortex(f, x, y, 1500, .7, VIO, .8); q = eo(m, 0, 14, 2); fighter(f, x-s_*(60+230*q), y+30-60*q+3*m, 1.9, FP.mix(CUT1, LEAP, q), 'r', (s_*900, 0), s_ < 0, '#ffb8b8', r=-s_*.3*q); fighter(f, x+s_*(90+240*q), y+60-20*q+3*m, 2.0, FP.mix(CLAW1, CLAW0, q), 'd', (-s_*900, 0), s_ > 0, '#ff5060', r=s_*.3*q); moonslash(f, x, y+30, 330, -2.6, .7, (m+3)/22, 90, seed=seed, sq=.8); claws(f, x+40, y+60, 260, .6, 3.4, (m+1)/20, 34, 3, 46); burst(f, x, y+40, 330, m/11, seed=seed); sparks(f, x, y+40, m/22, 44, 1200, seed); streaks(f, '#ffd0d0', .4, s_, 30)
@shot(56, 8, [(h, 'slash', .9) for h in HK]+[(h, 'impact', .75) for h in HK]+[(180, 'shing', 1.), (200, 'charge', 1.), (240, 'bell', 1.), (240, 'impact', 1.), (240, 'boom', 1.)]+[(250+i*6, 'pop', .8) for i in range(8)])
def s13(f):
    n = f.n
    if n < 20: cam = Cam(836, 470, 1.35-.25*eo(n, 0, 20)); scene(f, cam, red=1, lampred=1); rfire(f); duo(f, cam, Pose(wind=2.6, dx=-40+60*n/20, hand=.2), Pose(wind=2.8, dx=60-80*n/20, arm=-.1), dk=dict(eyes=1.4)); streaks(f)
    elif n < 50: cut_ronin(f, n-20, 1)
    elif n < 80: cut_demon(f, n-50, 2)
    elif n < 110: cut_clash(f, n-80, 3)
    elif n < 130: cut_air(f, n-110, 1)
    elif n < 150: cut_demon(f, n-130, 5, True)
    elif n < 180: cut_ronin(f, n-150, 6, True)
    elif n < 240:
        q = seg(n, 180, 240); cam = Cam(lerp(1250, 1120, q), lerp(700, 540, q), lerp(1.9, 1.25, eio(q)), -.05*(1-q), *shake(f, 10*q)); scene(f, cam, red=1-.6*q, lampred=1); fire(f, np.maximum(mrad(1100, 700, 1300*q+10, .8), mbottom(1000-500*q, 400)), size=640, cols=BLUE, vel=(-60, -560)); duo(f, cam, None, Pose(wind=2.+1.4*q, arm=lerp(0, -.16, q)), rk=dict(bladeglow=q, eye=1.2*q))
        for i in range(40): u = (h1(i)+f.t*.9) % 1; a = hr(0, TAU, i, 1); rr = 1500*(1-u); petal1(f, 700+cos(a)*rr, 830+sin(a)*rr*.7, 28*u+8, a+u*8, f.t*8+i, ss(u, 0, .2))
    else:
        m = n-240; cam = Cam(640, 440, 1.10+.0012*m, .03, *shake(f, 46*hitk(m, (0,), 34)+3)); scene(f, cam, red=.35, lampred=1); rfire(f, .8*(1-seg(m, 0, 30)*.4)); duo(f, cam, Pose(wind=3.4, dx=-110*eo(m, 0, 24), r=-.10*eo(m, 0, 18), head=-.12*eo(m, 0, 12), hand=.3), dk=dict(eyes=.6)); moonslash(f, 860, 760, 760, -2.9, .2, (m+3)/52, 260, r0=.15, pet=60)
        for i in range(8): h = 10+i*6; pburst(f, hr(200, 1000, i), hr(250, 800, i, 1), (m-h)/36, 24, 520, i, 26); burst(f, hr(200, 1000, i), hr(250, 800, i, 1), 260, (m-h)/9, seed=i)
        kanji(f, '斬', 1450, 430, 500, (m-4)/70, back='#2434a8'); petals(f, 60, 4, (-500, 160), 28)
    if n >= 240: shards(f, 60, 8, GLASS_B, 1, 700, 520, push=eo(n, 240, 319, 2.4), t=(n-240)/50)
    if inkcut(f, n, 240, 3, 4): return
    f.post.update(shock=shk(n, HK, 900, 560, 26, 10)or shk(n, (240,), 760, 520, 70, 26), impact=imp(n, HK, extra=()), icol=('#0a0208', '#ffffff'), ca=1+7*hitk(n, HK+[240], 9), zoomblur=.10*hitk(n, HK+[240], 9), flash=.5*hitk(n, HK, 3)+.8*hitk(n, (240,), 8)+ei(n, 310, 319, 2)*.6)
DEF = [60, 70, 80, 90, 100, 110, 120, 130, 140, 150]
@shot(64, 6, [(0, 'choir', .8), (40, 'whoosh', 1.)]+[(h, 'clang', .8) for h in DEF]+[(170, 'boom', 1.), (180, 'whoosh', 1.), (200, 'riser', .8)])
def s14(f):
    """ten strikes of fire, ten parries"""
    n = f.n
    if n < 40: q = n/40; panel(f, 'E_d', eyecam('E_d', 1.08+.10*q, 0, 4, -.03)); f.soft(1010, 400, 700, '#ff1020', .5); f.soft(700+300*q, 380, 260, '#ff5040', .5); embers(f, 40, 1, v=-500); f.post.update(ca=2, flash=.8*hitk(n, (0,), 6)); return
    if n < 170:
        i = max([k for k, h in enumerate(DEF) if n >= h]+[-1]); m = n-DEF[i] if i >= 0 else 0; sd = 1 if i % 2 else -1; cam = Cam(1080+8*sd, 480, 1.16+.02*hitk(n, DEF), .02*sd, *shake(f, 24*hitk(n, DEF, 8)+3)); scene(f, cam, red=1, lampred=1); fire(f, np.maximum(mside(500, 700), mbottom(850, 260)), size=700, vel=(700, -120))
        for k in range(12):
            h = 50+k*10; p = (n-h+14)/38; yy = (250, 760, 480, 620, 330)[k % 5]; tendril(f, -80, yy+hr(-60, 60, k), hr(-.25, .25, k), 1250, p, 72, .7, k+30)
        [orbshot(f, -160, (250, 760, 480, 620, 330)[k % 5]+hr(-200, 200, k, 4), 800+hr(-90, 90, k), (420, 700, 520, 640, 460)[k % 5], (n-DEF[k]+13)/13, 74, RED, k) for k in range(10)]
        duo(f, cam, None, Pose(wind=3, arm=(.36 if sd > 0 else -.10)*(1-.4*seg(m, 0, 9)), dx=18*hitk(n, DEF, 6), r=.02*sd), rk=dict(bladeglow=1, eye=.5))
        if i >= 0: x, y = 800+hr(-90, 90, i), (420, 700, 520, 640, 460)[i % 5]; moonslash(f, x+260, y+60, 330, 3.7 if sd > 0 else 2.2, 2.2 if sd > 0 else 3.9, (m+2)/13, 80, seed=i, pet=12); burst(f, x, y, 330, m/9, seed=i); sparks(f, x, y, m/18, 36, 1300, i, '#ffb8a0', dirn=pi, spread=1.6)
    else:
        m = n-170; q = eo(m, 0, 14); cam = Cam(700, 470, 1.15+.004*m, -.03, *shake(f, 34*hitk(m, (0,), 26)+4)); scene(f, cam, red=1, lampred=1); fire(f, np.maximum(mrad(560, 420, 1500*q, .8), mbottom(600, 400)), size=820, vel=(260, -520)); duo(f, cam, Pose(wind=3.4, hand=-.5*q, gz=1+.9*q, gx=90*q, gy=-130*q, curl=-.5, dx=80*q, z=1+.08*q), None, dk=dict(eyes=1.9)); ox, oy = 1240, 420; R_ = 60+330*eo(m, 4, 70, 1.6); orb(f, ox, oy, R_, RED); orbarcs(f, ox, oy, R_, 1, '#ff5aa0', 7); shards(f, 40, 6, STONE, 1, ox, oy, push=.6, t=m/30, up=1.); [tendril(f, 500, 600, -1.5+i*.45, 1500, (m-i*2)/60, 80, 1.8, i+50) for i in range(6)]
    f.post.update(impact=imp(n, DEF[::3], extra=(170,)), icol=('#0a0208', '#ff2036'), shock=shk(n, DEF, 800, 560, 22, 9) or shk(n, (170,), 1200, 420, 60, 22), ca=2+5*hitk(n, DEF+[170], 8), zoomblur=.05*hitk(n, DEF, 6)+.09*hitk(n, (170,), 20), flash=ei(n, 228, 239, 2)*.9)
@shot(70, 6, [(i*8, 'step', .5) for i in range(30)]+[(40, 'whoosh', 1.), (80, 'clang', .9), (120, 'whoosh', 1.), (160, 'clang', 1.), (200, 'riser', 1.)])
def s15(f):
    """rooftops, under a red moon"""
    n = f.n
    if 104 <= n < 122:      # cut-ins at speed
        q = (n-104)/18; bokeh(f, (n*60) % 500-250, 0, 1.6, red=1); streaks(f, '#cfe4ff', .8, -1, 70); duo(f, Cam(1195-14*q, 320, 2.6+.3*q, .06, *shake(f, 8)), None, Pose(wind=3.8, head=.05), rk=dict(eye=1.4)); petals(f, 26, 5, (1900, 120), 50); f.post.update(ca=3, zoomblur=.03, flash=.6*(1-seg(n, 104, 108))); return
    if 184 <= n < 206:
        q = (n-184)/22; bokeh(f, 250-(n*60) % 500, 0, 1.6, red=1); fire(f, np.maximum(mside(700, 500), mbottom(760, 300)), vel=(-900, -260), size=800); streaks(f, '#ffc0b8', .8, 1, 70); duo(f, Cam(590+10*q, 170, 2.7+.3*q, -.06, *shake(f, 9)), Pose(wind=3.8, head=-.03), None, dk=dict(eyes=2.)); embers(f, 60, 5, v=-300); f.post.update(ca=3, zoomblur=.03, flash=.6*(1-seg(n, 184, 188))); return
    hs = (80, 160); cam = mooncam(1180-n*1.6, 330+20*sin(f.t*1.5), 2.5, -.05+.03*sin(f.t*1.3), *shake(f, 4+24*hitk(n, hs, 14))); scene(f, cam, red=1, lampred=1, skip=('near',), drift=-40); mx, my, mr = moonpos(cam); vortex(f, mx, my, 1300, .5, VIO, .9)
    def roof(x): return 850-60*abs(((x+n*24) % 1500)/750-1)**1.6+0*x
    pts = [(x, roof(x)) for x in range(-60, 2000, 30)]; f.cel(poly(pts+[(2000, 1200), (-60, 1200)]), '#140a1c', '#07030c', '#ff5a5a', L=(0, 16), w=4)
    for i in range(48): x = (i*44-n*24) % 2112-60; f.line(poly([(x, roof(x)+10), (x-46, 1100)], False), '#2c1630', 7); f.line(poly([(x+10, roof(x)+12), (x-34, 1100)], False), '#5a2038', 2)
    jr = max(sin(pi*seg(n, h-22, h+22)) for h in (40, 80, 160, 206)); jd = max(sin(pi*seg(n, h-20, h+22)) for h in (80, 120, 160)); near = max(hitk(n, (h,), 40)*0+max(0, 1-abs(n-h)/34) for h in hs); xr, xd = 690+90*sin(f.t)+130*near, 1330-60*sin(f.t*1.2)-170*near
    yr, yd = roof(xr)-150*1.55-190*jr, roof(xd)-150*1.6-170*jd; pr = FP.mix(runp(f.t2, 3), LEAP, min(1, jr*1.6)); pd = FP.mix(runp(f.t2+.2, 3), CLAW0, min(1, jd*1.6))
    for h in hs:
        if h-8 <= n < h+14: pr = FP.mix(CUT0, CUT1, eo(n, h-6, h+1)); pd = FP.mix(CLAW0, CLAW1, eo(n, h-6, h+1))
    for i in range(3): tendril(f, xd+40, yd+30, .1+.3*i-.3, 620, ((n+i*13) % 40)/40, 40, .8, i+n//40*3)
    fighter(f, xd, yd, 1.6, pd, 'd', (420, -760), True, '#ff5060', r=-.2*jd); fighter(f, xr, yr, 1.55, pr, 'r', (900, -200), False, '#ffc0b8', r=.25*jr)
    for h in hs:
        if n >= h: x, y = (xr+xd)/2, (yr+yd)/2-60; moonslash(f, x-40, y, 330, -2.4, .9, (n-h+3)/24, 110, seed=h); claws(f, x+60, y, 260, 5.4, 2.6, (n-h+1)/22, 40, 3, 50); burst(f, x, y, 420, (n-h)/12, seed=h); sparks(f, x, y, (n-h)/24, 60, 1500, h); ring(f, x, y, 1000*eo(n, h, h+18, 2), 12, '#ffd8d0', 1-seg(n, h, h+18), sq=.6)
    streaks(f, '#ffc8c8', .5, 1, 44); petals(f, 40, 6, (-1500, 60), 26); fire(f, mbottom(960, 220), vel=(-900, -200), size=600); f.post.update(impact=imp(n, hs), icol=('#0a0208', '#ffffff'), shock=shk(n, hs, (xr+xd)/2, (yr+yd)/2-60, 44, 16), ca=2+7*hitk(n, hs, 10), flash=.6*hitk(n, hs, 4)+ei(n, 228, 239, 2)+.7*(1-seg(n, 0, 6)))
@shot(76, 4, [(0, 'charge', 1.), (76, 'silence', 1.), (80, 'slash', 1.), (80, 'impact', 1.), (80, 'boom', 1.), (80, 'bell', .8)])
def s16(f):
    """everything into one swing"""
    n = f.n
    if n < 80:
        q = seg(n, 0, 76); cam = Cam(lerp(1240, 1180, q), lerp(560, 520, q), lerp(1.7, 1.25, q), 0, *shake(f, 3+16*q*(n < 76))); scene(f, cam, red=1-q, lampred=1-q); fire(f, np.maximum(mrad(1350, 760, 1200*q+80, .8), mbottom(1000-300*q, 400)), cols=BLUE, vel=(-80, -640), size=700); duo(f, cam, None, Pose(wind=2+2*q, arm=lerp(0, -.18, q)), rk=dict(bladeglow=q, eye=1.5*q))
        for i in range(70): u = (h1(i)+f.t*(.7+q)) % 1; a = hr(0, TAU, i, 1)+u*2; rr = 1500*(1-u); petal1(f, 800+cos(a)*rr, 720+sin(a)*rr*.7, 30*u+8, a+u*8, f.t*8+i, ss(u, 0, .2)*q)
        orb(f, 720, 800-60*q, 30+300*q**1.5, BLUE); orbarcs(f, 720, 800-60*q, 30+300*q**1.5, 2, '#7ad8ff', 6, q); shards(f, 40, 3, GLASS_B, q, 720, 760, up=.8)
        if n >= 76: f.solid('#000000', .9)
    else:
        m = n-80; cam = Cam(836, 470, 1.28-.12*eo(m, 0, 30), .04, *shake(f, 50*hitk(m, (0,), 36))); scene(f, cam, red=0); fire(f, mrad(500, 500, 1400*(1-seg(m, 0, 40)), .8), size=760); duo(f, cam, Pose(wind=4, dx=-90, r=-.08, hand=.15), Pose(wind=4, dx=-120, arm=.36, r=-.07), dk=dict(eyes=1.), rk=dict(bladeglow=1, eye=1.)); moonslash(f, 900, 820, 900, -3.05, .1, (m+3)/60, 330, r0=.12, pet=80); burst(f, 620, 520, 800, m/16); [ring(f, 620, 540, 2100*eo(m, i*4, 34+i*4, 2), 26-6*i, ('#ffffff', '#9fd4ff', '#5a7af0')[i], 1-seg(m, i*4, 34+i*4), sq=.6) for i in range(3)]; pburst(f, 620, 520, m/60, 110, 1500, 8, 34); shards(f, 64, 9, GLASS_B, 1, 700, 540, push=eo(m, 0, 79, 2.6), t=m/50)
        if inkcut(f, m, 0, 5, 4, .14): return
    f.post.update(impact=0, shock=shk(n, (84,), 640, 530, 48, 26, 2200), ca=1+9*hitk(n, (80,), 18), zoomblur=.12*hitk(n, (80,), 22), flash=.9*hitk(n, (80,), 8)+ei(n, 146, 159, 2))
@shot(80, 4, [(0, 'clang', 1.), (0, 'boom', .8), (40, 'crack', 1.), (60, 'crack', 1.), (80, 'shatter', 1.), (118, 'suck', 1.), (120, 'silence', 1.)])
def s17(f):
    """he catches the blade. it breaks."""
    n = f.n
    if n < 80:
        cam = Cam(lerp(560, 520, f.p), 560, 1.75+.004*n, -.04, *shake(f, 30*hitk(n, (0, 40, 60), 14)+3)); bokeh(f, 0, 0, 1.4, red=1); fire(f, np.maximum(mrad(400, 420, 1300, .8), .3), size=820); enter(f, cam); demon(f, Pose(wind=1.8, head=.05), hand=False, eyes=1.4); ronin(f, Pose(dx=-318, dy=-50, arm=.5, wind=1), hat=False)
        o = Pose(hand=-.62, gx=150, gy=40, gz=1.2, curl=1.1+.15*ss(n, 30, 80)); mesh(f, 'dhand', lambda p: _curl(p, o.curl, f.t2), None, 1., aff((165., 440.), o.hand, o.gz, (o.gx, o.gy))); leave(f)
        X, Y = W/2+(560-cam.x)*K*cam.z+cam.sx, H/2+(612-cam.y)*K*cam.z+cam.sy
        for k, h in enumerate((40, 60)):
            if n >= h: [bolt(f, X, Y, X+cos(a)*(150+190*k)*eo(n, h, h+6), Y+sin(a)*(150+190*k)*eo(n, h, h+6), k*5+j, '#fff2ea', '#ffffff', 4, 18, 1) for j, a in enumerate((.3, 3.45, -.6))]
        if n < 14: burst(f, X, Y, 460, n/12); sparks(f, X, Y, n/20, 40, 1200, 1)
        embers(f, 50, 2)
    elif n < 120:
        m = n-80; gradbg(f, ['#ffffff', '#ff4a4a', '#3a0612'], 760, 600); radial_lines(f, 760, 600, 420, 110, '#ffffff', .7); cam = Cam(1000, 480, 1.3+.004*m, .06, *shake(f, 40*hitk(m, (0,), 24))); duo(f, cam, None, Pose(wind=3.5, dx=120*eo(m, 0, 30), r=.13*eo(m, 0, 30), head=.10*eo(m, 0, 20), arm=.2), rk=dict(eye=.4, blade=.14))
        shards(f, 90, 4, GLASS_B, 1, 760, 620, 1700, push=eo(m, 0, 40, 2.6), t=m/34); burst(f, 760, 620, 760, m/14)
    else: f.solid('#000000'); m = n-120; [petal1(f, hr(500, 1400, i), hr(200, 700, i, 1)+m*3, 26, i+m*.03, m*.1+i, .9*ss(m, 0, 10)*(1-ss(m, 26, 40)), '#c02040', '#5a0a1c') for i in range(7)]
    f.post.update(impact=imp(n, (0,), extra=(80,)) if n < 120 else 0, icol=('#0a0208', '#ff2036'), ca=(1+7*hitk(n, (0, 40, 60, 80), 10)) if n < 120 else 0, zoomblur=.09*hitk(n, (80,), 18), flash=.8*hitk(n, (80,), 6), vig=.35)
def _curl(p, c, t):
    fg = wt(p[:, 1], 545, 780); q = p.copy(); q[:, 0] = 225+(p[:, 0]-225)*(1-.42*c*fg); q[:, 1] = p[:, 1]-(p[:, 1]-560)*.30*c*fg; q[:, 0] += 1.5*np.sin(t*20+p[:, 0]*.05)*fg; return q
