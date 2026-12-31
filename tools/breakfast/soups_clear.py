"""三碗家常清汤。汤面为零，短排的露骨端和玉米横切面朝向来客。"""
from math import atan2, cos, exp, floor, hypot, pi, sin, sqrt, tau
from random import Random

from daylight import _cob
from glazed_meats import _loft, _signed_power
from kitchen import Kitchen
from noodler import _Surface
from simmered_dishes import _landing, _scallion


def _stock(k, first, name, deep, pale, oil):
    """汤面贴着食材上翘。薄油花沿食材散开，碗边浅处透出釉色。"""
    food = k.parts[first:]
    bed = _Surface()
    for p in food:
        bed.add(p)
    radius = 8.42

    def line(x, y):
        ripple = .027*sin(1.9*x+y)*cos(2.3*y-.72*x)+.014*cos(3.*x-2*y)
        return ripple+.067*(hypot(x, y)/radius)**32+.05*exp(-33*bed(x, y)**2)

    def water(u, v):
        s, t = 2*u-1, 2*v-1
        x, y = radius*s*sqrt(1-.5*t*t), radius*t*sqrt(1-.5*s*s)
        return x, y, line(x, y)

    def tint(x, y, z):
        rim = hypot(x, y)/radius
        wave = .13*cos(.89*x+1.6*y)+.09*sin(1.47*x-1.09*y)
        clear = k.mix(deep, pale, .32+.48*rim**3+wave+2*z)
        reflection = k.mix(clear, "e1e9ce", .63*rim**16)
        return k.mix(reflection, pale, .45-1.05*abs(bed(x, y)))

    k.grid("汤底 · "+name, 44, 44, water, tint, wrap_u=False, rough=.125)
    rng = Random(7417)
    for _ in range(42):
        a, r = rng.random()*tau, rng.uniform(2.94, 7.52)
        for i in range(rng.randint(2, 5)):
            x = r*cos(a)+rng.uniform(-.39, .39)
            y = r*sin(a)+rng.uniform(-.39, .39)
            if bed(x, y) > -.04:
                continue
            w = rng.uniform(.067, .32)*(.54 if i else 1.)
            with k.place((x, y, line(x, y))):
                k.lathe("香油花", ((0, -.045), (w, -.008), (.85*w, .028), (0, .021)),
                        lambda x, y, z: k.mix(pale, oil, hypot(x, y)/w), seg=8, rough=.13)
    return _landing(food)


def _melon(k, phase):
    # 从一圈去皮冬瓜上切下带弧度的厚扇片。靠瓜瓤一侧较窄，还留些剜籽的凹痕。
    rings = ((0, -.96), (.82, -.96), (.96, -.91), (1, -.78), (1, -.42),
             (1, .01), (1, .45), (1, .85), (.98, .96), (.91, 1), (.78, 1),
             (.65, 1), (.49, 1), (.24, 1), (0, 1))

    def slice_at(a, ring):
        r, t = ring
        u = r*_signed_power(cos(a), .39)
        v = r*_signed_power(sin(a), .43)
        bite = max(0, v)**4*(.094*sin(9*u+phase)+.049*cos(5*u+7*t))
        x = 1.65*u*(.88-.17*v+.113*sin(phase)*t)
        y = 1.31*v+.33*u*u+bite
        z = .97*t-.19*v+.21*u*cos(phase)+.14*bite
        fibre = .045*sin(13*x+3*v+phase)+.038*sin(7*y+3*z)
        white = k.mix("b2bf8b", "fffef1", .53+.23*t+.28*v+fibre)
        edge = k.mix("6a913e", "dbea9a", .51+.27*t+.19*sin(3*x+phase))
        return (x, y, z), k.mix(white, edge, (-v-.62)*2.71+fibre)

    _loft(k, "冬瓜", 28, rings, slice_at, .188)


