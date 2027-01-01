"""拍黄瓜和凉拌木耳。带汁的短瓜楔与卷成兜的薄耳片，单位为厘米。"""
from math import atan2, cos, hypot, sin, tau
from random import Random

from beef_wok import _chilli, _leaf, _sheet, _stem
from kitchen import Kitchen
from leafy_sides import _Bed, _drop, _garlic
from noodler import _Surface
from wok_favorites import _sauce


def _season(k, rng, bed, peppers, garlic):
    for x, y in peppers:
        with k.place((x, y, 0), rot=(.34, -.35, rng.random()*tau), scale=(.78, 1., .86)):
            _drop(bed, _chilli(k, rng))
    start = len(k.parts)
    _garlic(k, rng, bed, garlic)
    # 拌菜用生蒜，只有靠近酱汁的一面染上浅褐。
    for part in k.parts[start:]:
        part.colors = [k.mix(c, "ffefbf", .41) for c in part.colors]


# 从左侧瓜皮绕过弧底，再沿两片撕开的大裂口回到起点。沟底留一条带籽的软瓤。
_SKIN = (-1., -.91, -.79, -.62, -.46, -.23, 0., .16, .37, .54, .72, .88, 1.)
_SPLIT = ((.95, -.14), (.83, .015), (.68, .21), (.52, .29), (.43, .46), (.29, .68),
          (.21, .61), (.146, .49), (0., .48), (-.147, .51), (-.23, .73), (-.35, .59),
          (-.51, .33), (-.69, .23), (-.82, .045), (-.96, -.136))
_SECTION = tuple((q, -.72+.52*q*q) for q in _SKIN) + _SPLIT
_CUT = ((-1., 0.), (-1., .63), (-1., .91), (-1., 1.), (-.95, 1.), (-.76, 1.),
        (-.57, 1.), (-.37, 1.), (-.19, 1.), (0., 1.), (.24, 1.), (.4, 1.), (.62, 1.),
        (.78, 1.), (.95, 1.), (1., 1.), (1., .91), (1., .63), (1., 0.))


def _wedge(k, rng, length, width):
    phase = rng.random()*tau
    slope = rng.choice((-1, 1))*rng.uniform(.18, .49)
    depth, lean = rng.uniform(.84, 1.11), rng.uniform(-.31, .26)
    tint = rng.uniform(-.12, .12)
    colours, core = {}, []

    def cut(u, v):
        i = round(u*len(_SECTION))
        q, h = _SECTION[i]
        t, r = _CUT[round(v*(len(_CUT)-1))]
        # 瓜皮沿长轴起棱。刀背只拍碎内侧，裂缝偏向一边，留下一高一低两道断脊。
        grain = sin(17*q+.89*t+phase)
        tear = sin(13*t+5*q+phase)+.52*cos(17*t-4*q+phase)
        buckle = sin(6*t+phase)
        ragged = 0. if i < len(_SKIN) else max(0., h+.14)
        # 两端是同一刀面，撕口和纵棱在刀面内收束，不能从斜切面折回。
        ragged *= (1-.82*t**8)*(.45 if abs(q) < .16 else 1.)
        z = depth*h+.037*grain+.047*buckle+.19*ragged*sin(15*t-8*q+phase)
        y = width*q*(1+.08*buckle+.036*t)+.068*ragged*tear+lean*z
        y, z = r*y, -.27+r*(z+.27)
        x = .5*length*t+slope*y-(.19+.07*t)*z
        if i < len(_SKIN) and r == 1.:
            colour = k.mix("00391e", "44981f", .32+tint+.29*grain+.14*buckle+.11*tear)
        else:
            # 刀口上的薄绿圈向里迅速转浅，籽槽和凹口浸了酱醋。
            pulp = k.mix("9bca44", "f7ffcb", .6+tint+.23*buckle+.21*tear-.17*grain)
            edge = max(0., (r-.73)*3.2) if i < len(_SKIN) else abs(q)**9
            gold = .055+.13*h+.13*tear+.09*t**6
            colour = k.mix(k.mix(pulp, "4b9b22", edge), "b7790e", gold)
        if q == 0. and h > 0 and abs(t) < .8:
            core.append(len(colours))
        colours[x, y, z] = colour
        return x, y, z

    piece = k.grid("拍裂瓜块", len(_SECTION), len(_CUT)-1, cut, lambda *p: colours[p], rough=.124)
    return piece, core


