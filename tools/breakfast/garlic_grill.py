"""烧烤摊的两盘蒜蓉。厘米制，长茄从蒂到尾、半壳从窄铰到宽唇均沿局部 X。"""
from math import atan2, ceil, cos, exp, pi, sin, sqrt, tau

from noodler import _Surface, _scallion


def _platter(k, oyster=False):
    # 烤茄子用浅色椭圆长碟；蚝壳白，换成墨青釉的圆角方盘。
    if oyster:
        rx, ry, n = 10.25, 8.15, 5
        base, glaze, line = "172738", "405868", "83a6a9"
    else:
        rx, ry, n = 10.18, 5.56, 2.55
        base, glaze, line = "bbd2c9", "fff9e6", "296275"
    profile = (
        (0, -.46), (.46, -.46), (.49, -.84), (.52, -.91), (.57, -.91),
        (.59, -.50), (.82, -.35), (.92, -.20), (.98, .14), (1., .54),
        (.996, .64), (.985, .66), (.973, .63), (.958, .49), (.953, .43),
        (.946, .36), (.937, .26), (.916, .08), (.885, 0), (.69, 0), (.41, 0), (0, 0),
    )

    def shape(u, v):
        r, z = profile[round(v*(len(profile)-1))]
        x, y = cos(tau*u), sin(tau*u)
        t = r/(abs(x)**n+abs(y)**n)**(1/n)
        return rx*t*x, ry*t*y, z

    def porcelain(x, y, z):
        if z in (.64, .66):
            return "c49151"
        if z in (.43, .36):
            return line
        return k.mix(base, glaze, .68+.17*sin(x*.6+y*.42)+.10*sin(x-y*.75))

    k.grid("长碟 · 墨青" if oyster else "长碟 · 白瓷", 72, len(profile)-1,
           shape, porcelain, rough=.26)


def _season(k, food, sample, garlic, onions, chili):
    """先留出几枚斜切的椒圈与葱花，再在间隙里撒蒜。落点按实际三角面取高。"""
    rng = k.rng
    top = _Surface()
    top.add(food)
    pieces = []
    for name, count, low, high in (("红椒", chili, .222, .302), ("葱花", onions, .145, .225),
                                    ("金蒜", garlic, .108, .203)):
        for _ in range(count):
            r = rng.uniform(low, high)
            for _ in range(28):
                x, y = sample()
                if all((x-a)**2+(y-b)**2 > (.91*(r+s))**2 for a, b, s, _ in pieces):
                    pieces.append((x, y, r, name))
                    break

    for x, y, r, name in reversed(pieces):
        if name == "金蒜":
            caramel = rng.uniform(.04, .91)

            def garlic_color(a, b, h):
                return k.mix("a3440d", "fff599", caramel+.32*h/r)

            part = k.ell(name, (x, y, 0), (r*1.24, r*.82, r*.72), garlic_color,
                         seg=6, rings=4, rough=.21, power=.56,
                         rot=(rng.uniform(-.5, .5), rng.uniform(-.48, .48), rng.uniform(0, tau)))
        else:
            part = _scallion(k, rng, x, y, 0, r, rng.uniform(-.72, .72), red=name == "红椒")
        rise = max(top(a, b)-h for a, b, h in part.verts)-.034
        part.verts = [(a, b, h+rise) for a, b, h in part.verts]
        top.add(part)


# 纵剖各段：X、弯曲中线、半宽、离盘高度、肩高、剖开程度。蒂与尾端仍收拢。
_EGG = (
    (-8.91, .41, 0, 1.81, 1.81, 0), (-8.87, .40, .21, 1.55, 2.06, 0),
    (-8.49, .32, .24, 1.31, 1.86, 0), (-8.01, .18, .32, 1.04, 1.76, 0),
    (-7.72, .08, .68, .62, 1.96, 0), (-7.34, .03, 1.10, .28, 2.20, 0),
    (-6.65, .00, 1.41, .10, 2.22, .14), (-5.95, .05, 1.93, .01, 2.08, .84),
    (-4.90, .08, 2.17, 0, 1.97, 1), (-3.4, .17, 2.48, 0, 1.89, 1),
    (-1.58, .28, 2.71, 0, 2.04, 1), (.25, .27, 2.85, 0, 1.93, 1),
    (2.14, .10, 3.13, 0, 1.98, 1), (4.26, -.25, 3.21, 0, 2.08, 1),
    (5.83, -.43, 3.00, 0, 1.87, 1), (7.02, -.43, 2.58, .08, 2.01, .97),
    (7.89, -.35, 1.85, .17, 1.94, .75), (8.32, -.27, 1.18, .32, 1.75, .29),
    (8.61, -.26, .59, .55, 1.39, .09), (8.70, -.26, 0, .91, .91, 0),
)


