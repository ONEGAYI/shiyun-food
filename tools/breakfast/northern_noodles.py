"""牛肉清汤里的二细与麻辣红汤小面。水面 z = 0，单位为厘米。"""
from math import cos, exp, hypot, sin, sqrt, tau

from chow_mein import _rest
from flower_sides import _settle
from glazed_meats import _loft
from kitchen import Kitchen
from noodler import _Surface, _bend, _scallion
from wok_favorites import _land, _peanut


def _broth(k, radius, spicy):
    depth = 6.1 if spicy else 6.4
    k.bowl(2*radius, depth)
    if not spicy:
        # 牛肉面碗口换青花细线。
        for part in k.parts[1:]:
            part.colors = [k.mix("173568", "4075a0", .4+.32*sin(2*x+y)) for x, y, z in part.verts]

        # 在前腹与外沿之间画一带青花水波，色带贴着碗腹，不另加凸纹。
        def pattern(u, v):
            a = tau*u
            z = -1.58+1.20*v+.122*sin(20*a)
            # Kitchen.bowl 外腹在 -0.278d 到 -0.071d 间从 .94r 放至 .985r。
            r = radius*(.94+.045*(z/depth+.278)/.207)+.012
            return r*cos(a), r*sin(a), z

        def blue(x, y, z):
            ink = .28+.23*cos(2.6*x+.4*y)+.16*sin(3.57*y-x)
            return k.mix("10376b", "5483aa", ink)

        for base, height in ((0, .09), (.25, .28), (.67, .08)):
            k.grid("青弦纹 · 水波", 192, 1,
                   lambda u, v: pattern(u, base+height*v), blue, rough=.26)
    rim = .922*radius

    def surface(u, v):
        r = rim*(1-v)
        x, y = r*cos(tau*u), r*sin(tau*u)
        return x, y, .07*(1-v)**55 + .013*sin(2*x+y)*cos(2*y-x)

    def stock(x, y, z):
        edge = (hypot(x, y)/rim)**6
        ripple = .14*sin(.88*x-1.4*y)+.096*cos(2.3*x+y)+.1*sin(4*x-3*y)
        oil = k.mix("710b02", "ff4c05", .41+ripple+.41*edge+2*z)
        if spicy:
            return k.mix("630803", oil, .72+.31*sin(.7*y+.4*x)+1.6*z)
        # 辣油沿着舀入汤面的方向铺开，外侧仍能看到透亮的清汤。
        clear = k.mix("ab6617", "ffeb9c", .65+ripple+.33*edge)
        return k.mix(clear, oil, .1-.73*x+.08*y+.34*sin(1.3*y)+ripple)

    k.grid("汤底 · 麻辣红汤" if spicy else "汤底 · 牛肉清汤",
           64, 19, surface, stock, rough=.13)
    rand = k.rng.uniform
    for _ in range(71):
        angle, r = rand(0, tau), rand(.51, .955)*rim
        x, y, size = r*cos(angle), r*sin(angle), rand(.075, .202)
        color = k.mix("9b1001", "ffe36b", rand(.1, .98))
        k.ell("红油花", (x, y, 0), (size, .89*size, .039), color, seg=7, rings=3, rough=.10)


def _lay_over(top, path, radius):
    # 让整束面跨过下面的面，向两端逐渐没入汤里；先弯中心线再套圆截面。
    heights = [max(0, top(x, y)-.019)+radius for x, y, _ in path]
    # 面之间常在两个采样点的中点交叉，沿中点也探一遍支撑高度。
    for i, ((x, y, _), (u, v, _)) in enumerate(zip(path, path[1:])):
        h = top((x+u)/2, (y+v)/2)+radius-.044
        heights[i] = max(heights[i], h)
        heights[i+1] = max(heights[i+1], h)
    for step in (1, -1):
        indices = range(1, len(path)) if step == 1 else range(len(path)-2, -1, -1)
        for i in indices:
            x, y, _ = path[i]
            u, v, _ = path[i-step]
            heights[i] = max(heights[i], heights[i-step]-.43*hypot(x-u, y-v))
    for _ in range(3):
        heights[1:-1] = [max(b, .28*a+.44*b+.28*c)
                         for a, b, c in zip(heights, heights[1:], heights[2:])]
    for j, (x, y, _) in enumerate(path):
        h = heights[j]
        distance = min(j, len(path)-1-j)
        reach = min(1., distance/(2.12+1.76*h))
        path[j] = (x, y, h-(h+.24)*(1.-reach)**2)


