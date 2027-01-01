"""西冷与奶油蘑菇汤。盘面朝 +Z，切口朝向右前方。"""
from math import cos, exp, hypot, pi, sin, sqrt, tau

from flower_sides import _floret
from glazed_meats import _loft, _signed_power
from noodler import _Surface
from wok_favorites import _land


def _porcelain(k, name, profile):
    def glaze(x, y, z):
        tint = .74+.13*cos(2.6*hypot(x, y))+.105*sin(.8*x+.5*y)+.045*z
        return k.mix("c7d4de", "fffef8", tint)

    k.lathe(name, profile, glaze, seg=88, rough=.22)


def _strip(k, left, right, offset, tilt=0.):
    """沿西冷长轴收轮廓。下刀处向心走完一圈焦边、灰褐熟层和玫红肉芯。"""
    rng = k.rng
    whole = not tilt
    center = .5*(left+right)
    phase = rng.random()*tau
    cut = (0., .16, .32, .47, .61, .72, .80, .87, .93, .973)
    steps = 45 if whole else 9
    rings = [] if whole else [(left, r) for r in cut]
    rings += [(left+(right-left)*i/steps, 1.) for i in range(steps+1)]
    rings += [(right, r) for r in reversed(cut)]

    def section(a, ring):
        s, r = ring
        # 宽头圆收，不露刀口；另一端越切越窄。把采样留给受光煎面。
        if whole and s < -5.6:
            r = sqrt(max(0., 1.-((s+5.6)/(left+5.6))**2))
        a += .58*cos(a)
        side = r*cos(a)*(1+.22*sin(a)**2)
        crown = r*_signed_power(sin(a), .48)
        width = 4.23-.016*s*s-.063*s+.22*sin(s*1.32)+.17*sin(2.31*s)
        y = width*side+.29*sin(.78*s)+.13*cos(1.96*s)+offset
        height = 1.30+.07*cos(1.67*s)+.048*sin(2.65*y+s)-.0019*s*s
        z = height*(1+crown)-.08
        x = s+.057*sin(1.53*y+phase)
        if whole:
            x += (1.2-z)*.45*min(1., (s-left)/3.)
        # 脂盖沿一条长边延伸，近刀口处可见一点透亮的金色。
        fat = -side+.035*sin(5*s)+.022*cos(8*z)
        if r < 1. and not (whole and s < -5.6):
            grain = .24*sin(9*y+3*z+2*sin(3*y-z))+.12*sin(17*y-9*z)
            rose = k.mix("bc343e", "ffa695", .46+grain+.2*r+rng.uniform(-.15, .15))
            edge = r+.056*sin(3.6*y+phase)*r
            color = k.mix(rose, "e6a480", (edge-.65)*5.7)
            color = k.mix(color, "68260f", (edge-.81)*6.2)
        else:
            # 两次压烤的条纹有深浅，随煎面凹凸断开，侧壁只留褐化色。
            flake = rng.uniform(-1., 1.)*r
            marbling = .47+.21*sin(3.8*s+2*y)+.16*cos(5*y-s)+.38*flake
            toast = k.mix("4b1409", "ce6327", marbling+.1*crown)
            first = cos(3.55*(x-.12*y)+.21*sin(y)+.23*flake)
            second = cos(3.16*(y+.24*x)+.26*sin(x)+.2*flake)
            sear = max(0., first)**2+.43*max(0., second)**3
            dark = sear*max(0., crown)*(.9+.4*flake)
            color = k.mix(toast, "2f0f09", dark*1.45+.11*(1-crown))
            z += .092*flake+.044*sin(4*y+6*s)*r-.082*dark
            y += .065*flake*side
        color = k.mix(color, "ec9c44", (fat-.901)*6.8*(.86+.14*sin(6*s+4*z)))
        if tilt:
            # 刀口朝上斜卧，而不是把整摞肉竖起来，免得低机位只能看见末片。
            along = x-center
            x = center+cos(tilt)*along-sin(tilt)*(z-1.15)
            z = sin(tilt)*along+cos(tilt)*(z-1.15)
            return (x, y, z), color
        return (x, y, max(0., z)), color

    return _loft(k, "西冷" if whole else "西冷切片", 68 if whole else 48,
                 rings, section, .225)


