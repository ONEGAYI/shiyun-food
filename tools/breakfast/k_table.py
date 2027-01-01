"""韩式石锅拌饭和炒年糕。厘米制，锅口附近的饭肩和盘中酱面在 z = 0 附近。"""
from math import atan2, copysign, cos, hypot, pi, sin, tau

from beef_wok import _sheet
from chili_bowls import _Toppings
from glazed_meats import _loft
from kitchen import Kitchen
from rice_bowls import _Mound, _grain


def _sesame(k, top, spots, black=False):
    # 芝麻顺着食材的小斜面落下，剔掉被窄边架空的籽。
    rng = k.rng
    for x, y, spread, count in spots:
        for _ in range(count):
            a, b = rng.gauss(x, spread), rng.gauss(y, spread*.72)
            if hypot(a, b) > 6.8:
                continue
            angle = rng.uniform(0, tau)
            dx, dy = .13*cos(angle), .13*sin(angle)
            tilt = atan2(top(a-dx, b-dy)-top(a+dx, b+dy), .26)
            if abs(tilt) > .72:
                continue
            tone = "261811" if black and rng.random() < .75 else rng.choice(("ffdf8f", "fff2c0"))
            seed = k.ell("熟芝麻", (a, b, 0.), (rng.uniform(.14, .19), .087, .054), tone,
                         rot=(0., tilt, angle), seg=6, rings=3, rough=.36)
            top.settle(seed, .024, clearance=.15)


def _stone(k):
    # 石锅没有瓷碗的细高圈足。内外弧在厚圆唇上相接，锅底贴着八角木托。
    wall = [(0., -4.9), (5.34, -4.9), (5.84, -4.8), (6.49, -4.56),
            (7.23, -4.17), (7.89, -3.71), (8.27, -3.32), (8.63, -2.91),
            (8.87, -2.51), (9.04, -2.1), (9.19, -1.7), (9.29, -1.3),
            (9.36, -.9), (9.4, -.51), (9.42, -.14), (9.4, .22), (9.36, .51),
            (9.27, .68), (9.08, .76), (8.74, .78), (8.53, .74), (8.39, .63),
            (8.34, .46), (8.33, 0.), (8.21, -1.28), (7.9, -2.13),
            (7.31, -2.97), (6.46, -3.59), (5.18, -4.04), (0., -4.04)]

    def granite(x, y, z):
        fleck = .85*k.rng.random()**4+.09*sin(8*x-5*y+13*z)
        return k.mix("171619", "616265", fleck+.03*z)

    k.lathe("釉碗 · 黑石锅", wall, granite, seg=112, rough=.49)
    base = [(0., -5.55), (10.52, -5.55), (10.91, -5.38), (10.95, -5.08),
            (10.78, -4.9), (0., -4.9)]
    with k.place(rot=(0., 0., pi/8), scale=(.942, .894, 1.)):
        k.lathe("釉碗 · 隔热木托", base,
                lambda x, y, z: k.mix("31140b", "863e21", .53+.28*cos(3*x+y)+.45*(z+5.2)),
                seg=8, rough=.43, smooth=False)


class _BedRice(_Mound):
    sides, rings = 72, 18


def _rice(k, top):
    rng = k.rng
    with k.place((0., 0., -.38)):
        bed = _BedRice(k, rng, 7.42, .92, .07, .116, ("dabc91", "fffdf1"), depth=3.66/.8246)
    top.add(k.parts[-1])
    # 中央将被蛋和配菜盖住，饭粒留给贴锅的外圈。
    for i in range(198):
        t, a = rng.uniform(.71, .994), 2.4*i+rng.uniform(-.12, .12)
        p, _ = bed._site(t, a)
        axes = bed._grain_axes(t, a, hypot(*p[:2]))
        colors = ("c07731", "ffde90") if t > .96 and cos(3*a) > 0 else bed.colors
        with k.place((p[0], p[1], p[2]-.35), axes), k.place(
                rot=(0., 0., pi/2+rng.uniform(-1., 1.)), scale=(1.02, 1., 2.6)):
            _grain(k, rng, colors)
        top.add(k.parts[-1])