def _bundle(k, top, count, knots, spicy):
    """面束顺着筷子松开的方向折返；过弯时内侧收窄，外侧散开。"""
    rand = k.rng.uniform
    for i in range(count):
        phase = rand(0, tau)
        radius = rand(.125, .143) if spicy else rand(.183, .204)
        offset = (i-(count-1)/2)*2.13*radius
        trail = []
        for j, (x, y) in enumerate(knots):
            a, b = knots[max(0, j-1)]
            c, d = knots[min(len(knots)-1, j+1)]
            shift = (offset*(1+.13*cos(j+phase))+rand(-.11, .11))/hypot(c-a, d-b)
            trail.append((x-shift*(d-b), y+shift*(c-a)))
        path = []
        line = _bend(trail, .59 if spicy else .47)
        for j, (x, y) in enumerate(line):
            t = j/(len(line)-1)
            wave = .09*sin(.8*j+phase)
            x += .136*cos(.92*y+.62*x+phase)
            y += .153*sin(1.18*x-.52*y+phase)
            # 清汤中面束浸在水下，两端没入汤里；小面则真实叠落成丘。
            h = 0. if spicy else .12+wave+.052*sin(.47*j+i)-.54*(2*t-1)**8
            path.append((x, y, h))
        radii = [radius*(1+.05*sin(.77*j+phase)) for j in range(len(path))]
        if spicy:
            _lay_over(top, path, radius)
        strand = k.tube("碱水细面" if spicy else "二细拉面", path, radii, "ffedb0", sides=6, rough=.23)
        top.add(strand)
        dark, light = ("aa2604", "ffe8a1") if spicy else ("dca14d", "fff7c5")
        strand.colors = [k.mix(dark, light, .28+.68*z+.12*sin(.84*x-1.51*y+phase))
                         for x, y, z in strand.verts]


def _beef(k):
    # 刀口薄而宽，卤过的外皮深棕。白筋横穿肌束，脂边沿一侧断续分布。
    phase = k.rng.uniform(0, tau)
    rows = [(0, -.32), (.89, -.29), (.98, -.23), (1, -.08), (.97, -.02)]
    rows += [(i/16, 0) for i in range(15, -1, -1)]

    def cut(a, row):
        r, h = row
        ripple = .058*sin(3*a+phase)+.045*sin(6*a-.84)+.028*cos(11*a+phase)
        d = r*(1+ripple)/(cos(a)**4+sin(a)**4)**.25
        x, y = 2.17*d*cos(a), 1.4*d*sin(a)
        y += .12*sin(x+phase)
        grain = sin(8*x+2*y+phase)*cos(3*y-1.8*x)+.58*cos(11*y-3*x)
        sinew = exp(-65*(y-.27*sin(1.7*x+phase)-.12*x)**2)
        sinew += .77*exp(-68*(x+.23*sin(2*y+phase)-.36*y-.8)**2)
        fat = max(0., 4*(-y-.99)+.46*sin(3*x+phase))
        red = k.mix("562717", "e8a179", .56+.31*grain+.12*sin(3*y+phase))
        tone = k.mix(red, "ffe7b7", .93*sinew+.92*fat)
        color = k.mix(tone, "693012", max(0., -.12-3.5*h)+max(0., 7*(r-.9)))
        z = h + .085*sin(2*x+phase)+.06*sin(4*y-x)+.019*grain + .105*r*r
        return (x, y, z), color

    return _loft(k, "熟牛肉片", 30, rows, cut, .29)


def _radish(k):
    # 萝卜先对剖再切薄片，弧形外沿和直刀口不能都磨成圆形。
    rows = ((0, -.24), (.93, -.24), (1, -.17), (1, -.04), (.97, 0), (.83, .02), (0, .02))

    def cut(a, row):
        r, h = row
        x, y = 1.86*r*cos(a), 1.86*r*max(-.48, sin(a))
        tint = k.mix("d5b574", "fffee6", .92+.92*h-.19*r+.076*cos(3*x+y))
        return (x, y, h+.037*x*x), tint

    return _loft(k, "白萝卜片", 22, rows, cut, .18)


