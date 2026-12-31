"""麻辣香锅。锅心平底为 z=0，先铺煎片，再把带壳虾和蔬菜分次翻入。"""
from contextlib import contextmanager
from math import cos, hypot, pi, sin, sqrt, tau
from random import Random

from beef_wok import _leaf, _stem
from chicken_plates import _pepper
from flower_sides import _floret, _garlic_leaf, _pot
from kitchen import Kitchen
from leafy_sides import _Bed
from noodler import _Surface
from potage import _ear
from wok_favorites import _prawn


def _lotus(k):
    """八个长孔围一个小孔。相邻扇区用同一排藕肉连接两张切面。"""
    phase = k.rng.random()*tau
    points, faces, colors = [], [], {}

    def vertex(x, y, z, wall=0.):
        # 略扁的藕节，外缘微翘。孔壁与外皮更沾酱，切面留浅金色。
        r = hypot(x, y)
        warp = 1+.026*sin(3*x+y+phase)+.023*sin(4*y-2*x)
        mark = .18*sin(8*x-5*y+phase)+.14*cos(11*y+6*x)
        p = x*warp, y*.946*warp, z+.034*r*r+.03*sin(3*x-y+phase)
        cut = k.mix("d67118", "ffe7a8", .82+mark-.16*r)
        colors[p] = k.mix(cut, "982e09", wall*(.87+mark))
        points.append(p)
        return len(points)-1

    # 每个扇区边界依次走外弧、径向、中心孔内弧、径向，各三段。
    for i in range(8):
        a = tau*i/8
        length = k.rng.uniform(.50, .61)
        width = k.rng.uniform(.30, .365)
        center = k.rng.uniform(1.19, 1.29)
        rings = []
        for j in range(12):
            side, step = divmod(j, 3)
            t = step/3
            r, angle = ((2.13, 2*t-1), (2.13-1.91*t, 1),
                        (.22, 1-2*t), (.22+1.91*t, -1))[side]
            x, y = r*cos(a+angle*pi/8), r*sin(a+angle*pi/8)
            b = j*tau/12-pi/4
            u, v = length*cos(b), width*sin(b)*(1+.20*cos(b))
            hx, hy = (center+u)*cos(a)-v*sin(a), (center+u)*sin(a)+v*cos(a)
            rings.append((vertex(x, y, .212), vertex(hx, hy, .212, .08),
                          vertex(hx, hy, .127, .75), vertex(hx, hy, -.20, .89),
                          vertex(x, y, -.20, .54)))
        for j, row in enumerate(rings):
            nxt = rings[(j+1) % len(rings)]
            for m in range(4):
                faces.append((row[m], nxt[m], nxt[m+1], row[m+1]))
            if j//3 in (0, 2):
                faces.append((row[4], nxt[4], nxt[0], row[0]))
    k.mesh("藕片", points, faces, lambda *p: colors[p], rough=.185)


def _slice(k, meat):
    # 午餐肉厚方，煎土豆薄圆；底层也是一片片有刀口、能翻起的实物。
    phase = k.rng.random()*tau
    profile = ((0., -.98), (.90, -.94), (1., -.63), (.98, .74), (.89, .96), (0., 1.))
    dark, light = ("821f11", "f28b48") if meat else ("a63c07", "ffd166")
    colors = {}

    def point(u, v):
        r, h = profile[round(v*5)]
        x, y = cos(tau*u), sin(tau*u)
        f = r/(abs(x)**6+abs(y)**6)**(1/6) if meat else r*(1+.055*sin(3*tau*u+phase))
        x, y = 1.82*f*x+.12*h, 1.49*f*y
        z = (.48 if meat else .35)*h+.065*cos(2*x+y+phase)
        tint = .58+.26*sin(6*x-3*y+phase)+.14*cos(9*y)+.1*h-.15*r
        colors[x, y, z] = k.mix(dark, light, tint)
        return x, y, z

    k.grid("煎午餐肉" if meat else "煎土豆片", 12, 5, point, lambda *p: colors[p], rough=.22)