def _eggplant(k):
    # 同一封闭截面从后沿跨过茄肉沟，再从前沿绕过贴盘的整张底皮。
    shoulder = [(1., .5), (.988, .72), (.954, .91), (.907, .985), (.864, .94),
                (.829, .831), (.778, .78), (.725, .72), (.655, .69), (.59, .66),
                (.51, .625), (.43, .57), (.35, .555), (.26, .494), (.18, .49), (.09, .46)]
    upper = shoulder+[(0, .447)]+[(-s, h) for s, h in reversed(shoulder)]
    lower = [(s, .5*(max(0., abs(s)-.55)/.45)**2)
             for s in (-.985, -.938, -.86, -.78, -.68, -.52, -.29, 0, .29, .52, .68, .78, .86, .938, .985)]
    section = upper+lower
    rows = []
    for a, b in zip(_EGG, _EGG[1:]):
        steps = ceil((b[0]-a[0])/.205)
        rows.extend(tuple(i+(j-i)*t/steps for i, j in zip(a, b)) for t in range(steps))
    rows.append(_EGG[-1])
    colors = {}

    def point(u, v):
        x, center, w, low, high, opened = rows[round(v*(len(rows)-1))]
        i = round(u*len(section))
        s, h = section[i]
        top = i < len(upper)
        sealed = .5 + (.5 if top else -.5)*sqrt(1-s*s)
        a = atan2(sealed-.5, s*.5)
        # 蒂萼有五个长短不一的尖角，紧裹着未剖开的肩头。
        sepal = -7.16+.48*sin(5*a+.4)+.21*cos(3*a)
        lip = .095*exp(-24*(x-sepal)**2)
        corrugation = sin(4.3*x+4*s-3*h)+.64*cos(7.2*x-4*h)+.39*sin(11.4*x+6*s)
        fiber = sin(51*s+1.5*sin(.84*x))+.53*cos(34*s-1.8*x)
        folds = opened*abs(s)**3
        y = center+w*s*(1+lip+.043*folds*corrugation)+.043*w*opened*sin(1.72*x+3*h)
        height = sealed*(1-opened)+h*opened+lip*(sealed-.5)
        height += h*folds*(.078*corrugation+.054*s)
        if top:
            # 茄肉的纤维起伏到紫皮处渐隐，避免侧边下陷穿过翻回来的底皮。
            pulp = opened*min(1., (1-abs(s))/.20)
            height += pulp*(.043*fiber+.052*sin(1.9*x+3*s)+.029*cos(3.3*x-13*s))
        z = low+(high-low)*height
        p = x, y, z
        skin = k.mix("190e21", "773d50", .47+.22*corrugation+.18*sin(3*x+5*h))
        skin = k.mix(skin, "371627", .37*cos(4.6*x-9*s))
        if x < sepal:
            tone = k.mix("332120", "978244", .52+.16*sin(9*a-2*x)+.13*corrugation)
        elif top:
            edge = abs(s)+.023*sin(5*x+s)+.38*(1-opened)
            flesh = k.mix("bb7526", "fff2b4", .66+.24*fiber+.16*cos(x+8*s))
            fleck = .48+.26*cos(12*x+8*y)+.19*sin(8*y-5*x)
            oil = k.mix("732506", "f6ac37", fleck)
            sauce = min(9*(.65-edge)+.35*fiber, .97, 6*(opened-.78))
            tone = k.mix(k.mix(flesh, oil, sauce), skin, max(18*(edge-.801), 3-5*opened))
        else:
            tone = skin
        colors[p] = tone
        return p

    return k.grid("带蒂长茄", len(section), len(rows)-1, point, lambda *p: colors[p], rough=.235)


def grilled_eggplant(k):
    with k.place(rot=(0, 0, -.51)):
        _platter(k)
        body = _eggplant(k)

        def sample():
            x = k.rng.uniform(-5.74, 7.49)
            w = (1.62+.082*x)*(1-.28*max(0., x-5.65))
            return x, .32*cos(.49*x)+w*k.rng.uniform(-1, 1)

        _season(k, body, sample, 198, 31, 8)