def _seeds(k, rng, bed, wedges):
    # 只给露在外面的籽槽加籽。底色透过淡黄薄边，中心微微鼓起。
    top = _Surface()
    for p, _ in wedges:
        top.add(p)
    for p, rows in wedges:
        for i in range(1, len(rows)-1, 2):
            j = rows[i]
            x, y, z = p.verts[j]
            if abs(top(x, y)-z) > .018:
                continue
            length = rng.uniform(.214, .292)

            def wet(u, v, h):
                return k.mix("b9c853", "fffed9", .41+.61*h/.066+.13*u/length)

            # 取两端刀面之间的长轴，瓜籽顺瓜生长，不沿盘面随机撒。
            start, end = p.verts[rows[i-1]], p.verts[rows[i+1]]
            dx, dy, dz = (b-a for a, b in zip(start, end))
            angle = atan2(dy, dx)+rng.uniform(-.21, .21)
            pitch = -atan2(dz, hypot(dx, dy))
            with k.place((x, y, 0.), rot=(0., pitch, angle)):
                seed = k.ell("瓜籽", (0, 0, 0), (length, .107, .066), wet, seg=7, rings=4, rough=.126)
            # 斜立的瓜片有时只让籽尖搭到侧脊。籽身贴不回这条槽，就让这里露出裂缝。
            lift = bed.support(seed.verts, ((a, c, b) for a, b, c in seed.faces))[0]
            if lift-z > .14:
                k.parts.pop()
                continue
            seed.verts = [(u, v, h+lift) for u, v, h in seed.verts]
            bed.add(seed)


def smashed_cucumber(k: Kitchen):
    k.plate()
    _sauce(k, "蒜香酱醋汁", 6.87, .075, "481206", "b9570f")
    rng, bed, wedges = Random(7155), _Bed(), []
    # x、y、横摆、翻皮角、起翘、段长、半宽。底圈有斜切露瓤的，也有带皮朝外的。
    for x, y, a, roll, pitch, length, width in (
        (-4.44, -3.15, -.92, .25, -.04, 3.24, 1.16),
        (-1.65, -5.54, -.04, 3.46, .01, 3.8, 1.11),
        (2.47, -4.73, .47, .6, -.04, 3.4, 1.3),
        (4.99, -2.2, 1.5, -2.7, .05, 3.58, 1.17),
        (5.05, 2.11, 2.34, -.44, -.02, 3.07, 1.36),
        (2.16, 4.59, -.96, .21, -.14, 3.9, .96),
        (-1.43, 5.2, .12, 2.82, 0., 3.39, 1.28),
        (-4.99, 3.27, 1.32, -.39, .31, 3.18, 1.07),
        (-5.38, .03, 1.5, 2.81, -.08, 3.42, 1.23),
        (-1.81, -1.23, 1.16, 2.42, -.04, 3.99, 1.25),
        (1.07, -2.3, .68, -.07, -.26, 3.43, 1.26),
        (1.37, 1.95, 2.18, 3.11, -.14, 3.7, 1.21),
        (-1.64, 2.27, -.28, .47, -.02, 3.58, 1.53),
        (-.18, .06, .15, -.31, .07, 3.4, .98),
        (-2.74, -3.01, -.63, .39, -.04, 4.35, 1.34),
        (1.41, -5.7, .36, 2.73, .01, 3.36, 1.29),
        (3.44, -1.74, .8, .48, .04, 4.01, 1.22),
        (4.18, 2.41, -2.01, 3.58, .12, 3.41, 1.09),
        (1.27, 4.24, -.88, .18, -.08, 4.05, 1.31),
        (-3.6, 1.07, .47, 3.63, -.1, 4.03, 1.29),
        (-3.97, -1.86, 2.82, .17, .05, 3.25, .99),
        (-.32, -1.6, 1.14, 3.65, 0., 3.86, 1.43),
        (1.96, 1.21, -.35, .46, .12, 3.47, 1.33),
        (-2.14, 1.3, .24, .55, .08, 3.94, 1.16),
    ):
        with k.place((x, y, 0), rot=(roll, pitch, a)):
            piece, core = _wedge(k, rng, length, width)
        _drop(bed, piece)
        wedges.append((piece, core))
    _seeds(k, rng, bed, wedges)
    _season(k, rng, bed,
            [(-4.4, -2.37), (-1.8, -4.61), (1.35, -4.95), (4.89, -1.7),
             (-1.67, .94), (-3.7, -.71), (.19, -.32), (1.51, .87), (4.06, 2.33),
             (.18, 3.79), (-2.7, 3.4), (1.53, -1.4), (-.62, -2.41)],
            [(-3.37, -3.74, 5), (-1.7, -4.9, 3), (.77, -4.99, 6), (4.1, -1.4, 4),
             (-4.77, -.58, 4), (-2.9, .57, 8), (-.52, -1.14, 13), (.95, 1.43, 7),
             (3.18, 2.05, 3), (-1., 3.8, 5), (2.24, -.89, 7), (-2.35, -1.7, 5)])