class _Wok:
    def __init__(self, k):
        _pot(k)
        self.k = k
        self.bed, self.top = _Bed(), _Surface()

    @contextmanager
    def toss(self, x, y, angle, size, lean=0., *, max_gap=None):
        # 先以顶点估算能降低重心的倾斜，再用真实三角面的交叠范围求最后的承托高度。
        # 虾的触须、虾壳和尾扇不能各自去找落点；花菜各枝同理。
        first = len(self.k.parts)
        with self.k.place(rot=(0, 0, angle), scale=size):
            yield
        parts = self.k.parts[first:]
        points = [p for part in parts for p in part.verts]
        d = hypot(x, y)
        if d:
            # 锅底平坦部分半径 8.9，留出整锅端起时菜向锅边滑动的距离。
            c, s = x/d, y/d
            reach = min(sqrt(8.37**2-(s*u-c*v)**2)-c*u-s*v for u, v, _ in points)
            x, y = min(d, reach)*c, min(d, reach)*s

        def seating(cx, cy):
            gaps = [(u, v, max(0., self.top(cx+u, cy+v))-z) for u, v, z in points]

            def rest(a, b):
                level = max(h-a*u-b*v for u, v, h in gaps)
                return level+.21*(a*a+b*b), a, b, level

            dx, dy = 0., lean
            for step in (.28, .14, .07):
                cost, dx, dy, level = min(rest(dx+a, dy+b) for a in (-step, 0., step)
                                          for b in (-step, 0., step))
            return cost+.24*hypot(x-cx, y-cy), cx, cy, dx, dy, level

        positions = [seating(x, y)]
        if len(points) > 60:
            for a, b in ((.6, 0.), (-.6, 0.), (0., .6), (0., -.6)):
                if all(hypot(x+a+u, y+b+v) <= 8.37 for u, v, _ in points):
                    positions.append(seating(x+a, y+b))
        # 仅有斜边擦过虾须或菜梗时，实面会比邻近顶点估算的高度高出一截。
        # 试下一个低位，不让整份配料被这一个接触点架空。
        for _, cx, cy, dx, dy, level in sorted(positions):
            placed = [[(cx+u, cy+v, z+dx*u+dy*v) for u, v, z in p.verts] for p in parts]
            lift = max(self.bed.support(verts, ((a, c, b) for a, b, c in p.faces))[0]
                       for p, verts in zip(parts, placed))
            if lift-level < .42:
                break
        # 散落的小料碰到陡边或虾须时会滚开，只在重心下方有支撑处留下。
        if max_gap and lift-max(0., self.top(cx, cy)) > max_gap:
            del self.k.parts[first:]
            return
        for p, verts in zip(parts, placed):
            p.verts = [(u, v, z+lift) for u, v, z in verts]
            self.bed.add(p)
            self.top.add(p)


def _aromatics(wok, rng):
    k = wok.k
    for i in range(28):
        a = rng.random()*tau
        r = 7.48*rng.uniform(.25, 1.)**.54
        x, y = r*cos(a), r*sin(a)
        if i % 3:
            with wok.toss(x, y, a+rng.uniform(-2., 2.), rng.uniform(.8, 1.18)):
                k.tube("青芹段", [(-1.2, -.04, .03), (.03, .09, -.06), (1.28, .11, .06)],
                       [.197, .23, .182], lambda u, v, z:
                       k.mix("318117", "ccde41", .54+.23*u+.28*z), sides=7, rough=.21)
        else:
            with wok.toss(x, y, a, rng.uniform(.8, 1.06), max_gap=.66):
                k.ell("蒜瓣", (0., 0., 0.), (.74, .56, .41), lambda u, v, z:
                      k.mix("bb5008", "ffed9a", .68+.49*z-.42*u), 8, 5, rough=.21)