def _julienne(k, top, name):
    # 沿丝的长度取截面。豆芽是细弯的圆茎接饱满豆瓣；瓜条留皮，胡萝卜有刀棱。
    rng = k.rng
    phase, length = rng.random()*tau, rng.uniform(1.87, 2.34)
    sprout = name == "黄豆芽"
    squash = name == "西葫芦"
    if sprout:
        rings = [(-1, 0.), (-.94, .063), (-.73, .091), (-.49, .11), (-.22, .122),
                 (.1, .125), (.39, .131), (.67, .109), (.77, .12), (.82, .21),
                 (.89, .254), (.97, .223), (1, 0.)]
    else:
        width = rng.uniform(.285, .36) if squash else rng.uniform(.15, .204)
        rings = [(-1, 0.), (-1, width), (-.65, width), (-.28, width),
                 (.11, width), (.53, width), (.81, width), (1, width), (1, 0.)]

    def section(a, ring):
        t, radius = ring
        wave = sin(3.9*t+phase)
        power = 1. if sprout else .54
        q, h = (radius*copysign(abs(v)**power, v) for v in (cos(a), sin(a)))
        x = length*t+.15*q
        if sprout:
            y = q+.39*wave+.118*cos(6*t-phase)
            z = .13*cos(4*t+phase)+.88*h
            color = k.mix("c77b0a", "ffe667", .66+1.4*h) if t > .77 else k.mix(
                "dfbd72", "fffee6", .67+1.9*h+.13*wave)
        elif squash:
            y, z = q+.18*wave, .49*h+.17*q+.074*wave
            flesh = k.mix("8ca33a", "fff297", .63+1.2*h+.1*wave)
            color = k.mix(flesh, "165119", 5*(q-.11))
        else:
            y, z = q+.197*wave, .66*h+.27*q+.071*sin(4*t-phase)
            color = k.mix("c73304", "ff9a1a", .55+1.83*h+.19*wave)
        return (x, y, z), color

    sides = 7 if sprout else 8
    piece = _loft(k, name, sides, rings, section, .23)
    # 一截整体抬起，跨过邻丝也保持原粗细。两端各有一个焊合的中心点。
    lift = top.support(piece, flex=.38)
    for i in range(1, len(lift)-1, sides):
        lift[i:i+sides] = [max(lift[i:i+sides])]*sides
    lift[0], lift[-1] = lift[1], lift[-2]
    piece.verts = [(x, y, z+d) for (x, y, z), d in zip(piece.verts, lift)]
    top.add(piece)


def _greens_or_beef(k, top, greens):
    rng = k.rng
    phase = rng.uniform(0, tau)
    length = rng.uniform(1.43, 2.11) if greens else rng.uniform(1.02, 1.5)
    width = rng.uniform(.59, .86)

    def cut(t, q, side):
        crinkle = sin(8*t-4*q+phase)
        pinch = 1.-.42*t**4+.13*crinkle
        x, y = length*t, width*q*pinch+.19*cos(3*t+phase)
        if greens:
            vein = .11*(1.-abs(q))**4
            z = .17*sin(4*t+phase)+.24*q*q+.13*crinkle+side*(.09+vein/2)
            leaf = k.mix("052308", "469735", .48+.27*crinkle+.19*cos(11*q+t))
            tone = k.mix(leaf, "b2c74d", 4.2*vein*(1.-t))
        else:
            muscle = cos(12*t+5*q+phase)
            z = .113*sin(4*t+phase)+.101*crinkle+.047*muscle+side*(.20+.042*muscle)
            tone = k.mix("3a1206", "b55e32", .41+.31*crinkle+.26*muscle+.11*side)
            tone = k.mix(tone, "f6ba75", 1.2*max(0., muscle+crinkle-1.46))
        return x, y, z, tone

    p = _sheet(k, "菠菜" if greens else "烤牛肉",
               (-1., -.75, -.49, -.24, 0., .27, .56, .79, 1.),
               (-1., -.58, -.17, 0., .22, .67, 1.), cut, .23 if greens else .31)
    top.settle(p, 0., flex=.55)