def _ear(k, rng, size, height):
    phase, pinch = rng.uniform(0, tau), rng.uniform(0, tau)
    hue, fold = rng.uniform(-.17, .125), rng.uniform(.54, 1.04)
    radii = (0., .24, .45, .62, .77, .88, .96, 1.)
    profile = [(t, 1) for t in radii]+[(t, -1) for t in reversed(radii)]
    colours = {}

    def sheet(u, v):
        t, side = profile[round(v*(len(profile)-1))]
        a = tau*u
        vein = cos(3*a+.78*t+phase)
        ruffle = sin(5*a-pinch)+.53*sin(8*a+phase)
        tall = .5+.5*cos(a-pinch+.3)
        curl = fold*(.36+.53*tall+.19*vein+.16*ruffle)
        # 从耳根向外逐渐立起。一侧兜住料汁，另一侧散开；末一折的半径回缩。
        fan = 1+.14*vein+.107*ruffle+.13*cos(a+phase)
        r = t*fan+(.08-.59*curl)*t**5
        r += side*.029*t*t
        x, y = size*r*cos(a), .78*size*r*sin(a)
        z = height*(t*t*(.41+.64*tall+.21*vein+.165*ruffle)+.14*t*sin(2*a+phase))
        z -= side*.061*(1-t*t)
        # 透光感来自耳缘的暖色和薄边油光，重叠的内褶保留紫黑、棕黑层次。
        dark = k.mix("100d17", "6c3517", .17+hue+.21*t+.16*vein*t+.11*side)
        amber = (.33+.15*ruffle+.12*hue)*t**17+(.28+.18*vein+.08*side)*t**4
        colour = k.mix(dark, "c47632", amber)
        colours[x, y, z] = colour
        return x, y, z

    return k.grid("卷边木耳", 27, len(profile)-1, sheet, lambda *p: colours[p], rough=.12)


def _onion(k, rng):
    sweep, radius = rng.uniform(.82, 1.17), rng.uniform(2.04, 2.75)
    width, phase = rng.uniform(.193, .31), rng.random()*tau

    def cut(t, q, h):
        # 外圈留一道紫皮，向内是泛白的鳞片，刀锋削薄两端。
        r = radius-q*width*(1-.62*t**4)
        x, y = r*sin(t*sweep), .82*radius-r*cos(t*sweep)
        z = .094*h+.102*q+.13*sin(3*t+phase)
        colour = k.mix("ae1676", "fff1cd", .52+.62*q+.12*h)
        return x, y, z, colour

    return _sheet(k, "紫洋葱弧", (-1., -.85, -.64, -.39, -.14, .11, .33, .62, .87, 1.),
                  (-1., -.74, -.39, .05, .61, 1.), cut, .19)