def _cut_meat(k, phase, chicken=False, bone=True):
    # 由髓心向外依次走过环骨、瘦肉、收紧的皮脂；骨和肉共面相接。
    nose = 1.01 if chicken else 1.13+.11*cos(phase)
    end = ((0, nose-.02), (.16, nose-.012), (.23, nose+.01), (.265, nose+.04),
           (.355, nose+.04), (.42, nose), (.446, .96), (.57, .955),
           (.79, .928), (.925, .88), (1, .72))
    rings = [(r, -t) for r, t in end]+[(1, j*.125) for j in range(-5, 6)]+list(reversed(end))

    def section(a, ring):
        r, t = ring
        side = sin(a+.53*cos(phase)+.32*sin(3*t))
        bundle = .62*sin(8*a+phase+.78*t)+.38*sin(15*a-phase+.81*sin(4*t))
        fold = .62*sin(3*a+phase+1.1*t)+.38*cos(5*a+3*t)
        meat = max(0, (r-.42)/.58)
        girth = r*(1+.129*fold+.077*meat*bundle+.081*cos(4*t+phase))
        y = girth*_signed_power(cos(a), .79)-.19*(1-r)+.11*cos(2*t+phase)
        z = girth*_signed_power(sin(a), .77)+.26*(1-r)+.14*cos(1.6*t+phase)
        if chicken:
            y *= 1.22-.28*t+.09*cos(phase)
            z += .19*meat*cos(3*a+phase)*t+.19*y*sin(phase)
            x = 1.42*t+.29*y-.24*z+.09*r*cos(5*a+phase)
            if not bone:
                # 无骨的宽肉顺纤维撕开，表皮皱褶卷到切口边上。
                x += .12*cos(8*y+phase)*t
                z += .23*(1-r)*t+.18*meat*sin(5*a+t)
        else:
            x = (1.59+.16*sin(phase))*t+.16*y-.12*z+.09*meat*sin(6*a+t)
        grain = .46+.31*bundle+.115*sin(7*y-11*z+phase)+.13*z
        if bone and r <= .23:
            colour = k.mix("54241d", "a66043", grain)
        elif bone and r <= .42:
            colour = k.mix("d1ae84", "fff4d7", .72+.21*bundle)
        elif chicken and side > -.19+.21*cos(phase)-.12*cos(4*t) and r > .86:
            pore = .22*sin(15*x-9*a)*cos(13*y)
            colour = k.mix("c0843a", "fff4bd", .62+.29*fold+.15*side+pore)
            z += .108*fold+.093*pore
        else:
            dark, pale = ("9d694d", "ffeaca") if chicken else ("784836", "e5c19f")
            flesh = k.mix(dark, pale, grain+.13*fold)
            fat = max(0, 1-abs(side-.66-.11*sin(4*t+phase))*4.1)
            colour = k.mix(flesh, "ffedca", fat*.89*meat)
        return (x, y, z), colour

    _loft(k, "带皮鸡块" if chicken else "小排", 24 if chicken else 32, rings, section, .22)


def melon_rib_soup(k: Kitchen):
    k.bowl(18.2, 5.8)
    first = len(k.parts)
    for i, (x, y, z, yaw, tilt, size) in enumerate((
        (-4.39, 2.83, -.46, -.67, .19, .96), (-.93, 4.9, -.23, .14, .26, 1.04),
        (4.94, 2.16, -.39, 1.39, -.18, .91), (1.43, .45, .14, -.38, -.28, 1.11),
        (-4.87, -.47, -.31, .94, -.21, .98), (-3.31, -3.86, -.39, .63, -.32, 1.03),
        (.56, -5.22, -.45, -.46, .23, .89), (4.21, -3.42, -.18, .82, -.3, .96),
    )):
        with k.place((x, y, z), (tilt, .16*cos(i), yaw), size):
            _melon(k, 1.8*i)
    for i, (x, y, z, yaw, tilt, size) in enumerate((
        (2.47, 3.79, .25, -1.88, -.38, 1.02), (-1.08, 2.17, .21, .19, -.23, 1.08),
        (-1.87, -.79, .42, -.83, -.38, 1.08), (4.59, -.57, .07, -1.27, -.17, .88),
        (.99, -2.77, -.12, -3.02, -.13, 1.01),
    )):
        with k.place((x, y, z), (.27*sin(i), tilt, yaw), size):
            _cut_meat(k, i*1.75)
    rest = _stock(k, first, "冬瓜骨汤", "b7a566", "fffde4", "d3a244")
    rng = Random(6918)
    for x, y in ((-.92, .38), (-1.84, -.27), (1.32, -.39), (1.76, 1.36), (2.02, 1.78),
                 (4.71, -.46), (-4.01, -2.17), (-3.48, -2.5), (.18, -3.46), (-2.8, 3.76),
                 (3.76, 2.93), (-.57, 2.28), (-.17, 2.43)):
        rest(_scallion(k, rng, x, y, rng.uniform(.7, 1.07)))