def _toppings(k, top):
    # 每把菜顺着不同方向铺下，内外两层错开；牛肉块短，外层留出更多饭肩。
    rng = k.rng
    groups = (("西葫芦", 1.71, 8, -.51), ("胡萝卜丝", 2.98, 20, .39),
              ("菠菜", .44, 10, -.41), ("黄豆芽", -.75, 24, -.13),
              ("烤牛肉", -2.11, 12, .25))
    # 先隔几根落到饭上，再填空隙，避免沿锅口逐件相叠形成螺旋高坡。
    for start in (0, 2, 1, 3):
        for name, direction, n, turn in groups:
            for i in range(start, n, 4):
                a = direction+1.19*((i+.5)/n-.5)+rng.uniform(-.05, .05)
                radius = rng.uniform(4.87, 5.33) if i % 2 == 0 else rng.uniform(4.41, 5.01)
                angle = a+turn+rng.uniform(-.41, .41)
                if name == "烤牛肉":
                    radius += .72 if i % 2 == 0 else -.55
                    angle += rng.uniform(-1.42, 1.42)
                elif name == "黄豆芽":
                    angle += .34*sin(3.7*i)+(pi if i % 3 == 1 else 0.)
                elif name == "胡萝卜丝":
                    angle += .29*cos(1.5*i)
                with k.place((radius*cos(a), radius*sin(a), 0.), (0., 0., angle)):
                    if name in ("菠菜", "烤牛肉"):
                        _greens_or_beef(k, top, name == "菠菜")
                    else:
                        _julienne(k, top, name)


def _spread(k, top, paste):
    # 蛋白和辣酱都沿着下方的菜垂落。每个垂直柱的顶和底共用一份位移。
    def point(a, r, side):
        ripple = .072*cos(4*a)+.068*sin(3*a)+.046*cos(7*a+.8)+.043*sin(11*a)
        d = r*(1.+r*r*ripple+.028*r**5*sin(22*a))
        if paste:
            x = 1.59*d*cos(a)-1.92
            y = 1.52*d*sin(a)-2.98+.47*d*cos(a)
            z = side*(.49-.42*r*r+.079*r*sin(6*a+9*r))+.13*(y+2.98)
            color = k.mix("810401", "eb2007", .44+.61*z+.19*sin(6*x+3*y))
        else:
            x, y = 4.17*d*cos(a)-.11, 3.73*d*sin(a)+.12
            fringe = r**5*(.16*sin(9*a)+.098*cos(21*a))
            z = .104*y+fringe+side*(.33-.225*r*r+.044*sin(5*x+4*y))
            bubble = cos(7*x-5*y)*sin(7*y+4*x)
            z += .093*r**3*bubble
            white = k.mix("f3d798", "fffef4", .94+.35*bubble)
            color = k.mix(white, "983609", 10*(r-.922)+.39*bubble+.22*cos(13*a))
        return (x, y, z), color

    # 正反面同向采样，用相同的对角线剖四边形；焦边再薄也不会互相穿过。
    n = 31 if paste else 56
    points, colors, faces = [], {}, []
    for side in (0., 1.):
        for r in (0., .22, .45, .57, .68, .79, .88, .94, .98, 1.):
            start = len(points)
            for i in range(n):
                xyz, tone = point(i*tau/n, r, .5 if r == 1. else side)
                points.append(xyz)
                colors[xyz] = tone
                if r:
                    a, b = start+i, start+(i+1) % n
                    faces.append((a-n, a, b, b-n) if side else (a-n, b-n, b, a))
    p = k.mesh("韩式辣酱" if paste else "煎蛋白", points, faces, lambda *p: colors[p],
               rough=.149 if paste else .28)
    lifts = top.support(p, flex=.83 if paste else .69)
    shift = {}
    for (x, y, z), h in zip(p.verts, lifts):
        shift[x, y] = max(h, shift.get((x, y), -2.))
    if not paste:
        # 蛋黄下面的蛋白较厚，不随外围薄脆边一起下垂。
        center = max(h for (x, y), h in shift.items() if hypot(x, y-.12) < 1.96)
        for x, y in shift:
            shift[x, y] = max(shift[x, y], center-.56*max(0., hypot(x, y-.12)-1.91))
    p.verts = [(x, y, z+shift[x, y]) for x, y, z in p.verts]
    top.add(p)


