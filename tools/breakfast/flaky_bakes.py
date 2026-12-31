"""弯月可颂与葡式蛋挞。酥层、刀口与内馅接在同一张表皮上，单位厘米。"""
from math import cos, pi, sin, sqrt, tau
from random import Random


class _Pastry:
    def __init__(self, k):
        self.k = k
        self.verts, self.faces, self.colors = [], [], {}

    def point(self, xyz, color):
        self.verts.append(xyz)
        self.colors[xyz] = color
        return len(self.verts)-1

    def join(self, a, b, *, reverse=False, loop=True):
        for i in range(0 if loop else 1, len(a)):
            quad = (a[i-1], a[i], b[i], b[i-1])
            self.faces.append(quad[::-1] if reverse else quad)

    def bake(self, name, rough):
        self.k.mesh(name, self.verts, self.faces, lambda *p: self.colors[p], rough=rough)


def _plate(k, dark=False):
    # 浅翻沿不挡住刀口；青釉内壁与素瓷分别衬出挞心和烤壳。
    radius = 9.95 if dark else 10.2
    profile = [(0, -.58), (.38, -.58), (.4, -.82), (.44, -.82), (.455, -.56),
               (.86, -.38), (.95, -.25), (.983, -.03), (1., .42), (.996, .55),
               (.986, .61), (.98, .595), (.975, .55), (.96, .29), (.945, .10),
               (.925, 0.), (.64, 0.), (.36, 0.), (0., 0.)]
    glazes = ("193543", "35606a") if dark else ("d6dfd9", "fff9ee")

    def glaze(x, y, z):
        d = sqrt(x*x+y*y)
        t = .64+.14*sin(d*3.33)+.11*cos(.62*x-.53*y)+.08*cos(d*17)
        color = k.mix(*glazes, t)
        return k.mix(color, "e6b26b" if dark else "507178", (z-.54)*17)

    k.lathe("青釉 · 点心碟", [(radius*r, z) for r, z in profile], glaze, seg=76, rough=.28)


def _flakes(k, sites):
    for x, y, angle, size in sites:
        with k.place((x, y, 0), (0, 0, angle), size):
            flake = _Pastry(k)
            base, top = [], []
            for u, v in ((-1., -.4), (.46, -.58), (1., 0.), (.23, .48), (-.71, .24)):
                base.append(flake.point((u, v, 0.), "b45212"))
                top.append(flake.point((u, v, .16+.32*u*u), k.mix("f7971c", "ffe496", k.rng.random())))
            flake.join(base, top)
            flake.faces.extend((top, base[::-1]))
            flake.bake("酥屑", .39)


def _gold(k, heat):
    honey = k.mix("ffe28a", "f9a634", heat*2.4)
    caramel = k.mix(honey, "c0570d", (heat-.36)*2.25)
    return k.mix(caramel, "73300c", (heat-.79)*3.4)


# 一圈酥皮从鼓面过渡到斜搭的薄片。依次为沿卷身的位置、鼓起量和火色。
_LAP = (
    (0., -.18, .73), (.07, -.10, .34), (.15, .01, .32), (.25, .07, .46),
    (.36, .11, .55), (.47, .15, .61), (.56, .18, .65), (.62, .20, .72),
    (.65, .11, .81), (.69, .08, .27), (.735, .12, .48), (.77, .015, .66),
    (.81, .01, .08), (.85, .045, .38), (.89, -.07, .58), (.93, -.06, .11),
    (.966, -.095, .49),
)
_BELLY = 5.28
_AROUND = 56


