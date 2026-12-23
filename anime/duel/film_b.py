from film_a import *
NIGHT = tintf((.42, .48, .80)); GOLD = ('#3a1206', '#d8741a', '#ffc04a', '#fff2c8')
# =============================================================== ACT THREE - the fall, the memory, the blade of petals
@shot(84, 6, [(0, 'wind', 1.), (120, 'wind', .8), (236, 'splash_mute', .9)])
def s18(f):
    """falling, in silence"""
    n = f.n
    if n < 110:
        q = n/110; cam = mooncam(960, 430-60*q, 3.6-.4*q, -.06+.1*q); scene(f, cam, red=1, skip=('mid', 'near'), lamps=0, drift=10); x, y, r = moonpos(cam); fighter(f, x+20-60*q, y-130+430*q*q+60*q, 1.45-.35*q, FALL, 'r', (60, 420), True, r=-.5-1.0*q, glow=.5, front=False, blade=.2, trail=False); petals(f, 60, 4, (30, -330), 22, up=True)
    else:
        q = (n-110)/130; f.solid('#03030c'); f.soft(1500, -100, 1500, '#5a1022', .5); duo(f, Cam(1185, 400, 2.25+.25*q, .35+.5*q), None, Pose(wind=2.6, head=-.10), rk=dict(cf=tintf((.55, .52, .80)), blade=.2)); petals(f, 40, 6, (60, -640), 30, up=True); petals(f, 8, 8, (120, -1300), 80, up=True); f.solid('#03030c', .75*ss(q, .55, 1))
    f.post.update(ca=1, fade=ss(n, 218, 239), vig=.6, sat=.8); bars(f, ss(n, 0, 20))
HB = [60, 75, 140, 155, 220, 235, 300, 308]
@shot(90, 8, [(h, 'heart', 1.) for h in HB]+[(0, 'drone', .7), (150, 'drone', .7)])
def s19(f):
    """heartbeats"""
    n = f.n; k = hitk(n, HB, 13); f.solid('#020208')
    if n < 60: f.soft(960, 540, 300+30*sin(f.t*4), '#5a0a1c', .35)
    elif n < 140: duo(f, Cam(1185, 318, 2.7+.10*k+.002*n, .10), None, Pose(wind=.5, head=-.13), rk=dict(cf=tintf((.42+.3*k, .30, .46)), arm=False))
    elif n < 220: q = (n-140)/80; duo(f, Cam(300, 560, 1.75+.10*k+.3*q, -.06), Pose(wind=1.4, hand=-.1, curl=-.2+.9*q, gz=1+.25*q), None, dk=dict(cf=tintf((.62+.3*k, .34, .42)), eyes=0)); f.soft(300, 0, 900, '#ff1020', .16+.2*k)
    else: q = (n-220)/100; panel(f, 'E_d', eyecam('E_d', 1.06+.08*q+.05*k, 6, 10, .03)); f.solid('#020208', .35*(1-k)); f.soft(1000, 420, 700, '#ff1020', .3+.35*k)
    if 40 <= n < 220: [ring(f, 960, 540, 1500*eo(n, h, h+30, 2), 10, '#ff2a3c', .7*(1-seg(n, h, h+30)), sq=.62) for h in HB if h <= n < h+30]
    petals(f, 16, 9, (20, -60), 22, a=.8, dark=False); f.post.update(ca=4*k, zoomblur=.05*k, vig=.7, fade=max(1-ss(n, 0, 30), ss(n, 306, 319))); bars(f); cap(f, 'Is that all? One man. One sword.', 146, 214); cap(f, 'Then the last lantern is mine.', 226, 298)
@shot(98, 8, [(0, 'warm', 1.), (100, 'warm', .8), (200, 'bell', .8)]+[(40+i*22, 'light', .7) for i in range(6)])
def s20(f):
    """she used to light them, one by one"""
    n = f.n
    if n < 170:
        q = n/170; cam = Cam(lerp(620, 1010, eio(q, 0, 1, 2)), 640, 1.55); scene(f, cam, tint='#ffd0a0', lamps=[ss(n, 40+i*22, 52+i*22) for i in (3, 2, 1, 0, 4, 5, 5, 0, 0)], moonc='#ffe2a0', drift=8)
        for i, j in enumerate((3, 2, 1, 0, 4)):
            lx, ly, lr, d = LAMPS[j]; h = 40+i*22
            if n >= h: enter(f, cam, d); f.soft(lx, ly, lr*9*eo(n, h, h+14), '#ffb050', .30+.5*(1-seg(n, h, h+20))); leave(f)
        embers(f, 26, 4, '#ffc870', -60, 30, .8)
    else:
        q = (n-170)/150; bokeh(f, -60*q, 0, 1.35, '#ffc890'); f.soft(300, 200, 1300, '#ffb050', .30); duo(f, Cam(1200, lerp(340, 325, q), 1.75+.25*q, 0), None, Pose(wind=1.2, head=lerp(-.06, .03, eio(q))), rk=dict(cf=tintf((1.12, .95, .78)))); x, y = lerp(-80, 760, eio(q, 0, .8, 2)), lerp(120, 560, q)+40*sin(q*9); petal1(f, x, y, 60, q*6, f.t*3)
    petals(f, 44, 5, (-90, 60), 20, c='#ffb0b8', cs='#d06a78'); f.post.update(fade=1-ss(n, 0, 24), flash=ss(n, 296, 319), fcol='#fff4dc', vig=.35); bars(f); cap(f, 'You lit every one of these. By hand. Every night.', 36, 160); cap(f, '“If they all go out,” you told me, “then you be the light.”', 178, 300)