def _sunny_egg(k, top):
    _spread(k, top, False)
    rings = [(0., 0.), (.75, 0.), (.96, .016), (1., .102), (.98, .34),
             (.91, .61), (.77, .88), (.56, 1.08), (.32, 1.185), (0., 1.23)]

    def yolk(a, ring):
        r, h = ring
        d = r*(1.+.029*sin(3*a))
        x, y = 1.84*d*cos(a)+.31, 1.75*d*sin(a)+.16
        color = k.mix("ec5100", "ffab08", .51+.31*h+.14*sin(2*x+y))
        return (x, y, h+.104*y), color

    top.settle(_loft(k, "太阳蛋黄", 36, rings, yolk, .139), 0.)
    _spread(k, top, True)


def bibimbap(k: Kitchen):
    _stone(k)
    top = _Toppings(k)
    _rice(k, top)
    _toppings(k, top)
    _sunny_egg(k, top)
    _sesame(k, top, [(-1.81, -3.51, .77, 11), (-3.1, -4.64, 1.31, 18), (5., 1.74, 1.08, 11)])
    _sesame(k, top, [(-.97, .1, .83, 17)], black=True)


def _gravy(k):
    # 白釉浅盘有一圈细窑红。酱刚好没过最下面的年糕，不把鱼饼泡成一碗汤。
    wall = [(0., -2.65), (4.87, -2.65), (5.11, -3.08), (5.49, -3.08),
            (5.68, -2.74), (6.63, -2.52), (7.68, -2.13), (8.48, -1.51),
            (9.31, -.57), (9.82, .31), (10.18, .65), (10.29, .81), (10.26, .91),
            (10.18, .96), (10.04, .96), (9.99, .9), (9.88, .86), (9.82, .79),
            (9.77, .73), (9.62, .64), (9.18, 0.), (8.44, -1.21), (7.44, -1.95),
            (6.07, -2.28), (0., -2.28)]

    def glaze(x, y, z):
        if .78 < z < .83:
            return "ab301c"
        return k.mix("b7c7c2", "fff9ed", .78+.1*z+.086*cos(x+2*y))

    k.lathe("釉碗 · 红线白盘", wall, glaze, seg=80, rough=.238)

    def sauce(u, v):
        d = 9.18*(1-v)
        x, y = d*cos(tau*u), d*sin(tau*u)
        h = .023*sin(2*x+y)*cos(3*y)+.08*(1-v)**41
        return x, y, h

    def red(x, y, z):
        sheen = .18*cos(.79*x+.57*y)+.13*sin(2*x-3*y)+.09*sin(6*x+3*y)
        tone = k.mix("780600", "ef3605", .54+sheen+1.94*z)
        return k.mix(tone, "ff8d14", .47*(hypot(x, y)/9.18)**21)

    k.grid("酱汁底 · 炒年糕", 80, 19, sauce, red, rough=.113)


