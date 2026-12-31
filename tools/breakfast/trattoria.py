"""白瓷浅盘的番茄肉酱意面。盘心为零，单位为厘米。"""
from functools import cache
from math import cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

from burger_fries import _rounds
from kitchen import Kitchen
from noodler import _Surface, _bend


def _plate(k):
    # 留出一圈上翘的宽白沿，面束全落在中间的平底上。
    profile = [(0, -.38), (4.7, -.38), (4.86, -.53), (4.92, -.77),
               (5.18, -.77), (5.27, -.47), (5.4, -.38), (7.11, -.32),
               (7.76, -.16), (8.56, .26), (9.2, .48), (10.11, .64),
               (10.25, .73), (10.25, .82), (10.12, .89), (9.92, .88),
               (9.19, .8), (8.53, .65), (7.8, .23), (7.49, .07), (7.13, 0),
               (5.7, 0), (3.6, 0), (1.8, 0), (0, 0)]

    def glaze(x, y, z):
        return k.mix("c3d2d2", "fffcf4", .58+.12*z+.085*cos(2*hypot(x, y)))

    k.lathe("青釉 · 宽沿瓷盘", profile, glaze, seg=64, rough=.23)


def _underside(part, surface):
    # 三角底面跨过凸起时，顶点能避开的肉粒也可能顶到边中或重心。
    for face in part.faces:
        a, b, c = (part.verts[i] for i in face)
        if (b[0]-a[0])*(c[1]-a[1]) >= (b[1]-a[1])*(c[0]-a[0]):
            continue
        x, y, z = ((u+v+w)/3 for u, v, w in zip(a, b, c))
        depth = surface(x, y)-z
        for u, v in ((a, b), (b, c), (c, a)):
            depth = max(depth, surface((u[0]+v[0])/2, (u[1]+v[1])/2)-(u[2]+v[2])/2)
        yield face, depth


def _bridge(part, surface, section):
    # 整段抬起圆面或酱层，不压扁局部截面。
    lifts = {}
    for face, depth in _underside(part, surface):
        if depth > .09:
            for i in face:
                key = section(i)
                lifts[key] = max(lifts.get(key, 0.), depth-.08)
    part.verts = [(x, y, z+lifts.get(section(i), 0.)) for i, (x, y, z) in enumerate(part.verts)]
    surface.add(part)


def _sprinkle(k, surface, part, sink):
    lift = max(surface(x, y)-z for x, y, z in part.verts)
    peak = max(depth for face, depth in _underside(part, surface))
    if peak-lift > .1:
        # 跨在尖角上、底面落不稳的小颗粒不留下。
        k.parts.pop()
        return
    dz = max(lift-sink, peak-.09)
    part.verts = [(x, y, z+dz) for x, y, z in part.verts]
    surface.add(part)


