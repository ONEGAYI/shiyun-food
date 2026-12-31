"""番茄蛋汤、酸辣汤、菌菇豆腐汤。以汤面为造型零点，尺寸为厘米。"""
from collections import defaultdict
from math import cos, floor, hypot, pi, sin, sqrt, tau
from random import Random

from simmered_dishes import _landing, _scallion, _signed


def _pour(k, name, dark, light, oil, clusters, scallions, thick=False):
    """汤面沿露出的食材微微上拱。水线下保留一层染过汤色的浅影。"""
    ingredients = k.parts[:]
    cells = defaultdict(list)
    for p in ingredients:
        for i, (x, y, z) in enumerate(p.verts):
            if -.24 < z < .25:
                cells[floor(x), floor(y)].append((x, y, z, p.colors[i]))
            p.colors[i] = k.mix(p.colors[i], light, min(.45, .32-2.3*z))

    radius = 8.15
    paint = {}

    def water(u, v):
        a, b = 2*u-1, 2*v-1
        x, y = radius*a*sqrt(1-b*b/2), radius*b*sqrt(1-a*a/2)
        rim = (hypot(x, y)/radius)**24
        wave = .48*sin(1.57*x+cos(y))+.24*cos(2.51*y-x)+.28*sin(3*y+1.9*x)
        base = k.mix(dark, light, .47+.34*wave+.28*rim+.19*(x*x+y*y)/radius**2)
        tint, shadow, lift = base, 0., 0.
        for i in range(floor(x-.72), floor(x+.72)+1):
            for j in range(floor(y-.72), floor(y+.72)+1):
                for px, py, h, col in cells.get((i, j), ()):
                    d2 = (x-px)**2+(y-py)**2
                    strength = 1-2.15*d2-2.4*abs(h)
                    if strength > shadow:
                        shadow, tint = strength, col
                    lift = max(lift, .16+h-1.35*d2)
        paint[x, y] = k.mix(base, tint, (.44 if thick else .62)*shadow)
        return x, y, .018*wave+.062*rim+(.23 if thick else .115)*lift

    soup = k.grid("汤底 · "+name, 56, 56, water, lambda x, y, z: paint[x, y],
                  wrap_u=False, rough=.16 if thick else .115)
    # 油珠顺着汤面浮动，扁弧边比中心颜色饱和。
    oil_level = _landing([soup])
    rng = Random(445+clusters)
    for _ in range(clusters):
        a, r = rng.random()*tau, rng.uniform(3.8, 7.05)
        for j in range(4):
            x, y = r*cos(a)+rng.uniform(-.36, .36), r*sin(a)+rng.uniform(-.36, .36)
            w = rng.uniform(.125, .24) if not j else rng.uniform(.04, .12)
            with k.place((x, y, 0)):
                drop = k.lathe("红油花" if thick else "香油花",
                               [(0, -.044), (w, -.012), (.93*w, .032), (0, .046)],
                               lambda u, v, z: k.mix(oil, light, .52*(1-hypot(u, v)/w)),
                               seg=7, rough=.095)
                oil_level(drop, .051)
    settle = _landing([soup, *ingredients])
    for x, y, n in scallions:
        for _ in range(n):
            dx, dy = rng.uniform(-.73, .73), rng.uniform(-.61, .61)
            settle(_scallion(k, rng, x+dx, y+dy, rng.uniform(.64, 1.1)), .062)

    k.bowl(17.6, 5.4)
    # 与紫菜蛋花汤的局部坐标一致：交付时水线位于原点上方 1 cm。
    for p in k.parts:
        p.verts[:] = [(x, y, z+1) for x, y, z in p.verts]


def _silk(k, rng, length, width):
    """淋蛋时先成薄片，转勺的水流把片尾抻长，两侧起卷、撕细。"""
    phase = rng.random()*tau
    arch = rng.uniform(.165, .23)

    def fold(u, v):
        a, t = tau*u, 2*v-1
        taper = (1-t*t)**.53
        b = cos(a)*taper
        frill = .23*sin(16*v+phase)+.18*sin(9*v-3*b+phase)+.14*cos(24*v-2*b)
        x = length*(v-.5)+.13*b
        y = (.31*sin(6*v+phase)+.115*cos(12*v-phase)
             + width*b*(.94-.34*t+frill))
        z = -.069+taper*(arch+.06*cos(13*v+3*b-phase)+.079*sin(5*b+8*v+phase))
        z += .075*b*b+.043*taper*_signed(sin(a), .68)
        return x, y, z

    def silk(x, y, z):
        return k.mix("ffbc29", "fffcdc", .53+.32*sin(4*x+7*y+phase)+.88*z+.22*cos(6*x-5*y))

    k.grid("绸蛋花", 10, 17, fold, silk, rough=.225)