def _daikon(k, phase):
    # 把柱状根纵分成扇形。保留一段外弧，两个刀面在靠近萝卜芯的一角相遇。
    half = 1.18+.23*cos(phase)
    radius = 1.87+.14*sin(phase)
    edge = []
    for i in range(19):
        a = half*(i/9-1)
        edge.append((radius*sin(a), 1.26-2.32*cos(a)))
    left, right = edge[0], edge[-1]
    tip = .24*sin(phase), 1.26
    for (x, y), (u, v) in ((right, tip), (tip, left)):
        for j in range(1, 10):
            f = j/10
            edge.append((x+f*(u-x), y+f*(v-y)))
        if (u, v) == tip:
            edge.append(tip)

    # 煨软的三个角轻轻收圆；上刀面斜穿过一截萝卜，不与下刀面平行。
    outline = []
    for i, (x, y) in enumerate(edge):
        a, b = edge[i-1]
        c, d = edge[(i+1) % len(edge)]
        outline.append((x+.21*(a+c-2*x), y+.21*(b+d-2*y)))
    rings = ((0, -1), (.74, -1), (.94, -.98), (1, -.89), (1, -.47), (1, -.18),
             (1, .1), (1, .32), (1, .57), (1, .79), (.98, .89), (.945, .955),
             (.88, .987), (.79, 1), (.68, 1), (.53, 1), (.39, 1), (.25, 1), (.12, 1), (0, 1))

    def cut(a, ring):
        r, t = ring
        x, y = outline[round(a*len(outline)/tau)]
        width = r*(1.08-.085*t-.087*max(0,t))
        x, y = width*x, width*y
        ray = atan2(x-tip[0], tip[1]-y)
        strand = .6*cos(22*ray+phase)+.4*sin(35*ray+.28*t)
        h = .78+.16*y+(.19*cos(phase)-.09)*x
        z = t*h+.065*y+.009*strand+.025*cos(3*x+phase)*sin(2*y)
        # 横切处白色的维管束向外散开，越靠弧面，背后的暖汤色越透得进来。
        outer = hypot(x-tip[0], y-tip[1])/2.32
        light = .67-.52*outer**2+.19*strand+.17*sin(3*y+phase)
        jade = k.mix("899991", "e5efea", light)
        thin = .38*outer**2+.16*r+.22*max(0, 1-h)
        return (x+.16*t*sin(phase), y+.1*t, z), k.mix(jade, "c8ac85", thin)

    _loft(k, "白萝卜", len(outline), rings, cut, .114)


def _warm_daikon(k, radishes, stock):
    # 取同一位置的汤光，入格时背光的侧壁也能透出金茶色。
    cells = {}
    for (x, y, _), color in zip(stock.verts, stock.colors):
        cells.setdefault((floor(x), floor(y)), []).append((x, y, color))

    for p in radishes:
        for i, (x, y, z) in enumerate(p.verts):
            wet = exp(-24*max(0, abs(z-.155)-.15)**2)
            color = p.colors[i]
            if wet > .01:
                u, v = floor(x), floor(y)
                _, _, (r, g, b) = min(
                    (point for a in range(u-1, u+2) for c in range(v-1, v+2)
                     for point in cells.get((a, c), ())),
                    key=lambda point: (point[0]-x)**2+(point[1]-y)**2)
                light = (255, 254-.42*(r-g), max(162, 252-1.04*(r-b)))
                color = k.mix(color, light, wet)
            p.colors[i] = k.mix(color, "fffcea", .36*exp(-31*(z-.5)**2))