@shot(106, 6, [(0, 'swirl', .8), (100, 'swirl', 1.), (160, 'grab', 1.), (160, 'bell', .8), (200, 'riser', .7)])
def s21(f):
    """petals answer. his hand closes on the hilt"""
    n = f.n; q = seg(n, 0, 160); cam = Cam(1400, lerp(770, 790, q), lerp(1.9, 2.3, q), .03, *shake(f, 14*hitk(n, (160,), 16))); f.solid('#04061a'); f.soft(960, 640, 1300, '#2c46c8', .35*q); duo(f, cam, None, Pose(wind=1+1.6*q, arm=-.06*eo(n, 160, 168)), rk=dict(cf=tintf(mix((.35, .38, .7), (.8, .85, 1.1), q)), hat=False, blade=.14))
    for i in range(130): u = (h1(i)+f.t*.55) % 1; a = hr(0, TAU, i, 1)+u*3.2; rr = 1500*(1-u)**1.3; petal1(f, 690+cos(a)*rr, 720+sin(a)*rr*.6, 40*(1-.4*u), a+u*8, f.t*7+i, ss(u, 0, .15)*ss(n, 0, 70))
    if n >= 160: [ring(f, 760, 690, 1700*eo(n, 160+4*i, 190+4*i, 2), 16-4*i, ('#ffffff', '#9fd4ff')[i], 1-seg(n, 160+4*i, 190+4*i), sq=.6) for i in range(2)]; fire(f, mrad(700, 740, 900*eo(n, 160, 230), .8), cols=BLUE, vel=(-60, -520))
    f.post.update(flash=(1-seg(n, 0, 16))+ei(n, 226, 239, 2), fcol='#fff4dc' if n < 30 else '#ffffff', ca=5*hitk(n, (160,), 12), impact=imp(n, (160,)), icol=('#060820', '#dff0ff')); bars(f, 1-ss(n, 160, 170)); cap(f, 'There is still one lantern left.', 40, 140)
R4 = (0, 40, 80, 120)
@shot(112, 6, [(h, 'impact', 1.) for h in R4]+[(0, 'choir', 1.), (0, 'boom', 1.), (200, 'riser', .8)])
def s22(f):
    """he stands back up"""
    n = f.n
    if n < 40: gradbg(f, ['#dff0ff', '#3a5ad8', '#070a28'], 960, 700); fire(f, mbottom(300, 700), cols=BLUE, vel=(0, -700)); duo(f, Cam(1150, 420, 1.35+.003*n, 0, *shake(f, 24*hitk(n, (0,), 12)+4)), None, Pose(wind=3), rk=dict(cf=tintf((.26, .30, .62)), blade=.14)); radial_lines(f, 900, 560, 560, 90, '#ffffff', .6)
    elif n < 80: panel(f, 'E_r', eyecam('E_r', .92+.003*(n-40), 0, 0, -.03)); m = n-40; lens(f, 960+(1142-1205)*K*6.9, 540+(297-315)*K*6.9, 1.1*(1-seg(m, 4, 40)*.6)); f.soft(900, 400, 1200, '#3a6aff', .25); petals(f, 14, 5, (900, -300), 60)
    elif n < 120: m = n-80; duo_bg = gradbg(f, ['#bfe0ff', '#2a4ac8', '#070a28'], 1000, 560); fire(f, np.maximum(mside(500, 500), mside(1400, 500, -1)), cols=BLUE, vel=(0, -760)); duo(f, Cam(1190, 330, 2.3-.01*m, .04, *shake(f, 22*hitk(m, (0,), 12)+4)), None, Pose(wind=3.2, head=.05), rk=dict(eye=1.8, arm=False)); radial_lines(f, 900, 440, 560, 90, '#ffffff', .5)
    else:
        m = n-120; cam = Cam(1020, 480, 1.18-.0006*m, 0, *shake(f, 34*hitk(m, (0,), 24)+3)); scene(f, cam, red=1-ss(m, 0, 40), lampred=1-ss(m, 0, 40)); tear(f, ei(m, 0, 78, 1.3)*.98+.02 if m < 78 else 1, -2.75); fire(f, np.maximum(mrad(1320, 620, 1050, .8), mbottom(700, 420)), cols=BLUE, vel=(-40, -640), size=720); duo(f, cam, None, Pose(wind=3), rk=dict(eye=1.2, blade=.14)); kanji(f, '月', 480, 440, 560, (m-4)/110, back='#2434a8'); petals(f, 60, 7, (60, -420), 24, up=True); shards(f, 44, 7, GLASS_B, 1, up=.8); ring(f, 1300, 700, 2000*eo(m, 0, 34, 2), 22, '#dff0ff', 1-seg(m, 0, 34), sq=.4)
    f.post.update(shock=shk(n, (120,), 1300, 640, 70, 26)); 
    if inkcut(f, n, 120, 7, 4, .10): return
    f.post.update(impact=imp(n, R4[:3]), icol=('#060820', '#ffffff'), ca=1+6*hitk(n, R4, 10), zoomblur=.09*hitk(n, R4, 9), flash=.6*hitk(n, R4, 4)+ei(n, 230, 239, 2)*.7)