def _egg_stream(k, rng, groups, size=1.):
    for x, y, angle, length in groups:
        with k.place((x, y, 0), (0, 0, angle)):
            _silk(k, rng, length, size*rng.uniform(.46, .78))
            with k.place((.31, -.67*size, -.018), (0, 0, rng.uniform(-.42, .41))):
                _silk(k, rng, length*rng.uniform(.65, 1.01), size*rng.uniform(.14, .35))


def _tomato(k, rng, length):
    # 软化后的瓣：保留薄红皮，籽囊处塌陷，两边翻出橙黄的筋。
    phase = rng.random()*tau
    outline = ((1., 0.), (.96, .23), (.71, .43), (.47, .45), (.18, .37),
               (-.06, .32), (-.31, .48), (-.68, .51), (-.9, .34), (-1., -.09),
               (-.81, -.56), (-.38, -.78), (.54, -.51))
    colors = {}

    def cut(u, v):
        i = round(u*len(outline))
        y, z = outline[i]
        a = 2*v-1
        r = (1-a*a)**.62
        pulp = max(0., 1-11*(abs(a)-.41)**2)
        wave = .085*cos(8*a+phase)+.04*sin(15*a+3*y)
        x = .5*length*a
        if 7 <= i <= 11:
            c = k.mix("bb1005", "ff2810", .5+.21*a+3*wave)
        else:
            c = k.mix("e51d05", "ff7533", .46+.42*y+2*wave)
            if i in (3, 4, 5):
                z -= .17*pulp
                c = k.mix(c, "ffbb3f" if i == 3 else "ce2906", pulp)
        p = (x, .36*length*y*r*(1+wave)+.47*a*a+.15*sin(4*a+phase),
             (z+wave+.09*sin(5*a+phase)*y)*r-.075)
        colors[p] = c
        return p

    k.grid("软番茄瓣", len(outline), 16, cut, lambda *p: colors[p], rough=.19)
    for j in (4, 5, 10, 12):
        x, y, z = cut(4/len(outline), j/16)
        k.ell("籽粒", (x, y, z), (.105, .061, .045), "ffc671", seg=6, rings=3,
              rot=(0, 0, phase+x), rough=.245)


def tomato_egg_soup(k):
    rng = Random(3307)
    for x, y, a, length, tilt in (
            (-4.82, -1.64, .91, 3.26, -.32), (-1.3, -3.76, -.45, 3.69, .1),
            (3.05, -2.39, .55, 3.43, -.34), (5.49, .22, 1.58, 2.84, .12),
            (3.14, 3.41, -.36, 3.54, -.23), (-.89, 4.47, 2.85, 2.72, .2),
            (-3.88, 2.33, 2.12, 3.22, -.18), (-1.56, .27, -.41, 3.44, -.23),
            (1.87, .43, 1.03, 2.53, .08), (.91, -5.84, -.1, 2.11, -.12)):
        with k.place((x, y, rng.uniform(-.125, .044)), (tilt, rng.uniform(-.12, .14), a)):
            _tomato(k, rng, length)
    _egg_stream(k, rng, (
        (-5.85, 1.22, 1.44, 3.64), (-4.16, -3.52, -.91, 3.21), (-2.2, -5.54, -.39, 3.34),
        (.97, -4.31, .58, 3.5), (3.92, -4., .87, 3.18), (5.11, -1.91, 1.09, 2.67),
        (6.12, 2.18, 2.17, 2.26), (3.09, 5., 2.49, 3.57), (-.17, 5.89, 3., 3.76),
        (-3.54, 4.3, -.45, 3.37), (-3.63, .85, 1.21, 3.58), (-2.18, -1.83, -.72, 3.88),
        (.61, -1.46, .25, 4.19), (3.64, 1.6, .78, 3.49), (.33, 2.67, 2.73, 4.09),
        (.15, .22, 1.19, 3.91)))
    _egg_stream(k, rng, ((-6.37, -1.09, 1.38, 3.54), (1.82, -6.29, .26, 2.99),
                         (6.58, -.19, -1.62, 3.5), (-2.7, 5.88, 3.47, 3.23),
                         (-.24, -2.94, -.31, 4.12), (-4.85, 3.41, 3.89, 3.12)), .58)
    _pour(k, "番茄汤", "b52b07", "ff8533", "e83d09", 16,
          [(-.31, .47, 8), (1.28, -.21, 4), (-3.63, 2.04, 3), (2.41, 3.8, 2),
           (3.57, -2.38, 3), (-1.82, -3.49, 2), (-5.38, -1.26, 2)])