def _oyster(k, phase):
    # 内壳、蚝汁和裙边共用放射线；壳口向宽头展开，几层破碎壳片向上翻起。
    def sweep(a, r):
        wave = .057*sin(5*a+phase)+.038*cos(8*a-2*phase)+.028*sin(13*a+.4)
        x = 3.98*cos(a)*(1+wave)
        y = 2.48*sin(a)*(1+.24*cos(a)+wave)+.26*cos(2*a+phase)+.12*sin(4*a)
        return x*r, y*r

    # 每圈的半径、基准高度及材质。中空的半壳从底足逐层绕进珠白里层。
    layers = (
        (0., 0., "423736"), (.36, 0., "514438"), (.48, .04, "867967"),
        (.63, .19, "716351"), (.73, .26, "ad9e80"), (.69, .30, "332e2e"),
        (.807, .49, "a59782"), (.79, .52, "4b3e34"), (.907, .78, "c5b395"),
        (.852, .8, "43362b"), (.967, 1.09, "b7a387"), (.917, 1.135, "372d2c"),
        (1.002, 1.39, "b9ae9c"), (.964, 1.41, "473838"), (1., 1.64, "c5b597"),
        (.983, 1.70, "fff5df"), (.968, 1.68, "fffef7"), (.95, 1.60, "eee6e3"),
        (.90, 1.35, "fef9ed"), (.838, .996, "f8efe1"), (.773, .725, "fff5e2"),
        (.701, .48, "edc891"), (.679, .43, "944013"), (.6, .43, "81330e"), (0., .43, "602508"),
    )
    colors = {}

    def shell(u, v):
        a = tau*u
        r, h, color = layers[round(v*(len(layers)-1))]
        chip = sin(12*a+phase+3*h)*cos(7*a-5*h)+.58*cos(21*a-3*phase-11*h)
        rim = .24*cos(3*a+phase)+.18*sin(7*a-phase)+.145*cos(11*a-2*phase)+.095*sin(16*a)
        if r and v < .625:
            r *= 1+.014*chip
            color = k.mix(color, "faf3d4" if chip > 0 else "1a161e", .48*abs(chip))
        elif v < .89:
            color = k.mix(color, "acbbd5", .15+.15*sin(6*a+phase+3*h))
        p = *sweep(a, r), h+max(0., (h-.48)/1.22)*rim
        colors[p] = color
        return p

    k.grid("蚝壳", 64, len(layers)-1, shell, lambda *p: colors[p], rough=.43)

    # 肚腹旁翻回两道窄褶，黑褐色外套膜露在白肉与壳之间。
    mantle = (
        (0., 0., "b98a50"), (.37, 0., "dab579"), (.57, .05, "987653"),
        (.652, .20, "37251c"), (.638, .46, "473329"), (.611, .52, "927655"),
        (.593, .36, "2a1f1b"), (.572, .67, "46352a"), (.541, .73, "d9bb84"),
        (.518, .65, "a37e48"), (.492, .83, "eee0bc"), (.426, 1.12, "f3dca7"),
        (.356, 1.27, "fff1c9"), (.277, 1.32, "f4d797"), (.224, 1.34, "e4a446"),
        (.17, 1.39, "b7651b"), (.075, 1.43, "d69739"), (0., 1.45, "db922b"),
    )

    def oyster(u, v):
        a = tau*u
        r, h, color = mantle[round(v*(len(mantle)-1))]
        curl = sin(6*a-phase)+.53*cos(9*a+phase)+.32*cos(13*a)
        lump = .15*sin(2*a+phase)+.115*cos(3*a-phase)+.14*cos(a+.7)
        x, y = sweep(a, r*(1+.027*curl))
        z = .43+h+min(h, .92)*r*(lump*2+.20*curl)
        p = x, y, z
        colors[p] = k.mix(color, "ffefd3", .14+.14*sin(4*a+.8*phase))
        return p

    return k.grid("蚝肉", 46, len(mantle)-1, oyster, lambda *p: colors[p], rough=.18)


def grilled_oysters(k):
    _platter(k, oyster=True)

    def sample():
        a = k.rng.uniform(0, tau)
        r = sqrt(k.rng.random())
        return 1.52*r*cos(a), .89*r*sin(a)

    # 窄头朝向交错，让近侧看得见宽唇下方的壳片。
    for x, y, angle, scale, phase in ((-4.49, -3.03, -.29, 1.02, .4),
                                      (4.43, -3.03, pi+.27, .99, 1.97),
                                      (-4.48, 3.12, pi+.16, .976, 3.8),
                                      (4.33, 3.03, -.34, 1.04, 5.2)):
        with k.place(offset=(x, y, 0), rot=(0, 0, angle), scale=scale):
            oyster = _oyster(k, phase)
            _season(k, oyster, sample, 37, 5, 2)
