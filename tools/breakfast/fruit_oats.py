"""浅盘上的四样鲜果与苹果核桃牛奶燕麦粥。尺寸为厘米，朝向 -Y。"""
from math import atan2, cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

from noodler import _Surface


def _rest(k, start, top):
    """按真实承托面落下整片果切，果籽和瓣膜跟着走。"""
    parts = k.parts[start:]
    lift = max(top(x, y)-z for p in parts for x, y, z in p.verts)
    for p in parts:
        p.verts = [(x, y, z+lift) for x, y, z in p.verts]
        top.add(p)


def _sector(k, name, angle, radii, height, color, steps):
    """同一组弧线构成上下两面。两端切口按半径封边，白瓤与皮能连续转到侧边。"""
    angles = [-angle] + [(2*i/steps-1)*(angle-.014) for i in range(steps+1)] + [angle]
    count = len(radii)
    size = 2*count+2
    vertices, faces = [], []
    for i, a in enumerate(angles):
        xy = [(r*sin(a), r*cos(a)) for r in radii]
        vertices.extend((x, y, height(x, y)) for x, y in xy)
        x, y = xy[-1]
        vertices.extend(((x, y, height(x, y)-.086), (x, y, .063)))
        vertices.extend((x, y, 0) for x, y in reversed(xy))
        if i:
            for j in range(size):
                u, v = i*size+j, i*size+(j+1)%size
                faces.append((u-size, u, v, v-size))

    for base, winding in ((0, 1), ((len(angles)-1)*size, -1)):
        for j in range(count-1):
            a, b = base+j, base+size-1-j
            side = (a, a+1, b-1, b)
            if j == count-2:
                side = (a, a+1, a+2, a+3, b-1, b)
            faces.append(side[::winding])
    k.mesh(name, vertices, faces, color, rough=.29)


def _watermelon(k, rng, angle, phase):
    def cut(x, y):
        return 1.51+.125*y+.034*sin(5*x+phase)*sin(6*y)+.017*cos(13*x-4*y)

    def rind(x, y, z):
        r = hypot(x, y)
        if r > 8.01:
            stripes = cos(5*x+phase+sin(4*z))+.32*sin(13*x-3*z)
            return k.mix("164624", "88ba3d", .43+.33*stripes)
        if r > 7.35:
            return k.mix("fff5d9", "a4dd78", 1.38*(r-7.55)+.09*sin(8*x))
        cells = .2*sin(4*x+phase-6*y)+.13*cos(11*y-7*x)+.13*sin(10*x+9*z)
        pink = k.mix("d81429", "ff6b60", .52+cells+.12*cos(2*y+phase))
        pink = k.mix(pink, "ffb08f", .50*exp(-2*z))
        return k.mix(pink, "ffe5d1", (r-6.43)*.96+.08*sin(8*x+7*z))

    radii = [.19, .36, .78, 1.32, 2.02, 2.6, 3.27, 3.91, 4.53, 5.1,
             5.57, 6.08, 6.48, 6.86, 7.15, 7.39, 7.75, 7.98, 8.04, 8.15]
    _sector(k, "西瓜", angle, radii, cut, rind, 15)
    for i, a in enumerate((-.207, -.062, .087, .203)):
        a += rng.uniform(-.05, .05)
        r = rng.uniform(3.24, 5.64)
        x, y = r*sin(a), r*cos(a)
        k.ell("瓜籽", (x, y, cut(x, y)-.027), (.095, rng.uniform(.145, .21), .076),
              "53232a" if i != 1 else "ffba94", seg=7, rings=4, rough=.26,
              rot=(.13, 0, -.5*a+rng.uniform(-.44, .42)))