def _roll(p, side, cut):
    """从卷心沿弯月向一角收尖。上层包得宽，转到朝前的一面逐渐收成三角。"""
    angle = 1.94 if cut else (2.02 if side < 0 else 1.84)
    knots = (0., .23, .474, .67, .875, 1.) if side < 0 else (0., .179, .51, .723, .885, 1.)
    rng = Random(283 if cut else 784)
    phase = 1.23 if cut else .37

    def hoop(u, lift, heat):
        row = []
        for i in range(_AROUND):
            a = tau*i/_AROUND
            up, out = sin(a), cos(a)
            grain = .04*sin(13*a-18*side*u+phase)+.031*cos(23*a+15*u)
            curl = (.078*out+.027*up+.025*sin(2*a+phase+7*side*u)+.009*sin(7*a+15*u))
            sweep = u+curl*min(1., u/.195)*(1-u)*(.94+1.95*u)
            theta = side*angle*sweep
            taper = (1-.69*u**1.38)*sqrt(1-u**9)
            blister = rng.random()**7
            puff = (.075*sin(4*a+10*side*u+phase)+.036*cos(7*a-11*u)+grain+.10*blister)
            # 薄片有时贴住鼓面，有时翘起，把层纹打断。
            reveal = .78+.22*sin(4*a+19*side*u)+.16*sin(7*a-14*u)
            w = 2.98*taper+(lift*reveal+puff)*sqrt(taper)
            r = _BELLY+w*out*(1-.075*up)
            h = 1.70*w*max(0., (up+.78)/1.78)+18*max(0., u-.88)**2
            x, y = r*sin(theta), r*cos(theta)
            if cut:
                x += .17*(h-2.1)*max(0., 1-u/.29)**2
            baked = (.45+(heat-.52)*reveal+.10*up+.25*u**4+.12*sin(3*a+27*side*u+phase)
                     + 1.7*grain+.065*cos(9*a-61*u)+rng.uniform(-.12, .12)-.23*blister)
            row.append(p.point((x, y, h), _gold(p.k, baked)))
        return row

    last = None
    for j, (a, b) in enumerate(zip(knots, knots[1:])):
        # 中间从同一片鼓面延展到两翼；极小的尖端只留一道折边。
        for t, lift, heat in (_LAP[4:] if j == 0 else _LAP[::2] if j == 4 else _LAP):
            u = b*(t-.36)/.64 if j == 0 else a+(b-a)*t
            row = hoop(u, lift, heat)
            if last is None:
                first = row
            else:
                p.join(last, row, reverse=side < 0)
            last = row
    tip = p.point((side*_BELLY*sin(angle), _BELLY*cos(angle), .32), "85320a")
    p.join(last, [tip]*len(last), reverse=side < 0)
    return first