def _scatter(k, count, cx, cy, width, depth):
    for _ in range(count):
        a, r = k.rng.uniform(0, tau), sqrt(k.rng.random())
        yield cx+width*r*cos(a), cy+depth*r*sin(a)


def _chilli(k, top, count, cx, cy, width, depth):
    rand = k.rng.uniform
    for x, y in _scatter(k, count, cx, cy, width, depth):
        size = rand(.09, .24)
        color = k.rng.choice(("862006", "c52c04", "5a1102", "f9b627"))
        piece = k.ell("油辣子", (x, y, 0), (1.27*size, size, .61*size), color, seg=6, rings=3,
                      rot=(.32, rand(-.62, .55), rand(0, tau)), power=.53, rough=.22)
        _rest(top, piece)


def lanzhou_noodles(k: Kitchen):
    _broth(k, 10.3, spicy=False)
    top = _Surface()
    for count, bends in (
        (4, [(-6.42, -2.2), (-4.4, -7.8), (.3, -7.9), (4.4, -4.6), (2.3, -2.8)]),
        (4, [(-5.1, -1.8), (-2.6, -5.8), (.5, -5.5), (3.3, -1.6), (6.6, -2.4), (5.8, -5.1)]),
        (3, [(-4, 2), (-3.1, -2.5), (-.3, -4.3), (2.1, -.7), (4.2, 1.4)]),
        (4, [(1.1, -6.8), (6.1, -6.1), (7.5, -1.6), (3.8, .4), (1.2, -1.9)]),
        (3, [(-4.8, 4.1), (-2.6, 7.5), (3.3, 7.8), (5, 4.9), (1.5, 3.5)]),
        (3, [(-7.1, 1.2), (-4, 3.6), (-1.9, 2.7), (.9, .4), (3.2, 2.5)]),
    ):
        _bundle(k, top, count, bends, spicy=False)
    for x, y, angle, scale in ((6.56, 1.7, -1.14, .91), (5.36, 3.9, -.68, 1.03),
                               (4.41, 2.02, -.51, .82)):
        with k.place((x, y, 0), (.14, .02, angle), scale):
            piece = _radish(k)
        _settle([piece], top, 8.92, True)
    for x, y, angle, scale in ((-3.53, 4.26, .31, .97), (-4.73, 2.32, .58, 1.06),
                               (-5.34, .32, .52, .91), (-3.98, -.82, .25, 1.07),
                               (-2.17, 1.43, -.24, .99)):
        with k.place((x, y, 0), (.24, -.04, angle), scale):
            piece = _beef(k)
        _settle([piece], top, 8.92, True)
    _chilli(k, top, 39, -1.4, -1.76, 2.75, 1.2)
    rand = k.rng.uniform
    for n, cx, cy, width, depth in ((34, .93, 1.82, 2.05, 2.37), (43, 1.34, .95, 5.84, 5.72)):
        for x, y in _scatter(k, n, cx, cy, width, depth):
            green = k.rng.choice(("11762a", "59aa20", "80c433", "216522", "cbe284"))
            with k.place((x, y, 0), (rand(-.54, .6), .22, rand(0, tau))):
                sprout = k.ell("蒜苗段", (0, 0, 0), (rand(.26, .47), rand(.17, .26), .137),
                               lambda a, b, c: k.mix(green, "f1ffb8", .12+.74*a+.37*c),
                               seg=7, rings=4, power=.38, rough=.29)
            _rest(top, sprout)


def _green(k, top, distance, angle, sweep):
    # 叶梗沿碗壁弯下去；中脉浅绿，两边薄叶顺弯势起皱。
    phase = k.rng.uniform(0, tau)

    def leaf(a, t):
        open_leaf = min(1., max(0., 4*(t-.29)))
        width = (.62+.51*open_leaf+.15*cos(9*t))*min(1., 8*t, 7*(1-t))
        edge = width*cos(a)
        r = distance - edge*(1+.14*open_leaf*sin(23*t+phase)) + .17*sin(6*t+phase)
        theta = angle+t*sweep
        rib = exp(-15*edge*edge)
        h = (.48-.37*open_leaf+.08*rib)*width*sin(a)
        h += edge*edge*(.24+.17*sin(16*t)) + .161*sin(23*t+phase)*edge
        green = k.mix("04341b", "75c425", .18+.57*rib+.24*cos(31*t+edge)+.18*cos(11*edge))
        stalk = k.mix("40ac12", "edffb3", .54+.26*cos(11*edge)+.13*sin(12*t))
        return (r*cos(theta), r*sin(theta), h), k.mix(stalk, green, open_leaf)

    piece = _loft(k, "烫青菜", 16, [i/22 for i in range(23)], leaf, .21)
    _settle([piece], top, 8.15, True)