def _kiwi(k, rng):
    phase = rng.random()*tau
    profile = [(0, 0), (1.9, 0), (2.09, .01), (2.13, .066), (2.13, .49),
               (2.1, .531), (2.03, .54), (1.91, .542), (1.57, .55), (1.22, .549),
               (.94, .54), (.73, .534), (.58, .536), (.48, .548), (.31, .55), (0, .544)]

    def point(u, v):
        a = u*tau
        r, z = profile[round(v*(len(profile)-1))]
        r *= 1+.013*cos(3*a+phase)+.008*sin(7*a)
        return r*cos(a), r*sin(a), z+.012*r*sin(2*a+phase)

    def flesh(x, y, z):
        a, r = atan2(y, x), hypot(x, y)
        if r > 2.075 or z < .29:
            return k.mix("68431a", "a88038", .53+.32*sin(25*a+phase))
        rays = .22*cos(19*a+phase)+.15*cos(28*a+1.7*r)+.078*sin(13*a)
        green = k.mix("468315", "cef25c", .55+.31*cos(3*r+.2)+rays)
        return k.mix(green, "fffbd0", 1.13-4.7*(r-.423)+rays)

    k.grid("猕猴桃", 48, len(profile)-1, point, flesh, rough=.31)
    for j in range(25):
        a = j*tau/25+rng.uniform(-.067, .067)
        r = rng.uniform(.74, 1.08)
        k.ell("猕猴桃籽", (r*cos(a), r*sin(a), .538+.012*r*sin(2*a+phase)),
              (rng.uniform(.073, .114), .049, .032), "30241a",
              seg=5, rings=3, rot=(0, 0, a+.12*sin(j)), rough=.26)


def _orange(k, rng):
    phase = rng.random()*tau

    def peel(x, y, z):
        if hypot(x, y) < 3.15:
            return k.mix("ffda76", "fffbdc", .77+.19*sin(7*x-13*y))
        return k.mix("ef6302", "ffb606", .42+.22*cos(31*x+6*z)+.23*sin(8*y-5*z))

    _sector(k, "橙片", pi/2, [0, .27, 1.3, 1.59, 1.86, 2.11, 2.44, 2.79, 2.97, 3.12, 3.19, 3.31, 3.36],
            lambda x, y: .72, peel, 26)
    # 横切露出五瓣。汁胞沿瓣心放射，瓣膜留在果肉边缘。
    cuts = [-pi/2, -.915, -.27, .279, .955, pi/2]
    for lo, hi in zip(cuts, cuts[1:]):
        def pulp(u, v):
            a = lo+.011+(hi-lo-.022)*u
            ribs = .016*cos(28*u+phase-3*v)+.012*sin(17*v-28*u)
            r = .16+2.78*v-.085*v*(2*u-1)**4+.033*sin(28*u)*v
            z = .712+(.093+ribs)*(sin(pi*u)*sin(pi*v))**.39
            return r*sin(a), r*cos(a), z

        def juice(x, y, z):
            a, r = atan2(x, y), hypot(x, y)
            grain = .26*sin(34*a+1.85*r+phase)+.21*sin(53*a-6*r)
            base = k.mix("f36a00", "ffde24", .52+grain+.13*cos(4*r))
            return k.mix(base, "fff4b9", .65-10*(z-.72))

        k.grid("橙瓣", 10, 8, pulp, juice, wrap_u=False, rough=.2)