def _juices(k):
    # 切口下的一小汪肉汁在盘底摊开，边缘的薄层偏金。
    def pool(u, v):
        a = tau*u
        r = (1-v)*(1+.12*sin(4*a)+.056*cos(7*a)+.034*cos(13*a))
        return 3.06+5.12*r*cos(a), -.74+3.65*r*sin(a), .035*min(1., 6*v)

    k.grid("酱汁底 · 肉汁", 72, 7, pool, lambda x, y, z:
           k.mix("f8bd6f", "a33b12", 19*z+.096*sin(x+2*y)), rough=.14)


def _wedge(k, length):
    # 一侧留皮，另一面是煎至微焦的斜切薯肉。
    profile = ((0, -.72), (.57, -.71), (.8, -.65), (.91, -.53), (.95, -.39),
               (.91, -.12), (.79, .18), (.64, .45), (.41, .68), (.13, .83),
               (-.06, .86), (-.17, .81), (-.32, .61), (-.57, .27),
               (-.8, -.12), (-.94, -.39), (-.95, -.55), (-.82, -.7), (-.42, -.73))
    phase = k.rng.random()*tau

    def section(a, t):
        y, z = profile[round(a*len(profile)/tau)]
        width = sqrt(1-t*t)*(1+.057*sin(3*t+phase)+.022*cos(3*a+2*t))
        spot = .27*sin(8*t+4*y)+.28*cos(8*y+phase)+k.rng.uniform(-.31, .31)
        flesh = k.mix("d76b08", "fff194", .77+spot-.54*t*t)
        toast = k.mix("7f270a", "ffac2c", .65+spot)
        return (t*length/2, y*width, z*width), k.mix(flesh, toast, .63+4*y+1.55*t*t)

    _loft(k, "烤薯角", len(profile), [-cos(pi*i/13) for i in range(14)], section, .31)


def _season(k, x, y, top, salt=False):
    rng = k.rng
    size = rng.uniform(.047, .11) if salt else rng.uniform(.032, .093)
    color = k.mix("ffedc8", "fffdee", rng.random()) if salt else k.mix(
        "21100a", "694022", rng.random())
    return k.ell("海盐" if salt else "黑胡椒", (x, y, top(x, y)), (size, size*.83, size*.62),
                 color, 5, 3, rot=(.37, .17, rng.random()*tau), rough=.49, power=.55)


def _rosemary(k, top):
    # 枝条顺着起伏的煎面落下；每一对针叶共用同一个枝节。
    stem = []
    for i in range(14):
        x, y = -5.83+.24*i, -1.24+.233*i+.18*sin(i*.26)
        z = top(x, y)+.032
        stem.append((x, y, z))
        if i == 0:
            continue
        for side in (-1, 1):
            a = .65+side*k.rng.uniform(.34, .91)
            length = k.rng.uniform(.93, 1.39)*(1-.026*i)
            dx, dy = length*cos(a), length*sin(a)
            end = max(z, top(x+dx, y+dy))+.09
            k.tube("迷迭香叶", [(x, y, z), (x+dx*.42, y+dy*.42, end+.057),
                              (x+dx, y+dy, end)], [.056, .097, .017],
                   k.mix("224411", "88af39", k.rng.random()), 5, rough=.36)
    k.tube("迷迭香枝", stem, .047, "78622d", 6)


def steak(k):
    _porcelain(k, "青釉 · 白瓷餐盘", [
        (0, -.65), (4., -.65), (4.16, -1.14), (4.26, -1.22), (4.73, -1.22),
        (4.86, -.67), (6., -.52), (9.88, -.39), (10.95, -.29), (11.7, -.07),
        (12.33, .27), (12.71, .57), (12.76, .71), (12.68, .84), (12.53, .85),
        (12.21, .63), (11.78, .35), (11.13, .093), (10.60, 0.), (9.8, 0.),
        (8.8, 0.), (7.8, 0.), (6.8, 0.), (5.8, 0.), (4.8, 0.), (3.8, 0.),
        (2.8, 0.), (1.8, 0.), (.9, 0.), (0, 0.)])
    k.lathe("描金口", [(12.56, .862), (12.47, .827)], "b39765", 88, rough=.29)
    top = _Surface()
    with k.place((-.65, -1.35, 0.), (0., 0., -.48)):
        _juices(k)
        top.add(_strip(k, -8.35, -.88, 0.))
        for cut in [(.21, 1.48, -.42, .995), (3.11, 4.24, -.81, 1.038),
                    (6.33, 7.43, -.48, 1.125)]:
            _strip(k, *cut)
            _land(k, -1, top)
    _rosemary(k, top)
    rng = k.rng
    for i in range(76):
        x, y = rng.uniform(-8., 6.), rng.uniform(-7., 4.)
        if top(x, y) > 2.:
            _season(k, x, y, top, i % 4 == 0)

    for x, y, angle, length in ((4.75, 2.23, .08, 3.64), (6.14, 4.81, .48, 4.19),
                                (4.12, 6.31, .56, 3.93), (8.26, 1.51, 1.30, 3.94)):
        with k.place((x, y, 0.), (0., 0., angle)):
            _wedge(k, length)
        _land(k, -1, top)
    # 梗端和花冠下侧的两簇花蕾共同贴盘。小朵反向侧卧，露出花冠。
    for x, y, angles, size in ((-2.23, 6.71, (-.04, -.341, 2.33), 1.02),
                               (.94, 5.36, (-.136, -.368, -1.68), .91)):
        first = len(k.parts)
        with k.place((x, y, 0.), angles, size):
            _floret(k, dry=False)
        _land(k, first, top, .08)