@shot(118, 3, [(12+i*8, 'tick', 1.) for i in range(8)]+[(80, 'impact', 1.), (80, 'shing', 1.), (0, 'swirl', .9)])
def s23(f):
    """the blade, forged again out of petals"""
    n = f.n; st = sum(eo(n, 12+i*8, 16+i*8) for i in range(8))/8; b = lerp(.14, 1, st); cam = Cam(lerp(1230, 1000, eio(st)), 690, 1.45, .06, *shake(f, 5+24*hitk(n, (80,), 16))); cosmos(f, 'b', 1.15+.1*f.p, dx=-60*f.p, r=.04); fire(f, mbottom(820, 500), cols=BLUE, vel=(-160, -420), size=700); o = Pose(wind=2.4, arm=.22+.02*sin(f.t*2)); duo(f, cam, None, o, rk=dict(blade=min(b, .999) if n < 80 else 1, bladeglow=1)); ex, ey = bladept(f, o, cam, b)
    for i in range(110): u = (h1(i)+f.t*1.3) % 1; a = hr(0, TAU, i, 1)+u*3; rr = 1100*(1-u)**1.4; petal1(f, ex+cos(a)*rr, ey+sin(a)*rr*.7, 34*(1-.6*u), a+u*8, f.t*8+i, ss(u, 0, .15)*(1-ss(n, 78, 86)))
    k = hitk(n, [12+i*8 for i in range(8)], 7); f.soft(ex, ey, 260+260*k, '#cfe8ff', .9*(1-ss(n, 80, 96))); sparks(f, ex, ey, ((n-12) % 8)/8, 18, 900, n//8, '#cfe8ff', dirn=-1.2, spread=1.4) if 12 <= n < 78 else None
    if n >= 80: q = seg(n, 80, 112); lens(f, *bladept(f, o, cam, eo(q, 0, 1, 2)), 1.3*(1-q)); pburst(f, 700, 620, (n-80)/44, 90, 1400, 4, 34)
    f.post.update(impact=imp(n, (80,)), icol=('#060820', '#ffffff'), ca=1+7*hitk(n, (80,), 12), flash=.8*hitk(n, (80,), 7))
G3 = (40, 80, 120)
def giant(f, cam, z=2.1, y=0., red=1, eyes=1.6, a=1., hand=0., back=True, wind=2.4, sky=None, **k):      # the demon grown to the sky, standing behind the pagoda
    scene(f, cam, red=red, lampred=red, skip=('far', 'mid', 'near'), lamps=0) if not sky else cosmos(f, sky, 1.1, dx=-10*f.t); x_ = 90*sin(f.t*.7); enter(f, Cam(cam.x, cam.y, cam.z, cam.r, cam.sx, cam.sy), .4); demon(f, Pose(z=z, dx=356-105*z+x_*.2, dy=-490+570*z+y, wind=wind, hand=hand, curl=-.1-.2*hand, head=.03*sin(f.t)), cf=tintf((.95, .62, .70)), eyes=eyes, a=a, **k); leave(f)
def front(f, cam, red=1, sk=('far',)):      # set pieces in front of the giant
    q = (.98, .36, .84) if red else (.80, .84, 1.14)
    for n in ('far', 'mid', 'near'):
        if n not in sk: layer(f, cam, n, tintf(q, sat=.75 if red else 1.))
@shot(121, 5, [(h, 'boom', 1.) for h in G3]+[(40, 'shriek', .8), (0, 'riser', .7), (160, 'riser', 1.)])
def s24(f):
    """the demon stops pretending to be a man"""
    n = f.n; g = ss(n, 0, 130); cam = Cam(836, lerp(560, 430, g), lerp(1.3, 1.0, g), .02*sin(f.t), *shake(f, 5+34*hitk(n, G3, 18))); z = 1.0+.30*eo(n, 40, 50)+.35*eo(n, 80, 90)+.40*eo(n, 120, 130); scene(f, cam, red=1, skip=('far', 'mid', 'near'), lamps=0, drift=50); tear(f, ss(n, 82, 150), -1.9, 'r', 4); vortex(f, 960, 330, 1700*ss(n, 0, 90), .6, RED, 1-ss(n, 90, 140)); orb(f, 1330, 250, 230*eo(n, 80, 130), RED, void=True); fire(f, np.maximum(mrad(900, 700, 700+500*g, .7), mbottom(900-380*g, 400)), size=700, vel=(0, -420), a=.8, glow=.25); enter(f, cam, .4); demon(f, Pose(z=z, dx=356-105*z, dy=-500+570*z, wind=2.8, hand=.05*sin(f.t*2), head=.03*sin(f.t*3)), cf=tintf((.95, .62, .70)), eyes=1.5+hitk(n, G3, 24)); leave(f)
    for i in range(9): tendril(f, 120+i*210, 1000, -pi/2+hr(-.5, .5, i), 1300, ((n-20-i*5) % 100)/100 if n > 20+i*5 else 0, 74, 2.1, i+n//100*9)
    front(f, cam, sk=()); fire(f, mbottom(900, 260), size=640, vel=(80, -360)); embers(f, 90, 5, v=-520); shards(f, 60, 3, STONE, ss(n, 30, 60), up=1.2)
    for h in G3:
        if n >= h: ring(f, 960, 520, 2200*eo(n, h, h+30, 2), 13, '#ff2a44', 1-seg(n, h, h+30), sq=.6)
        if h <= n < h+8: bolt(f, hr(200, 900, h), -20, hr(300, 1000, h, 2), 760, h, w=12); bolt(f, hr(1100, 1800, h), -20, hr(1000, 1700, h, 2), 700, h+3, w=10)
    f.post.update(shock=shk(n, G3, 960, 480, 56, 20), impact=imp(n, G3), icol=('#0a0208', '#ff2036'), ca=2+7*hitk(n, G3, 14), zoomblur=.07*hitk(n, G3, 14), flash=ei(n, 190, 199, 2)+.6*(1-seg(n, 0, 6))); bars(f, 1-ss(n, 0, 30))
CH = [30, 60, 90, 110, 130, 150]+list(range(160, 221, 10))+[240, 280]
# =============================================================== ACT FOUR - the last bell
@shot(126, 8, [(h, 'clang' if i % 2 else 'pop', .8) for i, h in enumerate(CH)]+[(h, 'boom', .9) for h in (150, 240, 280)]+[(0, 'whoosh', 1.)])
def s25(f):
    """two comets over the shrine; then two suns become one"""
    n = f.n
    if n >= 240:
        m = n-240; q = ei(m, 0, 40, 2); cam = Cam(836, 470, 1.06+.05*seg(m, 0, 80), .03, *shake(f, 4+18*q*(m < 40)+50*hitk(m, (40,), 26))); scene(f, cam, red=.5, lampred=1, skip=('near',)); vortex(f, 960, 200, 1500, .35, VIO, .55); sp = 640*(1-q)
        if m < 40: orb(f, 960-sp, 540+40*(1-q), 230+30*q, RED); orb(f, 960+sp, 540-40*(1-q), 230+30*q, BLUE, seed=1); bolt(f, 960-sp+200, 560, 960+sp-200, 520, n//2, '#c080ff', w=10, amp=60); orbarcs(f, 960-sp, 560, 240, 1, '#ff5aa0', 4); orbarcs(f, 960+sp, 520, 240, 2, '#7ad8ff', 4); shards(f, 50, 5, GLASS_V, 1, up=.6)
        else: R_ = lerp(250, 420, eo(m, 40, 60))*(1+.02*sin(n*1.7))+900*ei(m, 66, 80, 2); orb(f, 960, 540, R_, VIO); orbarcs(f, 960, 540, R_, 3, '#e0a0ff', 9); shards(f, 90, 6, GLASS_V, 1, push=eo(m, 40, 80, 2), t=m/30); ring(f, 960, 540, 2000*eo(m, 40, 66, 2), 30, '#e8c8ff', 1-seg(m, 40, 66), sq=.4); f.soft(960, 540, 1600, '#a040ff', .4)
        if inkcut(f, m, 40, 2, 4): return
        f.post.update(shock=shk(m, (44,), k=60, d=26), ca=2+8*hitk(m, (0, 40), 12), zoomblur=.10*hitk(m, (44,), 14), flash=.6*hitk(m, (0,), 4)+ei(m, 68, 79, 2)); return
    n = f.n; i = max([k for k, h in enumerate(CH) if n >= h]+[-1]); h0 = CH[i] if i >= 0 else 0; h2 = CH[i+1] if i+1 < len(CH) else 330; u = (n-h0)/(h2-h0); s_ = 1 if i % 2 else -1; hk = hitk(n, CH, 9)
    P_ = lambda k: (960+hr(-420, 420, k, 5), 470+hr(-190, 170, k, 6)); a, b = P_(i), P_(i+1); mx, my = lerp(a[0], b[0], ss(u)), lerp(a[1], b[1], ss(u)); sp = sin(pi*u)*lerp(190, 470, clamp((h2-h0)/40)); an = hr(0, TAU, i)+u*1.6*s_
    cam = Cam(836+(mx-960)*.25, 330+(my-470)*.25, 1.35+.10*sin(n*.03)+.06*hk, .12*sin(n*.021), *shake(f, 5+30*hk)); scene(f, cam, red=.5+.5*sin(f.t), lampred=1, skip=('near',), drift=60); fire(f, mbottom(960, 300), size=700, vel=(0, -300))
    px, py = cos(an)*sp, sin(an)*sp*.55; e = .02; an2 = an+.10*s_; sp2 = sin(pi*min(1, u+e*3))*lerp(190, 470, clamp((h2-h0)/40)); vx, vy = cos(an2)*sp2-px+(b[0]-a[0])*.02, sin(an2)*sp2*.55-py+(b[1]-a[1])*.02; sc = 1.35+.35*(sp/640)
    fighter(f, mx+px, my+py, sc, CLAW1 if u < .3 else CLAW0, 'd', (vx*50, vy*50), px > 0, r=.12*s_*sin(u*3)); fighter(f, mx-px, my-py, sc, CUT1 if u < .3 else CUT0, 'r', (-vx*50, -vy*50), px > 0, r=-.12*s_*sin(u*3))
    for k in range(max(0, i-1), i+1):
        m = n-CH[k]; x, y = P_(k); burst(f, x, y, 480, m/11, seed=k); moonslash(f, x, y, 400, -2.6+k, .6+k, (m+3)/24, 110, seed=k, sq=.8, pet=14); claws(f, x, y, 340, .5+k, 3.2+k, (m+1)/22, 42, 3, 56); sparks(f, x, y, m/24, 46, 1600, k); ring(f, x, y, 1500*eo(m, 0, 20, 2), 14, '#ffffff', 1-seg(m, 0, 20), sq=.7, rot_=k)
    streaks(f, '#ffd8e0', .35, s_, 26); petals(f, 34, 3, (-700*s_, 80), 24); f.post.update(shock=shk(n, CH, *P_(max(i, 0)), 34, 12), impact=imp(n, [30, 90, 150, 200]), icol=('#0a0208', '#ffffff'), ca=2+7*hk, zoomblur=.05*hk, flash=.45*hitk(n, CH, 3)+ei(n, 310, 319, 2))
SX = [10, 30, 40, 60, 80, 90, 100, 120, 130, 140, 160, 170, 180, 190, 200]
@shot(134, 6, [(h, 'slash', .8) for h in SX]+[(h, 'clang', .7) for h in SX[::2]]+[(h, 'impact', .8) for h in (10, 80, 120, 160, 200)]+[(204, 'riser', 1.)])
def s26(f):
    """no more words"""
    n = f.n; i = max([k for k, h in enumerate(SX) if n >= h]+[-1]); m = n-(SX[i] if i >= 0 else -4)
    k = i % 6
    if i < 0 or k == 0: cut_clash(f, m, i+3, 1.05)
    elif k == 1: cut_ronin(f, m, i)
    elif k == 2: cut_demon(f, m, i)
    elif k == 3: cut_air(f, m, i)
    elif k == 4: cut_ronin(f, m, i, True, 1.15)
    else:
        if i % 4 == 1: panel(f, 'E_d', eyecam('E_d', 1.0+.02*m, 6, 6, .04)); claws(f, 1000, 420, 460, -2.4, .6, (m+3)/16, 70, 3, 110); f.soft(1000, 400, 800, '#ff1020', .3)
        else: panel(f, 'E_r', eyecam('E_r', 1.0+.02*m, 0, 0, -.04)); moonslash(f, 1000, 640, 620, -2.8, .4, (m+3)/16, 150)
    if 100 <= n < 120: spliteyes(f, 1, 1, .02*m/4)
    petals(f, 26, 7, (-900, 200), 36); f.post.update(shock=shk(n, SX, k=26, d=9), impact=imp(n, SX[::4]), icol=('#0a0208', '#ffffff') if i % 2 else ('#0a0208', '#ff2036'), ca=2+7*hitk(n, SX, 9), zoomblur=.08*hitk(n, SX, 8), flash=.4*hitk(n, SX, 3)+ei(n, 230, 239, 2))
@shot(140, 4, [(0, 'charge', 1.), (0, 'swirl', 1.), (100, 'impact', 1.), (100, 'cut', 1.), (100, 'boom', 1.)])
def s27(f):
    """straight through the fire"""
    n = f.n
    if n < 100:
        q = n/100; f.solid('#0a0208'); tunnel(f, 960, 500, 2.2+2*q, hole=130+20*q, gain=.95); f.soft(960, 500, 420+500*q, '#9fd4ff', .5*q); fighter(f, 960+60*sin(n*.11), 560+34*sin(n*.17), 2.1-.9*ei(q), CUT0, 'r', (-500*(1-q)-120, -90), True, r=.10*sin(n*.11)); radial_lines(f, 960, 500, 300+200*(1-q), 110, '#ffffff', .5)
        for i in range(40): u = (h1(i)+f.t*1.7) % 1; a = hr(0, TAU, i, 1); rr = 100+1500*u**2; petal1(f, 960+cos(a)*rr, 500+sin(a)*rr*.7, 10+50*u, a, f.t*9+i, ss(u, 0, .1))
    else:
        m = n-100; cam = Cam(836, 420, 1.35-.10*eo(m, 0, 40), -.05, *shake(f, 40*hitk(m, (0,), 26)+4)); giant(f, cam, 2.0, eyes=1.4, hand=.35*eo(m, 0, 16)); front(f, cam, sk=('near',)); fire(f, clip01(mrad(960, 540, 1600, .5)-mrad(960, 500, 300+1300*eo(m, 0, 24), .3)), size=760); fighter(f, lerp(1060, 860, eo(m, 0, 60)), lerp(640, 330, eo(m, 0, 60)), 1.35, CUT0, 'r', (-160, -420), True, r=.25); moonslash(f, 900, 640, 520, .6, -2.6, (m+3)/40, 150); burst(f, 1000, 600, 900, m/14); pburst(f, 1000, 600, m/54, 90, 1500, 4, 34); shards(f, 60, 4, STONE, 1, 1000, 600, push=eo(m, 0, 59, 2), t=m/40)
        if inkcut(f, m, 0, 9, 4, .5): return
    f.post.update(impact=imp(n, (0,)), icol=('#0a0208', '#ffffff'), shock=shk(n, (104,), 1000, 600, 70, 24), ca=3+7*hitk(n, (100,), 14), zoomblur=(.05 if n < 100 else 0)+.10*hitk(n, (100,), 16), flash=.8*hitk(n, (100,), 7))
@shot(144, 6, [(0, 'choir', 1.), (0, 'charge', .8), (80, 'charge', 1.), (160, 'cut', 1.), (160, 'impact', 1.), (160, 'boom', 1.), (160, 'bellbig', 1.)])
def s28(f):
    """the moon's own edge"""
    n = f.n
    if n < 160:
        q = n/160; cam = mooncam(960, lerp(300, 500, q), lerp(1.8, 4.2, eio(q)), 0, *shake(f, 3+16*q)); rd = 1-ss(n, 20, 110); scene(f, cam, red=rd, skip=('near',) if q < .5 else ('mid', 'near'), lamps=0, drift=30); tear(f, ss(n, 6, 96), -1.2, 'b', 3); x, y, r = moonpos(cam); orb(f, x, y, r*(.55+.6*q), BLUE, ss(n, 60, 100)) if n > 60 else None
        for i in range(4): a0 = f.t*(1.6+i*.3)*(1 if i % 2 else -1)+i*1.6; moonslash(f, x, y, r*(1.25+.28*i), a0, a0+2.6+q, .30, 34+20*q, pet=0, k=.6*q) if q > i*.15 else None
        f.soft(x, y, r*4.5*q, '#bfe0ff', .55*q); fighter(f, x+10, y+30+20*sin(f.t*2), 1.25+.35*q, CUT0, 'r', (20, -300), True, glow=.6)
        for i in range(90): u = (h1(i)+f.t*(.4+.7*q)) % 1; a = hr(0, TAU, i, 1)+u*2.6; rr = 1500*(1-u)**1.2; petal1(f, x+cos(a)*rr, y+sin(a)*rr*.7, 30*(1-.4*u), a+u*8, f.t*8+i, ss(u, 0, .15))
        if n > 118: f.solid('#ffffff', .5*ei(n, 118, 160, 2))
    else:
        m = n-160; cam = Cam(836, 440, 1.12, .03, *shake(f, 56*hitk(m, (0,), 50)+4)); giant(f, cam, 2.0, red=0, eyes=1.3*(1-seg(m, 10, 50)), hand=.3, sky='b'); front(f, cam, red=0, sk=('near',)); moonslash(f, 1500, 540, 1250, -2.55, -3.9 if False else -4.0, (m+6)/110, 420, k=1.2, pet=90); slash(f, 1540, 540, 1250, -2.45, -3.9, (m+3)/90, w=120, c='#ffffff', core='#ffffff', back='#6ab0ff'); fighter(f, lerp(1300, 420, eo(m, 0, 30)), lerp(260, 800, eo(m, 0, 30)), 1.2, CUT1, 'r', (-700, 420), True, r=-.3); burst(f, 700, 520, 1100, m/16); shards(f, 90, 8, GLASS_B, 1, 800, 520, push=eo(m, 0, 79, 2.4), t=m/50)
        if inkcut(f, m, 0, 4, 6, -.5): return
        for i in range(3): ring(f, 760, 520, 2600*eo(m, i*5, 44+i*5, 2), 30-8*i, ('#ffffff', '#9fd4ff', '#5a7af0')[i], 1-seg(m, i*5, 44+i*5), sq=.55)
    f.post.update(impact=0, shock=shk(n, (166,), 760, 520, 60, 30, 2300), ca=1+10*hitk(n, (160,), 24), zoomblur=.12*hitk(n, (160,), 26), flash=hitk(n, (160,), 10)+ei(n, 232, 239, 2))
@shot(150, 4, [(0, 'silence', 1.), (24, 'cut', .8), (80, 'crack', 1.), (100, 'shatter', 1.), (100, 'boom', 1.)])
def s29(f):
    """a line across the world"""
    n = f.n
    def pic():
        cam = Cam(836, 470, 1.06); scene(f, cam, red=1, lampred=1); rfire(f, .8, t=1.); duo(f, cam, Pose(wind=2, dx=-20), Pose(wind=2, dx=20), dict(eyes=1.4*(1-ss(n, 60, 90)), t=2.), dict(t=2.))
    if n < 24: f.solid('#000000')
    elif n < 34: f.solid('#000000'); p = eo(n, 24, 28); y0, y1 = 940, 170; f.em(taper([(lerp(-40, 1960, u*p), lerp(y0, y1, u*p)) for u in np.linspace(0, 1, 12)], [7*sin(pi*(.1+.8*u)) for u in np.linspace(0, 1, 12)]), '#ffffff', 1, gk=2)
    elif n < 100:
        o = 46*eo(n, 80, 88)+4*ss(n, 34, 79); ang = math.atan2(170-940, 2000); ux, uy = cos(ang), sin(ang)
        for sd in (1, -1):
            pth = poly([(-400, 940+400*.385), (2400, 170-440*.385), (2400, -900 if sd > 0 else 2000), (-400, -900 if sd > 0 else 2000)])
            for c in (f.c, f.g): c.save(); c.translate(ux*o*sd, uy*o*sd); c.clipPath(pth, True)
            pic(); [c.restore() for c in (f.c, f.g)]
        f.em(poly([(-40, 953), (1960, 183)], False), '#ffffff', 1-.6*ss(n, 34, 79)*(n < 80), 3+4*hitk(n, (80,), 10), gw=10)
        f.post.update(sat=.12+.0*n)
    else:
        m = n-100; cosmos(f, 'b', 1.3-.1*eo(m, 0, 59), dx=60, r=.05); f.soft(760, 500, 1500, '#8ac8ff', .5); burst(f, 760, 500, 1300, m/22)
        cam = Cam(836-300*0, 470, 1.1); enter(f, cam); dissolve(f, .08+.24*seg(m, 0, 60), lambda: demon(f, Pose(wind=3, dx=120, head=-.12, r=-.05), cf=tintf((.9, .55, .6)), eyes=.4)); leave(f)
        shards(f, 100, 9, GLASS_V, 1, 760, 500, 1700, push=eo(m, 0, 59, 2.4), t=m/40); pburst(f, 760, 520, m/80, 120, 1500, 9, 34); f.post.update(ca=2+7*hitk(m, (0,), 16), zoomblur=.08*hitk(m, (0,), 16), flash=.6*hitk(m, (0,), 8)+ei(n, 150, 159))
    if n < 100: f.post.update(ca=6*hitk(n, (24, 80), 8), vig=.4)
@shot(154, 2, [(0, 'boom', .8), (0, 'warm', 1.), (10, 'wind', 1.)])
def s30(f):
    """he goes out like the petals do"""
    n = f.n; cam = Cam(760, 440, 1.1+.0008*n); scene(f, cam, red=1-ss(n, 0, 50), lamps=.001, dim=.9); enter(f, cam); dissolve(f, .32+.62*seg(n, 0, 78)**1.2, lambda: demon(f, Pose(wind=2.4, dx=60, head=-.10+.05*n/80), cf=tintf((.80, .62, .72)), eyes=.5*(1-n/60) if n < 60 else 0)); leave(f)
    for i in range(190): u = clamp((n/80*1.7-h1(i, 3)*.9)); x, y = hr(120, 900, i), hr(120, 900, i, 1); petal1(f, x+u*hr(500, 1500, i, 4)+30*sin(f.t*3+i), y-u*hr(100, 800, i, 5), hr(16, 40, i, 2), i+u*7, f.t*7+i, ss(u, 0, .08)*(1-ss(u, .8, 1)))
    embers(f, 40, 3, v=-300, a=1-n/80); f.post.update(flash=1-seg(n, 0, 16), ca=1); bars(f, ss(n, 30, 70)); cap(f, 'How... warm.', 14, 76)
@shot(156, 7, [(50+i*20, 'lantern', .8) for i in range(8)]+[(50+i*20, 'light', .8) for i in range(8)]+[(0, 'warm', .8), (120, 'warm', .8), (0, 'air', .6)])
def s31(f):
    """the lanterns come back, gold"""
    n = f.n; o_ = (2, 1, 0, 3, 4, 5, 7, 6, 6); q = eio(f.p, 0, 1, 2); cam = Cam(lerp(900, 836, q), lerp(700, 540, q), lerp(1.7, 1.08, q)); scene(f, cam, lamps=[ss(n, 50+k*20, 60+k*20) for k in o_], dim=lerp(.55, 1., ss(n, 40, 210)), drift=10)
    for i, (lx, ly, lr, d) in enumerate(LAMPS):
        h = 50+o_[i]*20
        if n >= h: enter(f, cam, d); f.soft(lx, ly, lr*10, '#ffb050', .8*(1-seg(n, h, h+20))); leave(f)
    petals(f, 70, 5, (-110, 80), 21); embers(f, 26, 8, '#ffc870', -60, 24, .7*ss(n, 100, 200)); branches(f, f.t, 'rl', z=1.15, a=ss(n, 120, 200), dy=lerp(-120, 0, eo(n, 120, 220))); bars(f)
@shot(163, 8, [(0, 'air', .7), (120, 'tinybell', .9), (150, 'tinybell', .7), (260, 'tinybell', .8), (180, 'cloth', .5)])
def s32(f):
    """he listens"""
    n = f.n; q = f.p; bokeh(f, -40+80*q, 0, 1.3); f.soft(1700, 300, 1100, '#ffa040', .18); duo(f, Cam(lerp(1230, 1195, q), lerp(400, 345, eio(q)), lerp(1.45, 1.95, eio(q))), None, Pose(wind=1.1, head=lerp(.03, -.07, ss(n, 150, 230)), hy=3*ss(n, 150, 230)), rk=dict(cf=tintf((1.06, 1.0, .96)))); petals(f, 34, 6, (-120, 70), 26); x, y = lerp(1300, 640, eio(q, 0, .7, 2)), lerp(-60, 700, seg(q, 0, .8)); petal1(f, x, y+30*sin(q*20), 54, q*7, f.t*3); bars(f); cap(f, 'I kept them lit.', 130, 220); cap(f, 'Go on ahead. I will walk home slowly.', 232, 312)
@shot(171, 9, [(0, 'wind', .6), (160, 'bell', .9), (270, 'bell', .5)])
def s33(f):
    """the last image, and the title"""
    n = f.n; q = eio(f.p, 0, .7, 2); cam = Cam(lerp(1000, 836, q), lerp(500, 380, q), lerp(1.35, 1.0, q)); scene(f, cam, drift=9); duo(f, Cam(lerp(1100, 836, q), lerp(480, 440, q), lerp(1.35, 1.0, q)), None, Pose(wind=1.2, dx=60*q, dy=30*q, head=-.03)); petals(f, 60, 8, (-130, 75), 20); branches(f, f.t, 'l', z=1.35); k = ss(n, 150, 190)
    if k > 0:
        for i, ch in enumerate('月下ノ鬼'): a = ss(n, 152+i*10, 172+i*10); f.text(ch, 250+i*150, 560, 170 if ch != 'ノ' else 120, '#fff6ee', a, 'YujiBoku-Regular', .5, glow=.2)
        f.text('DEMON BENEATH THE MOON', 475, 650, 34, '#ffe6d8', ss(n, 196, 220), 'Cinzel%5Bwght%5D', .5, 7, glow=.3); f.text('終', 475, 790, 90, '#ff5a5a', ss(n, 236, 256), 'YujiBoku-Regular', .5, glow=.2)
    f.post.update(fade=ss(n, 322, 356)); bars(f)