def _grapes(k, top, rng):
    # 两层果粒填住瓜尖与果切交界处，错开第二层的落点。
    centers = [(-3.88, -.7), (-2.03, -.4), (-.16, -.28), (1.69, -.29),
               (-3.06, -2.34), (-1.23, -2.07), (.63, -2.15), (2.51, -2.09),
               (-.11, -3.88), (-2.39, 1.47), (-.49, 1.56), (1.4, 1.36),
               (-2.99, -1.27), (-1.14, -.96), (.79, -1.2), (-2.12, -2.92), (-.24, -2.99),
               (3.58, -.035), (2.66, -.71)]
    for x, y in centers:
        phase = rng.random()*tau
        skin = rng.choice(("862153", "761d49", "a12549", "552147", "612655"))

        def bloom(x, y, z):
            frost = .08*sin(7*x-3*y+phase)+.07*cos(6*z-4*x)
            return k.mix(skin, "dab4d2", .14+.12*z+frost)

        start = len(k.parts)
        with k.place((x, y, 0), (rng.uniform(-.43, .43), .17*cos(phase), phase),
                     scale=rng.uniform(.94, 1.03)):
            k.ell("葡萄", (0, 0, 0), (.918, .926, 1.055), bloom, seg=18, rings=10, rough=.29)
        _rest(k, start, top)

    # 叶柄插在葡萄之间，叶脉随中折线一起弯。
    x, y = -1.14, -.96
    with k.place((x, y, top(x, y)-.093)):
        for a, scale in ((-.61, 1.08), (1.38, 1.21), (2.85, .84)):
            def leaf(u, v):
                w = sin(pi*v)**.63*(.61+.054*cos(tau*8*v))
                dx = (2*u-1)*w
                return dx, 2.17*v, .36*sin(pi*v)+.14*v+.3*abs(dx)

            with k.place(rot=(0, .22*cos(a), a), scale=scale):
                k.grid("薄荷", 6, 16, leaf, lambda x, y, z: k.mix(
                    "17521e", "9aca40", .31+.16*sin(14*y-11*abs(x))+.4*exp(-280*x*x)),
                    wrap_u=False, rough=.55)


def fruit_platter(k):
    rng = Random(935)
    # 瓜皮离盘心最远约 9.43 cm，另留端盘滑移 0.383 cm 和弦边余量。
    plate = k.lathe("青釉 · 果盘", [(0, -.51), (4.13, -.51), (4.21, -.91), (4.62, -.91),
                   (4.72, -.5), (8.79, -.36), (9.85, -.31), (10.37, -.138),
                   (10.7, .26), (10.92, .62), (10.94, .77), (10.88, .84), (10.76, .84),
                   (10.68, .78), (10.48, .47), (10.27, .179), (10.09, .049),
                   (9.96, 0), (6.6, 0), (3.6, 0), (0, 0)],
                   lambda x, y, z: k.mix("5a999b", "fffdf6", 1.0-1.03*z+.06*sin(2*x-y)),
                   seg=80, rough=.23)
    top = _Surface()
    top.add(plate)
    for a, angle, s in ((.45, .348, .992), (1.168, .346, 1.039),
                        (1.887, .349, 1.025), (2.609, .353, .962)):
        start = len(k.parts)
        with k.place((.51*cos(a), .47+.51*sin(a), 0), (0, 0, a-pi/2), scale=s):
            _watermelon(k, rng, angle, 3*a)
        _rest(k, start, top)

    for x, y, yaw, tilt in [(-6.89, -1.42, 0, 0), (-5.87, -3.72, -1.14, .27),
                            (-4.17, -5.41, -.77, .35), (-1.87, -6.47, -.44, .35)]:
        start = len(k.parts)
        with k.place((x, y, 0), (0, tilt, yaw), scale=(1.04, .955, 1)):
            _kiwi(k, rng)
        _rest(k, start, top)
    for x, y, yaw, tilt in [(5.54, -.84, .08, 0), (4.67, -2.62, .22, -.47),
                            (3.66, -4.68, .30, -.56)]:
        start = len(k.parts)
        with k.place((x, y, 0), (tilt, 0, pi+yaw)):
            _orange(k, rng)
        _rest(k, start, top)
    _grapes(k, top, rng)