def _root(k, phase, carrot=False):
    if not carrot:
        return _daikon(k, phase)
    # 胡萝卜转刀两次，留一面外弧。
    rings = ((0, -1), (.62, -1), (.88, -1), (.975, -.96), (1, -.84), (1, -.33),
             (1, .2), (1, .73), (.974, .94), (.93, .986), (.86, 1), (.63, 1),
             (.52, 1), (.42, 1), (.26, 1), (0, 1))

    def section(a, ring):
        r, t = ring
        side = r*_signed_power(cos(a), .63)
        s = sin(a)
        back = r*_signed_power(s, .34 if s > 0 else .86)
        pulp = .09*sin(11*side+2*t+phase)+.06*cos(14*back-phase)
        x = 1.22*side*(.81-.26*t)+.19*t
        y = 1.13*back*(.91+.17*t)+.18*side
        z = .95*t+.21*side+.36*back*cos(phase)
        shade = .27+.19*t+.11*side+pulp+.18*abs(cos(phase))
        bright = k.mix("bd3905", "ff8e10", shade+.22)
        colour = k.mix(bright, "ffc147", .38-3*abs(r-.46))
        return (x, y, z), colour

    _loft(k, "胡萝卜", 22, rings, section, .19)


def corn_chicken_soup(k: Kitchen):
    k.bowl(18.2, 5.8)
    first = len(k.parts)
    # 横切的短穗：一截朝上露芯，另外两截斜卧，能看到粒冠沿穗轴排开的纵沟。
    rng = Random(7183)
    for x, y, z, tilt, yaw, length in ((-3.42, 2.98, -.11, .15, -.14, 2.38),
                                       (3.91, 1.53, -.21, 1.59, -1.06, 2.44),
                                       (-1.1, -3.87, -.39, .97, 1.36, 2.29)):
        with k.place((x, y, z), (tilt, 0, yaw)):
            with k.place((0, 0, -length/2)):
                start = len(k.parts)
                _cob(k, rng, 4, length, 1.79, .012)
                for p in k.parts[start+1:]:
                    p.rough = .195
                    p.colors = [k.mix(c, "ffbc08", .21) for c in p.colors]
    for i, (x, y, z, yaw, size) in enumerate((
        (.33, 4.68, -.05, -.21, 1.07), (3.34, 4.55, -.39, 1.25, .91),
        (-5.16, -.34, -.28, -.94, 1.1), (1.69, -.98, .19, -.71, .98),
        (-4.1, -4.02, -.39, .67, .92), (3.36, -4.38, -.19, 1.7, 1.02),
    )):
        with k.place((x, y, z), (.24*cos(i), .21*sin(i), yaw), size):
            _root(k, 1.45*i, True)
    for i, (x, y, z, yaw, size) in enumerate((
        (.39, 1.79, .42, -.36, 1.08), (-2.11, -.45, .15, -1.09, 1.08),
        (-4.58, -2.28, -.31, -3.06, .85), (4.57, -1.96, -.16, .14, .98),
        (1.36, -3.46, .2, -1.58, .94),
    )):
        with k.place((x, y, z), (.33*sin(i), -.34, yaw), size):
            _cut_meat(k, .81+1.68*i, chicken=True, bone=i in (1, 3))
    _stock(k, first, "玉米鸡汤", "be8628", "fff5af", "ffa908")


def _beef(k, phase):
    # 肉束沿长轴蜷缩，夹层的浅筋在切口转弯，肥边煨软后比断面亮。
    end = ((0, 1), (.21, 1), (.42, 1.03), (.59, .99), (.72, .98),
           (.9, .94), (1, .82))
    rings = [(r, -t) for r, t in end]+[(1, j*.14) for j in range(-5, 6)]+list(reversed(end))

    def section(a, ring):
        r, t = ring
        ridge = .68*cos(9*a+phase+.54*sin(3*t))+.32*sin(14*a-.93*t+phase)
        bend = .091*sin(3*a+phase+.76*t)+.095*cos(6*a-3*t)
        puff = r*(1+bend+.122*ridge+.068*cos(6*t+phase))
        y = puff*_signed_power(cos(a), .6)+.12*sin(3*t+phase)
        z = puff*_signed_power(sin(a), .65)+.14*cos(3*t+phase)
        x = (1.33+.19*sin(phase))*t+.23*y+.16*sin(5*y+phase)*z+.158*r*t*ridge
        fibres = sin(10*y-7*z+phase+3*t)*cos(7*z+phase)
        tone = .43+.52*r*ridge+.13*abs(t)+.22*fibres+.085*z
        muscle = k.mix("422217", "ae7653", tone)
        seam = abs(z-.36-.21*cos(3*y+phase)+.14*sin(4*t+phase))
        tendon = max(0, 1-5.5*seam)
        fat = max(0, sin(a+.63*cos(phase)+.29*sin(4*t+phase)))**16*r
        return (x, y, z), k.mix(muscle, "ffe5ab", max(.94*tendon, .91*fat))

    _loft(k, "清炖牛腩", 34, rings, section, .224)