def _strip(k, rng, name, length, width, depth, bend, dark, light):
    """改刀后的木耳翻出薄边。笋和胡萝卜顺纤维切，豆腐条保留较钝的断口。"""
    phase = rng.random()*tau
    lift = rng.uniform(.302, .42)
    ear = name == "木耳丝"

    def cut(u, v):
        a, t = tau*u, 2*v-1
        end = (1-t*t)**(.24 if ear else .08)
        twist = (.94 if ear else .21)*sin(7*v+phase)
        b, c = width*end*_signed(cos(a), .36), depth*end*_signed(sin(a), .36)
        x = length*(v-.5)
        y = bend*(.48*sin(6*v+phase)+.17*cos(11*v+phase))
        z = -.226+lift*(1-t*t)+.052*sin(10*v+phase)
        if ear:
            z += .062*cos(19*v-phase)+.98*b*b
        return x, y+b*cos(twist)-c*sin(twist), z+b*sin(twist)+c*cos(twist)

    k.grid(name, 8, 14 if ear else 10, cut,
           lambda x, y, z: k.mix(dark, light, .48+z+.14*cos(4*x-16*y+phase)), rough=.19)


def _cilantro(k, angle, scale):
    # 短梗从芡里斜挑出来，阔叶的侧缘分成几道圆缺。
    with k.place((-.21, .17, 0), (0, 0, angle), scale):
        def blade(u, v):
            a = tau*u
            lobes = max(0, sin(5*pi*v))**.66
            w = sin(pi*v)**.51*(.07+.72*v)*(.78+.55*lobes)
            x = 1.79*v+.17*w*cos(a)**2
            y = w*cos(a)+.14*sin(3*v)
            z = -.14+.64*sin(2.43*v)+.17*abs(y)+.042*sin(a)*sin(pi*v)
            return x, y, z

        k.grid("香菜叶", 10, 17, blade,
               lambda x, y, z: k.mix("175217", "a6ca30", .27+.19*x+.22*cos(9*y-x)),
               rough=.32)


def hot_sour_soup(k):
    rng = Random(316)
    # 切丝先分小绺入锅，随搅动在局部扇开。由笋、豆腐的暖白衬出黑木耳。
    cuts = [
        ("木耳丝", .215, .059, 1.15, "140f12", "602517"),
        ("笋丝", .14, .078, .25, "df923b", "ffdf91"),
        ("豆腐条", .214, .174, .09, "eeac69", "fff6cf"),
        ("胡萝卜丝", .125, .1, .55, "ec3002", "ffa11c"),
    ]
    for i, (x, y, angle) in enumerate((
            (-4.61, -1.24, 1.05), (-3.18, -3.45, -.52), (.21, -5.25, .31),
            (3.32, -3.67, .84), (5.41, -.66, 1.2), (4.71, 2.55, 2.31),
            (1.89, 4.62, .16), (-1.93, 4.56, -.74), (-4.82, 2.24, 1.92),
            (-2.51, .17, -.83), (.25, -2., .45), (2.66, .57, 1.02),
            (-.35, 2.18, -.33), (.13, -.17, 2.26))):
        with k.place((x, y, 0), (0, 0, angle)):
            order = [0, 1, 2, 3, i%3]
            rng.shuffle(order)
            for j, which in enumerate(order):
                dx, dy = rng.uniform(-.53, .54), .49*(j-2)
                length = rng.uniform(3.23, 4.52) if which != 2 else rng.uniform(2.72, 3.84)
                with k.place((dx, dy, 0), (0, 0, rng.uniform(-.58, .55))):
                    name, *style = cuts[which]
                    _strip(k, rng, name, length, *style)

    _egg_stream(k, rng, (
        (-4.25, -3.06, -.54, 2.56), (.98, -3.51, .61, 2.44), (3.94, 1.19, 2.11, 2.86),
        (-3.3, 2.93, .89, 3.29), (1.56, 3.49, -.44, 2.64), (-1.59, -1.41, 2.52, 3.37),
        (-.24, .76, .43, 3.6), (-6.02, -.02, 1.27, 3.52), (5.72, -2.46, 1.2, 3.17),
        (-1.93, -5.68, -.16, 3.21), (.02, 5.68, .27, 3.63)), .55)
    for angle, size in ((-.31, 1.), (1.05, .96), (2.27, 1.1), (3.34, .81), (-1.63, .68)):
        _cilantro(k, angle, size)
    _pour(k, "酸辣芡汤", "651c0f", "c65314", "f53a08", 26,
          [(-1.92, .7, 3), (1.31, 1.52, 2), (3.41, 3.1, 3), (-3.26, -2.1, 3),
           (2.35, -3.26, 3), (-2.57, 3.64, 2)], thick=True)