def _egg_half(k):
    # 切口平整，蛋黄靠近钝端，蛋白外侧沾着酱。蛋黄煮熟后有细小碎屑。
    rings = [(0., -1.88), (.29, -1.81), (.53, -1.57), (.74, -1.27), (.91, -.82),
             (.976, -.41), (1., -.12), (.991, -.026), (.965, 0.), (.9, .004),
             (.81, .007), (.738, .003), (.704, -.014), (.665, -.03), (.634, .003),
             (.557, .02), (.48, .042), (.37, .058), (.24, .062), (.14, .05), (0., .052)]

    def face(a, ring):
        r, h = ring
        outer = min(1., max(0., (r-.68)/.32))
        d = r*(1.+.021*(1.-outer)*sin(7*a+3*r))
        x = (1.91+.51*outer)*d*cos(a)-.22*(1.-outer)
        y = 1.895*d*sin(a)*(1.-.11*outer*cos(a))
        if h < -.071:
            color = k.mix("ce420a", "ffebc3", 1.24+.84*h+.13*sin(4*a))
        elif r > .68:
            color = k.mix("f2dcae", "fffef5", .81+.17*cos(2*x-y))
        else:
            crumb = k.rng.uniform(-.46, .5) if r else 0.
            h += .016*crumb
            color = k.mix("db7505", "ffdc53", .64+.48*crumb+.13*sin(6*x+2*y))
        return (x, y, h), color

    return _loft(k, "白煮半蛋", 33, rings, face, .365)


def _rice_log(k, length, radius):
    # 左右切口各有一圈被酱浸红的米糕。圆角只在端部，主体是粗实的直筒。
    tip = [(1., 0.), (1., .38), (1., .59), (.997, .76), (.98, .93), (.946, .993)]
    rings = [(-t, r) for t, r in tip]
    rings += [(i/8., 1.) for i in range(-7, 8)]
    rings += list(reversed(tip))
    phase = k.rng.uniform(0, tau)
    bias = k.rng.uniform(-.16, .13)
    skew = k.rng.uniform(-.15, .15)

    def coat(a, ring):
        t, r = ring
        streak = sin(3*a+3*t+phase)
        d = radius*r*(1.+.016*streak+.024*cos(3*t-phase))
        x = .5*length*t+skew*d*sin(a)+.058*d*cos(a)
        y = d*cos(a)+.162*sin(2.38*t+phase)
        z = d*sin(a)+.115*t*t+.074*sin(3*t-phase)
        gloss = .54+.19*streak+.136*sin(2*a-5*t)+.24*sin(a)+bias
        sauce = k.mix("9b1002", "ff8318", gloss)
        if r:
            sauce = k.mix(sauce, "7c1705", .68 if k.rng.random() < .045 else 0.)
        rice = k.mix("ffb34e", "fffef2", .9-.38*r+.17*cos(phase))
        color = k.mix(rice, sauce, 3.1*(r-.41)+.22*r*streak)
        return (x, y, z), color

    return _loft(k, "辣炒年糕", 18, rings, coat, .143)


def _fish(k, taper):
    # 薄鱼饼斜切后卷角，煮胀的浅色小孔和挂在褶里的红酱都随片面起伏。
    phase = k.rng.uniform(0., tau)
    length, width = k.rng.uniform(1.87, 2.18), k.rng.uniform(1.22, 1.38)

    def sheet(t, q, side):
        ripple = cos(4*t+3*q+phase)
        y = width*q*(1.-taper*t+.044*ripple)
        x = length*t+.23*y
        h = .32*q*q+.153*ripple+.16*t*t+.21*q*sin(2*t+phase)
        z = h+side*(.172+.034*sin(7*t+4*q))
        freckle = k.rng.uniform(-.51, .49)
        toast = k.mix("93340b", "ffa749", .54+.16*side+.12*ripple+freckle)
        tone = k.mix(toast, "ca2305", .31-.41*h+.21*sin(4*q-6*t))
        return x, y, z, tone

    return _sheet(k, "鱼饼片", (-1., -.92, -.76, -.5, -.24, 0., .21, .48, .75, .92, 1.),
                  (-1., -.88, -.7, -.43, -.2, 0., .21, .46, .68, .87, 1.), sheet, .196)