def _honeycomb(p, edge):
    """沿横断面的卷层分格，每孔共享薄壁，孔底向后凹，不用重叠小球。"""
    rng = Random(995)
    n = len(edge)
    outline = [p.verts[i] for i in edge]

    def point(y, z, depth, color):
        return p.point((.17*(z-2.1)+depth, y, z), color)

    def circle(r, color):
        row = []
        # 绕偏低的卷心旋进，避免从中心到表皮连成笔直的辐条。
        turn = .65*(1-r)**1.4
        for i, (_, y, z) in enumerate(outline):
            a = tau*i/n
            wave = .14*cos(3*a+4*r)+.09*sin(5*a-9*r)+.04*sin(11*a+6*r)
            t = r*(1+(1-r)*wave)
            dy, dz = (y-_BELLY)*t, (z-2.08)*t
            row.append(point(_BELLY+dy*cos(turn)-dz*sin(turn), 2.08+dz*cos(turn)+dy*sin(turn),
                             rng.uniform(-.012, .009), color))
        return row

    for r, color in ((.982, "d98731"), (.958, "ffe799"), (.94, "dc9753"), (.914, "fff2cc")):
        inner = circle(r, color)
        p.join(edge, inner, reverse=True)
        edge = inner

    def cell(a, b, outer, inner):
        loop = [outer[i % n] for i in range(a, b+1)]
        loop += [inner[i % n] for i in range(b, a-1, -1)] if len(inner) > 1 else inner
        y, z = (sum(p.verts[i][j] for i in loop)/len(loop) for j in (1, 2))
        # 卷层弯曲处，孔心要能直视每条边；否则在折弯处添一片隔膜。
        for i, idx in enumerate(loop):
            _, v, w = p.verts[loop[i-1]]
            _, s, t = p.verts[idx]
            if (s-v)*(z-w)-(t-w)*(y-v) < .002 and b-a > 1:
                mid = (a+b)//2
                cell(a, mid, outer, inner)
                cell(mid, b, outer, inner)
                return
        deep = rng.uniform(.115, .225)
        shade = p.k.mix("f3cb83", "cb873c", 5.2*deep-.34)
        last = loop
        for size, depth, tint in ((.88, .15, "ffe4aa"), (.55, .67, shade)):
            throat = []
            for i in loop:
                _, v, w = p.verts[i]
                throat.append(point(y+size*(v-y), z+size*(w-z), deep*depth, tint))
            p.join(last, throat, reverse=True)
            last = throat
        bottom = point(y, z, deep, p.k.mix(shade, "985725", .43))
        p.join(last, [bottom]*len(last), reverse=True)

    # 各层隔膜错位，外圈多而窄，越靠卷心越疏。
    for r, count in ((.75, 21), (.585, 17), (.396, 14), (.204, 9), (0., 5)):
        inner = circle(r, "fff3d6") if r else [point(_BELLY, 2.08, 0., "fff5d8")]
        offset = rng.randrange(n)
        cut = [offset+round(n*(j+rng.uniform(-.31, .31))/count) for j in range(count)]
        for a, b in zip(cut, cut[1:]+[cut[0]+n]):
            cell(a, b, edge, inner)
        edge = inner


def croissant(k):
    _plate(k)
    with k.place(rot=(0, 0, .11)):
        with k.place((-.24, .77, 0.), (0, 0, .37), .96):
            bun = _Pastry(k)
            _roll(bun, -1, False)
            _roll(bun, 1, False)
            bun.bake("牛角包 · 整只", .32)
        with k.place((-1.41, -6.06, 0.), (0, 0, .955), .895):
            with k.place((0., -_BELLY, 0.)):
                half = _Pastry(k)
                _honeycomb(half, _roll(half, 1, True))
                half.bake("牛角包 · 切开", .35)
        _flakes(k, [(-5.33, -5.45, .5, .28), (-5.04, -5.82, -.8, .17),
                    (-4.08, -6.17, -.32, .32), (-3.6, -6.55, .36, .15),
                    (-2.93, -6.81, -.7, .19), (.34, -8.23, -.02, .27),
                    (1.56, -7.88, .67, .12), (-1.54, -.28, .32, .21)])


# 鼓泡先在几处连片变焦，边缘零星的小泡后上色。三只挞各有自己的火候。
_BLISTERS = (
    ((-.95, .71, 1.34, .93), (-.23, .95, 1.04, .53), (1.51, 1.21, .34, .28),
     (2.11, -.75, .49, .72), (.34, -1.8, .65, .34), (-1.68, -1.21, .36, .5)),
    ((-1.68, -1.18, .84, .64), (-1.67, .27, .41, .76), (.95, -.36, .76, .77),
     (1.15, .98, 1.03, .56), (-.13, 1.96, .68, .46), (1.88, -1.56, .48, .35)),
    ((-.98, .93, 1.24, .73), (-1.92, .54, .58, .34), (-.41, 1.67, .9, .61),
     (1.12, .53, .41, .44), (1.56, 1.36, .91, .68), (1.27, 2.34, .28, .31)),
)