def _coriander(k, phase):
    # 一片芫荽的掌状浅裂，顺中脉略向内收起。
    def leaf(u, v):
        a = u*tau
        arc = sin(pi*v)**.65 if 0 < v < 1 else 0.
        s = arc*cos(a)
        lobes = 1+.27*cos(7*pi*v+phase)+.1*cos(14*pi*v+phase)
        x = (v-.5)*1.61
        y = s*lobes*(.25+.44*v)
        z = .125*abs(s)+.09*sin(v*pi+phase)+.034*arc*sin(a)+.058*cos(7*v)*s
        return x, y, z
    return k.grid("香菜叶", 10, 18, leaf,
                  lambda x, y, z: k.mix("17521c", "96cd3b", .25+1.43*z+.37*exp(-80*y*y)),
                  rough=.26)


def radish_beef_soup(k: Kitchen):
    k.bowl(18.2, 5.8)
    first = len(k.parts)
    for i, (x, y, z, yaw, size) in enumerate((
        (-4.06, 3.83, -.24, .27, 1.08), (.24, 4.97, -.39, -.69, 1.23),
        (4.52, 2.53, -.37, .66, 1.21), (-5.22, -.86, -.12, 2.27, 1.12),
        (-1.82, .69, .02, -.65, 1.08), (3.57, -1.42, -.24, -.92, 1.16),
        (.79, -4.38, -.36, -.72, 1.16), (-2.98, -4.12, -.28, .62, 1.15),
    )):
        with k.place((x, y, z), (.13*cos(i), .11*sin(i), yaw), size):
            _root(k, 1.27*i)
    for i, (x, y, z, yaw, size) in enumerate((
        (-2.15, 3.44, .23, -.96, .92), (2.29, 3.64, .26, -1.09, 1.03),
        (-4.35, 1.46, -.11, .34, .93), (1.14, 1.29, .48, -.41, 1.13),
        (-4.81, -2.7, -.08, -.6, .87), (-1.75, -2.09, .19, .36, 1.1),
        (.84, -1.5, .37, -1.2, 1.03), (5.61, -.39, -.21, 1.42, .91),
        (3.87, -3.85, -.24, .77, .94),
    )):
        with k.place((x, y, z), (.35*sin(i), -.43*cos(i), yaw), size):
            _beef(k, .56+1.61*i)
    radishes = [p for p in k.parts[first:] if p.name == "白萝卜"]
    surface = len(k.parts)
    rest = _stock(k, first, "清炖牛汤", "824820", "ffeeaf", "db9821")
    _warm_daikon(k, radishes, k.parts[surface])
    for i, (x, y, yaw, size) in enumerate(((-.46, 1.35, 2.62, .91), (.36, 1.76, 1.51, 1.),
                                          (1.03, 1.13, .53, .86), (-1.85, -1.35, -.92, .73),
                                          (-2.46, -1.23, -2.37, .88))):
        with k.place((x, y, 0), (0, 0, yaw), size):
            rest(_coriander(k, .58*i), .037)
    rng = Random(8836)
    for x, y in ((-.16, -.03), (-.53, -.68), (.24, -.54), (.48, -.31), (2.13, -.45),
                 (1.57, -2.19), (-3.31, 1.65), (2.18, 2.31), (-2.75, -3.75)):
        rest(_scallion(k, rng, x, y, rng.uniform(.71, 1.12)))