def chongqing_noodles(k: Kitchen):
    _broth(k, 9.4, spicy=True)
    top = _Surface()
    for d, a, sweep in ((6.47, -.19, 1.49), (6.02, 1.21, 1.35), (5.28, .13, 1.27)):
        _green(k, top, d, a, sweep)
    for count, bends in (
        (3, [(-5, 2), (-6, -3), (-1, -5), (3, -4), (5, -1)]),
        (4, [(-5.5, -5), (-1.84, 2.78), (3.4, 2), (3.6, .5), (-.9, -2.7)]),
        (5, [(-2, -6), (.5, -2), (1.3, 2.5), (-3, 3), (-4, 1.7)]),
        (4, [(-5, 4), (-6.6, .8), (-3.6, -3.6), (1, -3), (4, 1), (5, -.5)]),
        (4, [(-2, -4.8), (3, -6.3), (6.5, -3.2), (5, 1), (1, .2), (2, -2)]),
        (5, [(-5.7, -2), (-3, -6.5), (1, -6.3), (2.6, -3.8), (.7, -.4), (-3.1, 2.4)]),
        (3, [(-6.6, -1.8), (-5.4, 3.7), (1.1, 2.6), (4.5, -1.4), (4.1, -4.7)]),
        (4, [(-5.7, 1.2), (-2, -2), (.5, -.5), (3.6, 3.6), (5.24, -.71)]),
        (4, [(-5.1, -3.7), (-5.4, 1.2), (-.2, 3.7), (4.6, .5), (5.9, -3.1)]),
        (4, [(-3.3, 2.8), (-4.56, -2.1), (-2.7, -3.5), (1.2, -3.5), (4.7, -1.1)]),
        (4, [(-5, 2.2), (-1.6, -.4), (-.3, -3.7), (2.6, -2.9), (4.6, -5.3)]),
        (3, [(-6.5, -.5), (-3.6, -4.5), (.7, -4.2), (3.1, -.5), (1.6, 1.6)]),
        (3, [(-4., -4.8), (.1, -3.37), (.89, .22), (2.68, 1.4), (4.24, .3)]),
        (4, [(-6.9, -3.3), (-2.1, 1.8), (1, 1.1), (3., -2.1), (6.3, -3.8)]),
    ):
        _bundle(k, top, count, bends, spicy=True)
    rand = k.rng.uniform
    for x, y in _scatter(k, 42, .68, -.29, 2.94, 1.8):
        size = rand(.14, .29)
        dark = k.rng.choice(("2c1706", "5a2208", "372009"))
        with k.place((x, y, 0), (.21, rand(-.6, .72), rand(0, tau))):
            sprout = k.ell("芽菜", (0, 0, 0), (1.47*size, size, .83*size),
                           lambda a, b, c: k.mix(dark, "ab671e", .31+1.4*a+.93*c),
                           seg=6, rings=4, rough=.29, power=.44)
        _rest(top, sprout)
    _chilli(k, top, 62, .38, -1.03, 3.4, 1.69)
    for x, y in _scatter(k, 13, 1.38, -.43, 2.65, 2.1):
        with k.place((x, y, 0), (.18, rand(-.57, .58), rand(0, tau)), rand(.58, .89)):
            _peanut(k)
        _land(k, -1, top, drift=.34)
    for x, y in _scatter(k, 25, -1.42, .35, 2.73, 2.14):
        _scallion(k, k.rng, x, y, 0., rand(.21, .35), rand(.06, 1.18))
        _land(k, -1, top, drift=.25)

    # 辣子和椒籽有些已被面带进汤里，有些沾在拢起的面束上。
    for x, y in _scatter(k, 39, .08, -.6, 7.58, 6.66):
        color = k.rng.choice(("ffc968", "5b1001", "8f1904", "ffedbd"))
        piece = k.ell("辣椒籽", (x, y, 0), (.116, .084, .044), color,
                      seg=5, rings=3, rot=(.05, rand(-.32, .5), rand(0, tau)), rough=.29)
        _rest(top, piece)