def _finish(wok, rng):
    k = wok.k
    # 局部沾上炒过的豆瓣酱，虾的叠甲和藕片的浅色切面仍能透出来。
    for p in k.parts:
        if p.name in ("带头对虾", "藕片", "花蕾", "花梗", "煎午餐肉", "煎土豆片"):
            for i, (x, y, z) in enumerate(p.verts):
                sear = sin(8*x+3*y-11*z)*cos(19*y+3*z-7*x)
                tint = p.colors[i]
                if p.name == "带头对虾":
                    tint = k.mix(tint, "ffe392", (tint[1]-90.)*.013)
                p.colors[i] = k.mix(tint, "85200a", .06+.78*max(0., sear)**3)
    for i in range(164):
        a, r = rng.random()*tau, 7.9*rng.random()**.56
        x, y = r*cos(a), r*sin(a)
        if wok.top(x, y) < 1.15:
            continue
        with wok.toss(x, y, rng.random()*pi, rng.uniform(.85, 1.12), max_gap=.21):
            if i % 3:
                k.ell("白芝麻", (0, 0, 0), (.161, .087, .049), "ffedbc", 6, 3, rough=.39)
            else:
                k.ell("花椒", (0, 0, 0), (.145, .132, .116), lambda u, v, z:
                      k.mix("320908", "ac3917", .55+4*z-3*v), 5, 3, rough=.27)


def mala_pot(k: Kitchen):
    wok, rng = _Wok(k), Random(913)
    for radius, count, offset in ((6.62, 12, .09), (3.33, 6, .31), (0., 1, -.8)):
        for i in (*range(0, count, 2), *range(1, count, 2)):
            a = offset+tau*i/count+rng.uniform(-.04, .04)
            with wok.toss(radius*cos(a), radius*sin(a), a+rng.uniform(1.26, 1.81), rng.uniform(.9, 1.03)):
                _slice(k, i % 3 == 1)

    _aromatics(wok, Random(117))
    for x, y, angle in ((-6.1, .42, 1.1), (1.2, -5.9, .82), (4.6, 2.2, -.72)):
        with wok.toss(x, y, angle, 1.08):
            _ear(k, rng.random()*tau)
    for i in range(13):
        a = i*2.4
        r = rng.uniform(2.2, 7.06)
        with wok.toss(r*cos(a), r*sin(a), a+rng.uniform(-2., 2.), rng.uniform(.82, 1.1)):
            if i % 2:
                _pepper(k)
            else:
                _garlic_leaf(k)

    for x, y, angle, size in ((-5.4, 2.7, 3.04, .98), (3.3, 5.7, .41, .87),
                              (5.45, -2.8, -.4, .94), (-1.98, -5., -2., .86),
                              (.1, 1.4, .87, .91)):
        with wok.toss(x, y, angle, size):
            _floret(k, dry=True)

    # 藕片斜靠，留出能看穿的刀口。
    for x, y, angle, size, root in (
        (-4.55, -.31, 1.46, .86, False), (1.1, 1.86, .28, 1., True),
        (-1.05, 4.31, 3.66, .86, False), (4.65, 3.16, -1.5, .95, True),
        (4.56, -.57, .73, .90, False), (-4.45, -3.93, .80, .98, True),
    ):
        with wok.toss(x, y, angle, size, lean=.47 if root else .13):
            if root:
                _lotus(k)
            else:
                _prawn(k)

    for x, y, angle in ((-6.45, 1.26, 1.8), (-4.53, -5.88, .31), (-2.62, -.26, -1.32),
                        (-.31, .04, .76), (3.38, -6.47, 2.6), (6.82, .45, 1.4),
                        (3.9, 5.33, .42), (-2.88, 5.15, -.82), (3.24, 1.42, .23),
                        (-6.86, -2.71, -1.24), (5.48, -3.7, 1.37), (-3.2, 3.62, .98),
                        (-.45, -3.2, .48), (5.64, 2.33, -.45)):
        with wok.toss(x, y, angle, (rng.uniform(1.06, 1.47), 1.04, 1.)):
            _pepper(k)
    for x, y, angle in ((-1.24, 1.32, .17), (5.76, -1.62, 1.32), (-4.57, 3.26, -.73)):
        with wok.toss(x, y, angle, .89):
            _stem(k, k.rng)
        for side in (-1, 1):
            with wok.toss(x+side*.84, y+side*.44, angle+1.32*side, rng.uniform(.86, 1.12)):
                _leaf(k, k.rng)
    with wok.toss(.2, -4.42, 2.56, .98, lean=.42):
        _prawn(k)
    for x, y, angle in ((.18, -6.59, -.34), (-5.85, -2.42, -1.21), (-.85, -6.19, 2.11)):
        with wok.toss(x, y, angle, .91):
            _leaf(k, k.rng)
    _finish(wok, rng)