_LEVEL = 1.23
_WELL = 8.34


def _bisque(k):
    _porcelain(k, "釉碗 · 白瓷汤盘", [
        (0, -2.46), (3.59, -2.46), (3.67, -2.83), (3.75, -2.89), (4.09, -2.89),
        (4.19, -2.51), (4.56, -2.38), (5.79, -1.94), (6.88, -1.27),
        (7.68, -.47), (8.26, .42), (8.58, 1.06), (8.86, 1.29), (9.74, 1.44),
        (11.04, 1.52), (11.38, 1.62), (11.47, 1.73), (11.43, 1.86),
        (11.32, 1.91), (10.92, 1.88), (10.16, 1.79), (9.38, 1.72),
        (8.84, 1.68), (8.61, 1.61), (8.45, 1.48), (_WELL, _LEVEL+.068),
        (7.82, .25), (7.19, -.55), (6.38, -1.22), (5.32, -1.75),
        (4.19, -1.98), (2.96, -2.04), (0, -2.04)])
    k.lathe("描金口", [(11.29, 1.92), (11.20, 1.914)], "c0a26a", 88, rough=.23)

    def pour(u, v):
        angle = tau*u
        r = _WELL*(1-v**1.29)
        return r*cos(angle), r*sin(angle), _LEVEL+.068*exp(-7*(_WELL-r))

    def soup(x, y, z):
        # 搅碎的菇屑留在汤色里，不堆出浮在液面上的大块配料。
        fleck = k.rng.uniform(-.18, .18)+.085*sin(8*x-11*y)
        curl = cos(2*hypot(x-2, y+.6)+.48*y)+.64*sin(1.17*x+3*y)
        return k.mix("af7645", "ffe4ba", .66+.12*curl+fleck)

    k.grid("汤底 · 奶油蘑菇", 108, 35, pour, soup, rough=.31)


def _drizzle(k):
    # 手淋的奶油与汤融在一起，外薄内厚，断口收尖，沿弧线留几滴。
    def ribbon(u, v):
        a = start+(end-start)*v
        width = size*(1+.36*sin(3*a+.7)+.11*cos(11*a)+.23*sin(6*a))
        width *= min(1., .035+v*18, .03+(1-v)*9)
        r = radius+change*v+.16*sin(4*a)+.29*cos(3*a)+width*(2*u-1)
        return (.18+r*cos(a), .94*r*sin(a), _LEVEL-.007+.042*sin(pi*u)**.62)

    for start, end, radius, change, size in (
            (.12, 5.98, 6.09, -1.01, .275), (6.18, 9.96, 5., -.91, .113),
            (4.73, 5.87, 6.17, -.28, .096)):
        k.grid("汤底 · 淋奶油", 6, round((end-start)*17), ribbon,
               "fff9e3", wrap_u=False, rough=.24)
    for x, y, r in ((5.67, -.96, .226), (6., -.24, .122), (4.88, -1.21, .108),
                    (-3.18, -2.53, .235), (-2.26, -3.1, .117), (1., -5.71, .146)):
        k.ell("汤底 · 奶油滴", (x, y, _LEVEL-.017), (r*1.13, r, .045),
              "fffbe9", 10, 4, rough=.22)