def _porridge(k, rng):
    # 收足的厚瓷碗。沿内壁留一圈没被麦片吸尽的牛奶。
    wall = [(0, -4.43), (2.54, -4.43), (2.68, -4.73), (2.98, -4.73),
            (3.14, -4.43), (4.03, -4.19), (4.96, -3.74), (5.77, -3.08),
            (6.46, -2.27), (6.96, -1.31), (7.25, -.37), (7.43, .51),
            (7.43, .65), (7.39, .74), (7.28, .79), (7.15, .78), (7.07, .72), (7., .61)]
    inside = [(0, -4.07), (2.67, -4.05), (3.91, -3.77), (4.89, -3.24),
              (5.81, -2.31), (6.45, -1.17), (6.83, .044)]

    def glaze(x, y, z):
        if z > .755:
            return "b0875e"
        return k.mix("7e9c9c", "fffbef", .95+.085*z+.038*sin(21*atan2(y, x)))

    k.lathe("釉碗 · 燕麦碗", wall+inside[::-1], glaze, seg=88, rough=.3)
    k.lathe("米糜 · 粥底", [(max(0, r-.025), z+.014) for r, z in inside[:-1]]+inside[-1:],
            "f6dfb8", seg=88, rough=.32)

    def grain(x, y):
        return sin(7*x+4*y+cos(3*y))*cos(8*y-5*x)+.24*sin(13*x+6*y)

    def mound(u, v):
        r = 6.83*(1-v)
        x, y = r*cos(tau*u), r*sin(tau*u)
        ridge = .075*cos(2*x+1.3*y)+.059*sin(2.4*y-x+cos(2*x))
        thick = min(1., (6.83-r)*(.83+.13*sin(5*x+3*y)))
        return x, y, .044+thick*(.33+.094*v+ridge+.071*grain(x, y))

    def milk(x, y, z):
        oats = k.mix("b78a50", "fff4d0", .61+.24*grain(x, y)+rng.uniform(-.25, .23))
        return k.mix(oats, "fffbeb", .33-.45*z+1.47*max(0., hypot(x, y)-5.98)+.11*sin(4*y))

    surface = k.grid("米糜 · 牛奶燕麦粥", 88, 39, mound, milk, rough=.34)
    level = _Surface()
    level.add(surface)
    return level


def _rolled_oats(k, rng, level):
    # 麦片贴着粥面弯，边缘泡软上卷，中央保留压片时的浅槽。
    centers = []
    for _ in range(580):
        a, r = rng.random()*tau, 6.09*sqrt(rng.random())
        x, y = r*cos(a), r*sin(a)
        if any((x-cx)**2+(y-cy)**2 < .397**2 for cx, cy in centers):
            continue
        centers.append((x, y))
        angle = rng.uniform(0, tau)
        length, width = rng.uniform(.36, .54), rng.uniform(.208, .299)
        curl, lift = rng.uniform(-.057, .057), rng.uniform(.028, .094)
        color = rng.choice(("b38047", "d3a369", "c7ac83", "dec08d"))

        def flake(u, v):
            t = tau*u
            s, h = ((0, -.128), (1, -.085), (.91, .011), (.67, lift), (0, .074))[round(4*v)]
            dx = s*length*cos(t)
            dy = s*width*sin(t)*(1+.25*cos(t))+.067*s*cos(2*t+angle)
            px = x+dx*cos(angle)-dy*sin(angle)
            py = y+dx*sin(angle)+dy*cos(angle)
            return dx, dy, level(px, py)+h+curl*s*cos(t)+.021*s*cos(3*t+angle)

        with k.place((x, y, 0), (0, 0, angle)):
            k.grid("米糜 · 软燕麦片", 9, 4, flake,
                   lambda x, y, z: k.mix(color, "fff2d4", .39+1.92*abs(y)+.18*sin(11*x)),
                   rough=.38)
        if len(centers) == 244:
            break