def _drape(noodle, surface):
    # 折弯前的圆截面朝上。除截面本身外还要探测相邻两截面底部的中点，
    # 否则架在下面的细面有时恰好从两次取样间穿过。
    rows = [noodle.verts[i:i+6] for i in range(0, len(noodle.verts), 6)]

    def support(row):
        return max(max(0., surface(x, y)-.034)-z for x, y, z in row)

    bases = [support(row) for row in rows]
    heights = bases.copy()
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        middle = support([tuple((u+v)/2 for u, v in zip(p, q)) for p, q in zip(a[2:5], b[2:5])])
        heights[i] = max(heights[i], middle-.026)
        heights[i+1] = max(heights[i+1], middle-.026)
    for step in (1, -1):
        indices = range(1, len(rows)) if step == 1 else range(len(rows)-2, -1, -1)
        for i in indices:
            x, y, _ = rows[i][0]
            u, v, _ = rows[i-step][0]
            heights[i] = max(heights[i], heights[i-step]-.44*hypot(u-x, v-y))
    for _ in range(2):
        heights[1:-1] = [max(b, .3*a+.4*b+.3*c)
                         for a, b, c in zip(heights, heights[1:], heights[2:])]
    lift = min(h-b for h, b in zip(heights, bases))
    noodle.verts = [(x, y, z+h-lift) for row, h in zip(rows, heights) for x, y, z in row]
    _bridge(noodle, surface, lambda i: i//6)


def _spools(k, surface):
    # 每条线是一小束面的走向。先铺底，后落的面从酱下伸出，在盘边折回。
    bundles = [
        (3, [(-5, 2), (-5, -3), (-1, -6), (4, -4), (6, 1), (3, 4)]),
        (3, [(1, 2), (-3, 1), (-6, -2), (-6, 2), (-2, 5), (4, 5), (5, 2)]),
        (3, [(-3, 4), (-1, 1), (4, -1), (4, -4), (1, -5), (-3, -2)]),
        (3, [(-4, -3), (-4, 1), (1, 4), (5, 1), (3, -2), (-2, -1)]),
        (3, [(0, -2), (4, -3), (6, 1), (4, 5), (0, 6), (-3, 3)]),
        (3, [(-1, 4), (-6, 3), (-6, -2), (-4, -5), (1, -5), (3, -1)]),
        (3, [(2, 2), (-1, 4), (-4, 2), (-1, -2), (5, -.6), (4, -3)]),
        (3, [(-1, 2), (.2, 1), (2, 1), (5, 4), (2, 5), (-3, 4), (-4, 0)]),
        (3, [(-1, -1), (-4, 0), (-7, -2), (-4, -4), (0, -2), (3, -2)]),
        (3, [(1, 4), (4, 3), (7, 1), (5, -3), (0, -5), (-2, -3), (1, -1)]),
        (3, [(-4, -1), (-6, 3), (-3, 6), (-2, 3), (1, .5), (4, 2)]),
        (3, [(3, -3), (2, 1), (0, 4), (-4, 3), (-3, 0), (1, -2)]),
        (3, [(.2, -.7), (-3, -2), (-5.6, -3.4), (-3.4, -5.6), (1, -4), (3, 0)]),
        (2, [(-3, 0), (0, 2), (3, 2.2), (5.8, .4), (5.6, -3.8), (3.7, -3.3), (2, -2)]),
        (2, [(-1, 3), (-2, .2), (-5, -.6), (-6, -2.5), (-3, -2.8), (0, -4)]),
        (2, [(4, 0), (2, -2), (3, -5), (.3, -6.6), (-1, -5), (-3, -4.5)]),
        (2, [(-5, .3), (-3, 3), (0, 2), (1, -1), (4, -2), (4, 1)]),
        (3, [(-4, 1), (-2, 1.7), (2.7, 1), (2.5, -2.4), (0, -2.7), (-2, -1)]),
        (3, [(1, 3.5), (-2, 3), (-2.7, 0), (-1, -2), (1.5, .2), (4, 1)]),
        (3, [(-3, 2), (-1.5, -.4), (1.8, .3), (3, -3), (2, -4)]),
        (1, [(-3, 1), (-3, -2), (-6.6, -3), (-5, -5), (-2.4, -3.6), (.3, -2)]),
        (1, [(4, .3), (5, -1.2), (3, -2.6), (2.6, -5.5), (5, -4), (4.2, -2.6)]),
    ]
    rng = Random(723)
    for index, (count, knots) in enumerate(bundles):
        for strand in range(count):
            # 在弯道法向分开，面梢略松，避免同一条折线机械平移。
            points = []
            for j, (x, y) in enumerate(knots):
                a, b = knots[max(0, j-1)]
                c, d = knots[min(j+1, len(knots)-1)]
                offset = (strand-(count-1)/2)*rng.uniform(.32, .55)/hypot(c-a, d-b)
                points.append((x-offset*(d-b)+rng.uniform(-.21, .21),
                               y+offset*(c-a)+rng.uniform(-.21, .21)))
            phase = rng.random()*tau
            path = []
            for x, y in _bend(points, .73 if index < 7 else .54):
                x += .14*cos(y*1.5+phase)
                y += .13*sin(x*1.6+phase)
                r = hypot(x, y)
                f = (6.1+.43*(1-exp(-(r-6.1)/.43)))/r if r > 6.1 else 1.
                path.append((x*f, y*f, 0.))
            radius = rng.uniform(.146, .16)
            radii = [radius*(1+.03*sin(i+phase)) for i in range(len(path))]
            tone = rng.uniform(.66, .89)

            def wheat(x, y, z):
                # 部分面段擦过红酱，留下不连续的橘色。
                tint = tone+.14*cos(1.28*x-y+phase)+.11*sin(3*y+1.46*x)+.38*z
                return k.mix("e55513", "ffeb87", tint)

            noodle = k.tube("细圆意面", path, radii, wheat, sides=6, rough=.205)
            _drape(noodle, surface)


def _edge(a):
    # 浇下的酱有三股顺面坡流下，给碎肉和番茄划出大致的范围。
    return (4.05+.18*cos(5*a)+.17*sin(9*a)+.15*sin(18*a)
            +.74*max(0, cos(a+1.35))**24 + .67*max(0, cos(a+2.63))**32
            +.76*max(0, cos(a-.23))**40)


def _ragu(k, surface):
    @cache
    def lip(a):
        # 酱边在一根面宽内找面脊。高度相近时就近落下，避免越过面脊悬在缝上。
        r = _edge(a)
        dx, dy = cos(a), sin(a)
        return max((r+.05*j for j in range(-6, 7)),
                   key=lambda q: surface(q*dx, q*dy)-abs(q-r))

    # 同一平面坐标上只取一次承托高度，让红酱上下两层一起跨过面条间的小缝。
    floor = {}

    def spread(a, t, upper):
        r = 4.05*t+(lip(a)-4.05)*t**3
        x, y = r*cos(a), r*sin(a)
        if (x, y) not in floor:
            peak = max(surface(x+u, y+v) for u, v in
                       ((0, 0), (0, .18), (0, -.18), (.18, 0), (-.18, 0)))
            nearby = max(surface(x+.48*cos(j*pi/4), y+.48*sin(j*pi/4)) for j in range(8))
            floor[x, y] = max(0., peak-.064, nearby-.38)
        depth = .22+.44*(1-t*t)+.1*sin(7*x-3*y)+.08*cos(4*y+2*x)
        return x, y, floor[x, y]+upper*depth

    def glaze(x, y, z):
        tint = .56+.19*sin(3*x+2.1*y)+.23*cos(3*y-5*z)+.19*sin(9*x-7*y)
        return k.mix("8c1808", "fc510e", tint)

    rows = [(i/11, 0) for i in range(12)] + [(i/11, 1) for i in reversed(range(12))]
    sauce = _rounds(k, "番茄肉酱", 64, rows, spread, glaze, .185)
    _bridge(sauce, surface, lambda i: sauce.verts[i][:2])
    rng = Random(1198)
    centers = []
    for i in range(345):
        tomato = i < 21
        a = rng.random()*tau
        r = sqrt(rng.random())*_edge(a)
        x, y = r*cos(a), r*sin(a)
        size = rng.uniform(.39, .57) if tomato else rng.uniform(.14, .28)
        if any(hypot(x-u, y-v) < .69*(s+size) for u, v, s in centers):
            continue
        centers.append((x, y, size))
        angle = rng.random()*tau
        tones = ("ae1203", "ff6221") if tomato else ("74220a", "f1994d")
        base = rng.uniform(.28, .72)

        def browned(u, v, z):
            return k.mix(*tones, base+.78*z+rng.uniform(-.21, .21))

        p = k.ell("番茄块" if tomato else "碎牛肉", (x, y, 0),
                  (size, size*rng.uniform(.54, .9), size*.66), browned,
                  seg=7 if tomato else 5, rings=4 if tomato else 3,
                  rot=(rng.uniform(-.35, .35), 0, angle), rough=.19 if tomato else .32, power=.69)
        # 碎肉上有断口；番茄煮软后只留下几个圆钝的角。
        d = (.105 if tomato else .23)*size
        p.verts = [(u+rng.uniform(-d, d), v+rng.uniform(-d, d), z+rng.uniform(-d, d))
                   for u, v, z in p.verts]
        _sprinkle(k, surface, p, .048)


def _finish(k, surface):
    rng = Random(255)
    for _ in range(113):
        a, r = rng.random()*tau, .18+3.24*rng.random()**1.5
        x, y = .41+r*cos(a), -.92+r*sin(a)
        chip = k.ell("帕玛森碎", (x, y, 0), (rng.uniform(.13, .35), rng.uniform(.058, .105), .069),
                     rng.choice(("fff4ce", "fff7d4", "ffdf99")), seg=4, rings=3,
                     rot=(0, rng.uniform(-.35, .35), rng.random()*pi), power=.66)
        _sprinkle(k, surface, chip, .018)

    for angle, length, width, tilt in ((2.84, 2.44, .8, .41), (.75, 2.16, .79, .64),
                                       (-1.64, 1.52, .64, .01)):
        # 叶脉两侧拱起，叶缘稍垂；顶端收成尖角。
        def blade(u, t):
            s = sin(pi*t)**.84
            w = width*(1.21-.57*t)*s
            c = cos(tau*u)
            z = s*(.32-.26*c*c+.056*sin(5*pi*t)*c+.045*sin(tau*u))
            return t*length, w*c, z+t*tilt

        def green(x, y, z):
            light = .46+.17*sin(10*x-4*abs(y))+.28*z+.34*max(0, 1-abs(y)*11)
            return k.mix("124412", "9ccf36", light)

        with k.place((-.41, .76, 0), (0, 0, angle)):
            leaf = k.grid("罗勒叶", 12, 11, blade, green, rough=.3)
        lift = max(surface(u, v)-z for u, v, z in leaf.verts)-.036
        leaf.verts = [(u, v, z+lift) for u, v, z in leaf.verts]
        surface.add(leaf)


def spaghetti(k: Kitchen):
    _plate(k)
    surface = _Surface()
    _spools(k, surface)
    _ragu(k, surface)
    _finish(k, surface)