def _champignon(k):
    """口蘑沿柄对剖。用同一条切缘围出伞盖、内扣的菌褶、短柄和刀口。"""
    half = [(0., -1.45), (.17, -1.47), (.34, -1.46), (.445, -1.39), (.45, -1.17),
            (.409, -.77), (.37, -.42), (.38, -.17), (.41, -.048), (.49, .035),
            (.58, .071), (.72, .059), (.9, .014), (1.03, -.064), (1.21, -.151),
            (1.36, -.17), (1.49, -.104), (1.56, .011), (1.58, .19)]
    half.extend((1.58*cos(pi*i/32), .19+1.32*sin(pi*i/32)) for i in range(1, 17))
    outline = half+[(-x, y) for x, y in reversed(half[1:-1])]
    rings = [(0., -.23), (.84, -.23), (.976, -.18), (1., -.093), (1., .047),
             (.982, .122), (.933, .173), (.865, .193), (.776, .211), (.671, .222),
             (.564, .239), (.432, .244), (.29, .245), (.14, .232), (0., .22)]
    phase = k.rng.random()*tau

    def section(a, ring):
        r, h = ring
        u, v = outline[round(a*len(outline)/tau)]
        x, y = u*r, .55+(v-.55)*r
        x += .08*sin(2.1*y+phase)+.023*sin(9*y+2*x)
        y += .034*cos(6*x+phase)+.052*sin(2.37*x)
        z = h+.044*sin(3*x+phase)*cos(3*y)+.029*cos(5*y-3.7*x)
        speck = k.rng.uniform(-.17, .17)
        # 煎黄的柄比外皮浅；伞下两道深褐月牙不延伸到柄中央。
        toasted = k.mix("71330e", "db8129", .48+.25*sin(7*y+phase)+speck)
        grain = .2*sin(16*x+2*y)+.096*sin(9*y+x)+speck
        cream = k.mix("b05b21", "ffe6a0", .69+grain)
        color = k.mix(cream, toasted, (r-.69)*3.67)
        gill = min((abs(u)-.38)*7, (1.50-abs(u))*6, (.19-v)*7,
                   (r-.414)*6.2, (.973-r)*13)
        color = k.mix(color, "351307", gill+.18*sin(29*x+6*y))
        return (x, y, z), color

    _loft(k, "褐菇切片", len(outline), rings, section, .236)


def _parsley(k, size):
    # 欧芹每小叶有三片圆裂，叶脉附近略折起。
    for direction in (-1., .06, 1.16):
        def leaf(u, v):
            t = 2*u-1
            lobes = .79+.24*sin(5*pi*v)+.09*sin(11*pi*v)
            width = .46*sin(pi*v)**.63*lobes+.014
            y = v+.12*sin(v*pi)*abs(t)+.044*t
            return t*width*size, y*size, .13*v-.039+.09*abs(t)*sin(pi*v)

        with k.place(rot=(.045, .15*direction, direction)):
            k.grid("欧芹", 6, 17, leaf, lambda x, y, z: k.mix(
                "116023", "9cc639", .35+.38*cos(7*y)+.34*exp(-24*abs(x))),
                   wrap_u=False, rough=.35)


def mushroom_soup(k):
    _bisque(k)
    _drizzle(k)
    for x, y, z, angle, tilt, scale in (
            (-2.10, -.81, .068, .59, .13, 1.28), (1.93, -1.16, -.012, -.72, .19, 1.14),
            (.52, 2.02, .09, -.24, .08, 1.14)):
        with k.place((x, y, _LEVEL+z), (tilt, tilt*.63, angle), scale):
            _champignon(k)
    for x, y, turn, size in ((-2.17, 1.92, .96, 1.06), (3.18, .82, -.94, .82),
                             (-.23, -2.47, 2.8, .72)):
        with k.place((x, y, _LEVEL), (0., 0., turn)):
            _parsley(k, size)
    rng = k.rng
    liquid, garnish = _Surface(), _Surface()
    for part in k.parts:
        if part.name == "汤底 · 奶油蘑菇":
            liquid.add(part)
        elif part.name != "釉碗 · 白瓷汤盘":
            garnish.add(part)
    for _ in range(158):
        a = rng.random()*tau
        r = 7.67*sqrt(rng.random())
        x, y = r*cos(a), r*sin(a)
        if garnish(x, y) < _LEVEL+.01:
            grain = _season(k, x, y, liquid)
            # 中心落在汤里时，颗粒的棱角仍可能嵌进菇片或欧芹。
            if any(garnish(u, v) > z for u, v, z in grain.verts):
                k.parts.pop()
            else:
                garnish.add(grain)