def _spring_onion(k, top):
    for x, y, yaw in [(1.2, 1.89, .97), (1.33, .76, .29), (3.44, -2.25, -.96)]:
        def leaf(t, q, side):
            z = .21*q*q+.11*cos(3*t)+.066*side
            green = k.mix("0f4516", "9ec944", .4+.39*t+.16*sin(13*q))
            return 1.43*t+.26*q, .58*q, z, green

        with k.place((x, y, 0.), rot=(0., 0., yaw)):
            p = _sheet(k, "大葱叶", (-1., -.64, -.25, .19, .57, 1.),
                       (-1., -.6, -.23, .21, .56, 1.), leaf, .226)
        top.settle(p, .19, flex=.51)

    # 大葱斜切，切面露出比外皮浅的内壁。
    for x, y, yaw in [(.46, .8, -.59), (1.67, .16, -.33), (-.82, -.29, .92),
                      (1.42, 2.1, .63), (4.2, -2.9, -.57), (-2.65, -2.6, .09)]:
        def ring(u, v):
            r, h = ((1., -.23), (1., .21), (.93, .26), (.65, .27), (.65, -.23))[round(v*5) % 5]
            a = tau*u
            return .82*r*cos(a), .402*r*sin(a), h+.11*r*cos(a)

        def onion(a, b, h):
            return k.mix("106324", "d3eb83", .72+1.4*h-.68*hypot(a/.82, b/.402))

        with k.place((x, y, 0.), rot=(.26, -.1, yaw), scale=k.rng.uniform(.72, 1.12)):
            p = k.grid("大葱圈", 14, 5, ring, onion, wrap_v=True, rough=.22)
        top.settle(p, .097, clearance=.89)


def tteokbokki(k: Kitchen):
    _gravy(k)
    top = _Toppings(k)
    for x, y, yaw, tilt in [(-5.16, .54, -.39, .34), (-3.11, 4.44, -.59, .39)]:
        with k.place((x, y, 0.), rot=(tilt, .054, yaw)):
            top.settle(_egg_half(k), .71)

    def sticks(layout):
        for x, y, u, v, pitch in layout:
            pose = ((x+u)/2, (y+v)/2, 0.)
            with k.place(pose, rot=(0., pitch, atan2(v-y, u-x))):
                p = _rice_log(k, hypot(u-x, v-y), k.rng.uniform(.733, .828))
            top.settle(p, k.rng.uniform(.61, .83))

    def fish(x, y, yaw, taper):
        with k.place((x, y, 0.), rot=(0., 0., yaw)):
            top.settle(_fish(k, taper), .39, flex=.42)

    # 每条用两端的落点定长、定向。先留出煮蛋和鱼饼的位置，再斜搭上层的年糕。
    sticks([(.24, 6.94, 4.56, 5.46, .06), (.08, 4.78, 4.13, 2.99, -.03),
            (-2.02, 1.95, 2.47, 1.22, .04), (4.36, -.12, 7.05, 3.24, .08),
            (7.45, .46, 5.38, -3.64, -.13), (-2.31, -.28, 2.03, -.74, .08),
            (-6.62, -2.61, -2.12, -2.83, .08), (2.49, -1.69, 5.32, -5.34, -.04),
            (-5.61, -4.42, -1.26, -5.27, -.09), (-2.55, -7.1, 2.04, -7.25, .11),
            (.15, -5.26, 1.73, -1.54, -.18)])
    fish(-.86, -3.53, -.58, .53)
    fish(3.33, 1.12, .39, .12)
    fish(4.19, 4.77, -.57, .39)
    fish(-4.35, -3.66, .38, .19)
    sticks([(1.25, 5.35, -.88, 1.16, .06), (3.32, 4.94, 1.39, .42, -.124),
            (-2.62, .56, 1.57, -1.06, -.09), (5.36, 1.06, 3.3, -3.57, .12),
            (-2.41, -2.58, .41, -6.16, .17)])
    fish(2.79, -4.8, -.99, .46)
    _spring_onion(k, top)
    _sesame(k, top, [(.44, .61, 1.54, 41), (3.17, -2.5, 1.31, 19), (-3.44, -3.51, 1.39, 15)])