def _custard(k, x, y, batch):
    """用同一阵鼓泡同时控制高度、琥珀色晕边和最深的焦皮。"""
    r = sqrt(x*x+y*y)
    wave = sin(3.7*x-1.2*y+batch)+.67*cos(4*y+3*x)+.36*sin(9*x-5*y)
    u = x+.15*sin(3.4*y+batch)+.084*cos(6*x+7*y)
    v = y+.14*cos(4*x+1.1*y)+.093*sin(9*y-3*x)
    d = min(((u-a)/w)**2+((v-b)/h)**2 for a, b, w, h in _BLISTERS[batch])
    bubble = max(0., 1.-d*.56)
    speck = sin(12*x-7*y)*cos(9*y+6*x)
    heat = bubble+.072*wave+.13*speck+.32*(r/3)**6
    gold = k.mix("ffe57a", "ffb31a", .39+.10*wave+.32*(r/3)**2)
    toast = k.mix(gold, "c6500f", 2.7*heat-.42)
    char = k.mix(toast, "421208", 3.18*heat-1.34)
    lift = .19*bubble+.048*wave+.072*speck*bubble-.14*bubble**6
    return 2.33+.107*(r/3)**3+lift, char


def _shell():
    # 由底足起，每一层上缘薄而亮，下方退回一道深色窄缝。
    wall = [(2.39, 0., .67), (2.51, .075, .56)]
    for i in range(6):
        r, h = .17*i, .363*i
        wall.extend([(2.64+r, .18+h, .49), (2.77+r, .31+h, .16),
                     (2.64+r, .39+h, .76)])
    # 挞心外上角至挞口的扇面让酥边逐层翻起，切开处不穿进挞心。
    lip = [(.18, .84, .35), (.27, .94, .13), (.34, .84, .76), (.44, 1.03, .45),
           (.54, 1.14, .29), (.62, 1.19, .68), (.694, 1.18, .82), (.77, 1.05, .38),
           (.85, 1.03, .20), (.92, .89, .77), (1., .86, .19), (1.08, .71, .65),
           (1.17, .62, .27), (1.265, .51, .63)]
    edge = [(2.95+d*cos(a), 2.16+d*sin(a), heat) for a, d, heat in lip]
    return wall, edge+[(3.02, 2.48, .52)]


def _tart_cut(p, crust, surface, pivot, base):
    """壳的两侧和底部都沿刀面折回。外缘接烤皮，内缘接嫩黄的挞液。"""
    top = [row[-1] for row in surface]+[row[0] for row in surface[-2::-1]]
    steps = len(top)-1

    def point(x, z, color, bulge=0.):
        return p.point((x, .38*(z-1.27)-bulge, z), color)

    def fill(a, b, color):
        x, _, z = p.verts[a]
        w = p.verts[b][0]-x
        return [a]+[point(x+w*i/steps, z, color) for i in range(1, steps)]+[b]

    layers = ((.14, "e89828"), (.36, "f7c953"), (.59, "d58930"),
              (.79, "fff2cd"), (1., "e7a649"))
    left, right = [[row[-1] for row in crust]], [[row[0] for row in crust]]
    for side, rows in ((-1, left), (1, right)):
        limit = p.verts[rows[0][pivot]][2]
        for t, color in layers:
            band = []
            for j, edge in enumerate(rows[0]):
                x, _, z = p.verts[edge]
                u = z/limit if j < pivot else 1.
                width = 2.11+.84*u
                h = .29+1.87*u
                band.append(point(x+t*(side*width-x), z+t*(h-z),
                                  p.k.mix(color, "9d5316", .32*p.k.rng.random()**4)))
            p.join(rows[-1], band, reverse=side < 0, loop=False)
            rows.append(band)

    last = base
    for j, (_, color) in enumerate(layers, 1):
        row = fill(left[j][0], right[j][0], color)
        p.join(last, row, loop=False)
        last = row

    def cream(x, z):
        shine = .22+.38*(z/2.4)+.15*sin(2.6*x+z)+.07*sin(7*x-10*z)
        return p.k.mix("ffd258", "fff9bd", shine)

    # 蛋奶凝成的一整块有轻微起伏，靠近底壳处颜色更浓。
    for j in range(1, pivot+1):
        a, b = left[-1][j], right[-1][j]
        w, _, z = p.verts[b]
        row = [a]
        for i in range(1, steps):
            x = w*(2*i/steps-1)
            mask = sin(pi*i/steps)*sin(pi*j/pivot)
            bulge = (.135+.042*sin(3*x+z)+.039*cos(2.8*z-2.4*x))*mask
            row.append(point(x, z, cream(x, z), bulge))
        row.append(b)
        p.join(last, row, loop=False)
        last = row

    # 上皮薄，沿真实的焦斑和鼓泡逐列收口。
    for j in range(len(layers)-1, 0, -1):
        t = layers[j-1][0]
        row = [left[j][-1]]
        for i in range(1, steps):
            x, _, z = p.verts[top[i]]
            w = x+t*(2.95*(2*i/steps-1)-x)
            h = z+t*(2.16-z)
            row.append(point(w, h, p.k.mix(cream(w, h), "ffa51c", (1-t)**3)))
        row.append(right[j][-1])
        p.join(last, row, loop=False)
        last = row
    p.join(last, top, loop=False)