def _apple(k, phase):
    # 纵切避开果核。薄片沿外弧变厚，两端分别收向果蒂和萼窝。
    profile = [(0, 0), (.18, .018), (.258, .12), (.30, .72), (.34, .91), (.34, .976),
               (.29, 1), (0, 1), (-.29, 1), (-.34, .978), (-.34, .92),
               (-.32, .88), (-.318, .84), (-.305, .72), (-.264, .26), (-.19, .018)]

    def arc(t):
        s = max(0., 1-t*t)
        return s**.46*(2.55-.25*t+.064*sin(7*t+phase))

    def slice_point(u, v):
        t = -cos(pi*v)
        y, f = profile[round(u*len(profile))]
        core = (.036+.115*exp(-7*(t-.09)**2))*(1-t*t)
        return 3.28*t, y*(1-t*t)**.28, core+(arc(t)-core)*f

    def blush(x, y, z):
        d = arc(x/3.28)-z
        if d < .303:
            streaks = .15*sin(12*x+8*y+phase)+.14*cos(27*x-3*y)
            return k.mix("910b1a", "ff6741", .45+streaks+.18*cos(x+phase))
        return k.mix("ebbd6e", "fffddd", .92-.34*exp(-2*d)+.068*cos(7*x+z))

    k.grid("苹果片", len(profile), 32, slice_point, blush, rough=.32)


def _walnut(k, phase):
    # 两瓣相连，纵向深沟分开仁瓣，横褶在两侧错开。
    def kernel(u, v):
        t, a = 2*v-1, tau*u
        r = (1-t*t)**.39
        y = r*cos(a)
        vein = t+.179*sin(5*y+phase)+.207*abs(y)
        grooves = exp(-103*(vein-.48)**2)+exp(-79*(vein+.22)**2)
        cleft = exp(-18*(y+.09*sin(5*t+phase))**2)
        h = r*sin(a)*(1+.11*cos(16*t+3*y+phase)-.45*grooves)*(1-.88*cleft)
        return 1.13*t, .89*y*(1-.33*grooves-.072*sin(14*t-phase)), .68*h

    def toast(x, y, z):
        ridges = .17*cos(14*x+5*y+phase)+.09*sin(15*y-7*x)
        return k.mix("70320c", "ffe29d", .39+.76*z+ridges-.47*exp(-28*y*y))

    k.grid("核桃仁", 24, 21, kernel, toast, rough=.46)


def _immerse(p, level, depth):
    lift = max(level(x, y)-z for x, y, z in p.verts)-depth
    p.verts = [(x, y, z+lift) for x, y, z in p.verts]


def oatmeal(k):
    rng = Random(17356)
    level = _porridge(k, rng)
    _rolled_oats(k, rng, level)
    fan = [(-3.45, -.60, -.72, -.78, .935), (-2.625, .265, -.574, -.70, 1.),
           (-1.77, 1.04, -.485, -.62, .979), (-.57, 2.15, -.34, -.66, .918)]
    for i, (x, y, yaw, tilt, s) in enumerate(fan):
        with k.place((x, y, 0), (tilt, .033*cos(i), yaw), scale=s):
            _apple(k, i*1.78)
        _immerse(k.parts[-1], level, .43)

    for x, y, yaw, scale in [(3.48, .78, .34, 1.09), (3.12, -1.71, 1.2, .86),
                             (1.29, -2.38, -.57, .9), (.04, -3.91, .39, .76),
                             (-3.22, -3.47, 1.65, .82)]:
        with k.place((x, y, 0), (rng.uniform(-.31, .31), rng.uniform(-.27, .27), yaw), scale):
            _walnut(k, rng.uniform(0, tau))
        _immerse(k.parts[-1], level, .23)
    for cx, cy in [(2.23, 2.14), (4.39, -.84), (2.5, -3.23), (-1.46, -3.45)]:
        for _ in range(6):
            x, y = cx+rng.uniform(-.48, .48), cy+rng.uniform(-.58, .58)
            s = rng.uniform(.052, .172)
            k.ell("核桃碎", (x, y, level(x, y)+.34*s), (1.32*s, s, .88*s),
                  rng.choice(("c97729", "d19845", "faca73")), power=.62, seg=6, rings=3,
                  rot=(.34, .19, rng.random()*tau), rough=.56)