def wood_ear_salad(k: Kitchen):
    k.plate()
    _sauce(k, "香醋辣油", 6.33, .061, "581406", "d2600f")
    rng, bed = Random(2016), _Bed()

    def serve(make, x, y, turn, tilt, pitch, *args):
        with k.place((x, y, 0.), rot=(tilt, pitch, turn)):
            _drop(bed, make(k, rng, *args))

    # 宽耳垫底，几条洋葱半露在外。上层小耳错落侧卧，留出能看到内褶的开口。
    for x, y, a, tilt, pitch, size, height in (
        (-4.26, -3., -.62, .19, -.11, 1.87, 1.07), (-1.16, -5.04, -.38, 2.92, -.08, 1.77, .88),
        (2.19, -4.82, .52, .22, .03, 1.78, .96), (5.05, -2.29, .95, -.32, .15, 1.94, 1.03),
        (5.09, 1.75, 1.49, .14, -.12, 1.69, 1.1), (2.98, 4.26, -.98, 3.41, .04, 1.95, .93),
        (-.31, 5.14, .08, -.14, -.01, 2.03, 1.04), (-4.05, 3.35, 1., .31, -.12, 2.02, 1.12),
        (-5.55, -.13, 1.53, -.02, -.28, 1.72, 1.18), (-1.89, -1.35, .22, .25, -.17, 2.06, 1.),
        (1.56, -1.2, -.84, -.21, 0., 2., 1.16), (1.46, 1.7, .18, -.01, .05, 1.96, 1.36),
        (-1.56, 2.1, -.46, -.2, -.27, 2.01, 1.14),
    ):
        serve(_ear, x, y, a, tilt, pitch, size, height)
    for pose in ((-4.03, -4.43, -.5, .17, -.01), (1.59, -6.29, .56, .26, .04),
                 (5.69, .74, 1.77, .26, 0.), (-4.68, .19, -1., .19, 0.),
                 (-1.23, 3.95, .56, -.22, -.04), (3.03, -.12, 1.13, .36, .03)):
        serve(_onion, *pose)
    for x, y, a, tilt, pitch, size, height in (
        (-2.04, -2.8, 1.12, .79, .03, 1.94, 1.38), (.57, -3.19, -.77, .19, .03, 2.14, 1.22),
        (4.13, -2.26, 1.64, 2.73, -.39, 1.81, 1.49), (4.13, .08, .47, -.4, .01, 2.19, .98),
        (1.79, 2.78, .79, .45, -.11, 1.93, 1.18), (-2.15, 3.31, 1.39, .16, -.34, 1.94, 1.43),
        (-4.02, .49, -.42, .04, -.16, 2.03, 1.11), (-.32, -1.28, .88, 3.59, .28, 2.08, 1.13),
        (1.96, 1.37, .14, .15, .03, 1.98, 1.43), (-1.36, .38, .25, .22, -.01, 1.91, 1.18),
    ):
        serve(_ear, x, y, a, tilt, pitch, size, height)
    for pose in ((-.78, -3.25, .31, .23, .14), (-4.23, -1.08, 2.33, .22, .08),
                 (3.28, -1.13, 1.59, -.1, -.08), (2.95, 2.3, 2.47, -.41, -.07),
                 (-1.3, 2.68, .15, .41, -.01), (-3.53, 4.2, -2.07, -.2, -.03)):
        serve(_onion, *pose)
    serve(_ear, .31, -5.17, .82, .67, .25, 1.76, 1.22)
    serve(_ear, 2.18, -3.79, 1.32, 2.32, -.36, 1.73, 1.16)
    serve(_ear, -3.34, -1.51, .29, 2.76, .18, 1.64, 1.24)
    for x, y, a in ((-2.78, -3.87, -.35), (3.18, -3.61, 1.99), (1.42, -.43, -1.01),
                    (3.73, 2.13, -.55), (-4.41, 1.16, .87), (-1.43, .58, -1.27)):
        serve(_stem, x, y, a, .1, rng.uniform(-.47, .24))
        serve(_leaf, x+1.14*cos(a), y+1.14*sin(a), a+.67, .27, -.24)
    _season(k, rng, bed,
            [(-4.43, -2.59), (-.91, -4.71), (4.16, -2.51), (-3.93, 1.8), (-1.36, 1.34),
             (1.16, .27), (2.71, 3.39), (.24, -2.14)],
            [(-3.41, -2.69, 4), (.03, -4.42, 3), (3.76, -.39, 3), (-2.75, 1.25, 4),
             (1.24, -1.37, 5), (.06, 2.43, 4)])