def _tart(k, batch):
    cut = batch == 2
    p = _Pastry(k)
    angles = [tau*i/88 for i in range(45 if cut else 88)]
    phase = 2.14*batch

    def point(x, y, h, tint):
        if cut:
            y += .38*(h-1.27)*max(0., 1-y/3.5)**2
        return p.point((x, y, h), tint)

    wall, edge = _shell()
    crust = []
    for r, h, heat in wall+edge:
        row = []
        for a in angles:
            size = sin(a)**2 if cut else 1.
            wave = .042*sin(3*a+phase)+.028*cos(7*a-phase)+.016*sin(16*a+1.7*h)
            fleck = .76*cos(13*a+3.5*h)+.58*sin(28*a+4*h+phase)
            torn = sin(5*a+9*h+phase)+.54*cos(11*a-7*h)
            d = r+size*(.84*wave+.031*fleck+.044*torn)
            z = h*(1+size*(wave+.015*fleck+.013*torn))
            tone = heat+.165*fleck+.11*torn+k.rng.uniform(-.115, .115)
            row.append(point(d*cos(a), d*sin(a), z, _gold(k, tone)))
        if crust:
            p.join(crust[-1], row, loop=not cut)
        crust.append(row)

    surface = [crust[-1]]
    for j in range(21, -1, -1):
        row = []
        for a in angles:
            r = j*2.86/21
            x, y = r*cos(a), r*sin(a)
            h, color = _custard(k, x, y, batch)
            row.append(point(x, y, h, color))
        p.join(surface[-1], row, loop=not cut)
        surface.append(row)

    sole = crust[0]
    if cut:
        steps = 2*len(surface)-2
        base = [sole[-1]]+[point(2.39*(2*i/steps-1), 0., 0., "bb621d")
                           for i in range(1, steps)]+[sole[0]]
        _tart_cut(p, crust, surface, len(wall)-1, base)
        sole = sole+base[1:-1]
    center = point(0., 1. if cut else 0., 0., "a85516")
    p.join([center]*len(sole), sole)
    p.bake("葡式蛋挞 · 切开" if cut else "葡式蛋挞 · 整枚", .285)


def egg_tart(k):
    _plate(k, dark=True)
    with k.place(rot=(0, 0, .11)):
        for i, (x, y, a) in enumerate(((-4.38, .48, .76), (3.28, 3.37, -.23),
                                        (1.42, -5.56, -.36))):
            with k.place((x, y, 0), (0, 0, a)):
                _tart(k, i)
        _flakes(k, [(-3.42, -4.7, -.24, .29), (-3.78, -4.36, .41, .12),
                    (-2.63, -5.5, 1.18, .23), (-1.94, -6.33, -.31, .19),
                    (.04, -6.85, .45, .35), (.46, -6.68, -.23, .1),
                    (3.26, -7.39, .79, .32), (3.71, -7.16, -.94, .12)])