def _mushroom(k, rng, length, enoki):
    """横卧的菌柄连着外翻菌褶和内扣的伞边；两种菇的伞柄比例不同。"""
    phase = rng.random()*tau
    if enoki:
        profile = [(-length, 0), (-.98*length, .065), (-.71*length, .069),
                   (-.43*length, .076), (-.19*length, .065), (0, .057),
                   (-.02, .141), (.08, .183), (.193, .136), (.244, 0)]
    else:
        profile = [(-length, 0), (-.98*length, .21), (-.72*length, .236),
                   (-.44*length, .196), (-.23*length, .17), (0, .196),
                   (.056, .323), (-.06, .571), (-.098, .668), (-.031, .739),
                   (.163, .768), (.395, .67), (.571, .464), (.663, .26), (.694, 0)]
    colors = {}

    def point(u, v):
        i = round(v*(len(profile)-1))
        x, r = profile[i]
        a = tau*u
        d = max(0, -x/length)
        w = r*(1+.064*cos(3*a+phase)+.036*sin(6*a-phase))
        y = w*cos(a)+d*.39*sin(d*4+phase)
        z = w*sin(a)+(.045 if enoki else .16)*sin(pi*d)-.36*d**3+.16*sin(5*d+phase)*d
        grain = .11*sin(8*y+phase)*cos(9*z)+.08*sin(16*y-9*x)
        if i < 8 or enoki:
            c = k.mix("cca26e", "fffde2", .77+.12*cos(6*a+phase)+grain)
        else:
            c = k.mix("5a2813", "c48953", .53-.4*x+grain+.16*sin(4*a+phase))
            if i == 8:
                c = k.mix(c, "f4cf9c", .52)
        p = (x, y, z)
        colors[p] = c
        return p

    k.grid("金针菇" if enoki else "蟹味菇", 7 if enoki else 18, len(profile)-1,
           point, lambda *p: colors[p], rough=.21)


def mushroom_tofu_soup(k):
    rng = Random(910)
    for x, y, angle, size in (
            (-4.04, -2.4, -.56, .91), (-.69, -4.89, .58, .85), (3.17, -2.23, .57, .96),
            (5.08, .16, 1.57, .96), (1.74, 3.17, -.79, 1.01), (-1.49, 4.58, -.84, .91),
            (-5.29, 1.34, .59, .79), (-1.55, .02, .31, 1.01), (.73, .45, -.67, .94)):
        with k.place((x, y, rng.uniform(-.6, -.21)),
                     (rng.uniform(-.35, .34), .22*sin(5*angle), angle), size):
            k.box("嫩豆腐", (0, 0, 0), (2.18, 1.91, 1.54),
                  lambda a, b, c: k.mix("e0bf85", "fffdeb", .54+.42*c+.04*sin(9*a-11*b)),
                  rough=.33, bevel=.144)

    for x, y, angle, size in (
            (-5.42, -.54, 2.95, 1.), (-3.53, -.02, 1.61, .88), (-2.11, -3.48, -1.97, 1.14),
            (.39, -2., -.43, .92), (2.24, -4.42, -.33, .83), (5.37, -1.76, -.53, 1.07),
            (3.32, .87, .42, 1.21), (4.83, 3.41, 1.41, .88), (.91, 5.23, .56, .91),
            (-.06, 2.37, 2.73, 1.14), (-3.86, 3.61, 2.19, 1.01), (-2.66, 1.83, 2.43, .69)):
        with k.place((x, y, rng.uniform(-.04, .13)), (0, -.032, angle), size):
            _mushroom(k, rng, rng.uniform(1.88, 2.63), False)

    for x, y, a in ((-3.73, -4.49, -2.68), (1.26, -2.43, -.37), (4.48, -.85, -.86),
                    (3.31, 2.27, -.12), (-2.38, 2.94, 2.83), (-5.42, -.42, 1.98),
                    (-.72, 5.65, 2.78), (2.76, -4.97, -1.87)):
        with k.place((x, y, 0), (0, 0, a)):
            for i in range(6):
                drift = (i-2.5)*.27
                with k.place((rng.uniform(-.92, .86), drift, rng.uniform(.017, .159)),
                             (0, 0, drift*.28+.16*sin(4*i))):
                    _mushroom(k, rng, rng.uniform(2.63, 3.86), True)
    _pour(k, "菌菇清汤", "bd985c", "fff4c9", "e5a728", 13,
          [(-.68, .41, 6), (.67, -.45, 4), (-4.86, -1.47, 3), (3.76, 2.49, 2),
           (3.43, -2.06, 3), (-1.12, 4.38, 3), (-.31, -4.27, 2)])
