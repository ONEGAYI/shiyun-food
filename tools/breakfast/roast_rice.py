"""广式蜜汁叉烧饭和鳗重。食物在各自的饭面上落座，单位为厘米。"""
from math import cos, exp, hypot, pi, sin, tau
from random import Random

import numpy as np

from kitchen import Kitchen
from noodler import _Surface
from rice_bowls import _Mound, _grain


class _PlateRice(_Mound):
    # 只有饭肩露在肉片外，中央的饭心不用白饭单碗的面数。
    sides, rings = 108, 33


def _barbecue(k):
    """沿梅头肉斜切；糖衣在外圈卷边，横切面的脂纹稍斜、断续。"""
    phase = k.rng.uniform(0, tau)
    colors = {}
    # 从远侧绕过刀面到近侧，再经焦壳兜回去。
    profile = [(1., .09), (.98, .27), (.91, .37)]
    profile += [(s/10, .395) for s in range(8, -9, -1)]
    profile += [(-.92, .36), (-1., .22), (-1., -.14), (-.91, -.31),
                (-.61, -.34), (0., -.34), (.66, -.34), (.94, -.28), (1., -.12)]

    def point(u, v):
        t = 2*v-1.
        s, h = profile[round(u*len(profile))]
        edge = (1-t**4)**.44
        w = edge*(1+.093*sin(5*t+phase)+.058*cos(13*t+phase)-.119*t)
        x = 2.85*t+.125*s*edge
        y = 1.43*s*w+.18*sin(3*t+phase)+.36*t
        fiber = sin(14*y-8*x+phase)+.61*cos(16*x+13*y)
        z = h*edge+.09*sin(4*t+phase)+.079*cos(2*y+phase)+.029*fiber-.18*t*t
        p = x, y, z
        rind = max(abs(s), abs(t)**1.85)
        sear = .56+.27*sin(7*x+3*y+phase)+.24*cos(8*y-2*x)+.22*fiber
        shell = k.mix("4a0f06", "dc3007", sear+.24*h)
        lean = k.mix("a83220", "ffaf85", .54+.22*fiber+.17*sin(7*y-3*x)+.12*sin(phase))
        streak = abs(s-.43*t-.17*sin(4*t+phase)-.09*cos(8*t))
        fat = k.mix("ffa15d", "ffedc8", .62+.3*fiber)
        meat = k.mix(lean, fat, 1.50-5.7*streak+.24*sin(8*t+phase))
        colors[p] = k.mix(meat, shell, 5.4*(rind-.602)+.14*fiber+.18*sin(phase)) if h > .3 else shell
        return p

    k.grid("叉烧斜片", len(profile), 24, point, lambda *p: colors[p], rough=.181)


def _greens(k):
    phase = k.rng.uniform(0., tau)
    colors = {}

    def point(u, v):
        a = tau*u
        # 菜梗沿中脉伸进叶片；两翼起皱，菜尖卷回饭面。
        t = min(1., max(0., (v-.32)*2.2))
        width = (.36*(1-t)+1.17*sin(pi*v)**.72*t)*min(1., 36*v)
        edge = cos(a)*width*(1+.15*t*sin(36*v+phase))
        depth = (.35*(1-t)+.115*t)*min(1., 36*v, 12*(1-v))
        y = edge+.22*sin(6*v+phase)
        z = (depth*sin(a)+.24*edge**2+.14*edge*sin(23*v+phase)
             +.13*sin(12*v+phase)-.39*(2*v-1)**2)
        p = 6.64*v, y, z
        streak = .14*cos(15*edge+2*v)+.16*sin(31*v+phase)
        stem = k.mix("6fb816", "d7f675", .62+streak-.65*v)
        leaf = k.mix("075026", "47b823", .41+streak+.34*exp(-17*edge*edge))
        colors[p] = k.mix(stem, leaf, t)
        return p

    k.grid("菜心", 16, 24, point, lambda *p: colors[p], rough=.24)


def _drape(surface, part):
    # 局部依肉面与饭肩高度垂落。以半厘米的圆弧过渡，避免压着一点就翘起整片。
    x, y, z = np.asarray(part.verts).T
    support = np.array([surface(a, b) for a, b in zip(x, y)])-z
    # 大片鳗鱼分批探高，不保留整张点对距离表。
    rise = np.empty(len(x))
    for start in range(0, len(x), 128):
        rows = slice(start, start+128)
        distance = np.sqrt((x[rows, None]-x)**2+(y[rows, None]-y)**2+.25)-.5
        rise[rows] = np.max(support-.82*distance, axis=1)
    part.verts = list(zip(x.tolist(), y.tolist(), (z+rise-.157).tolist()))
    surface.add(part)


def char_siu_rice(k: Kitchen):
    k.plate(21.8)
    hill = _PlateRice(k, Random(782), 7.45, 2.39, .21, .152, ("eddebf", "fffefa"))
    surface = _Surface()
    surface.add(k.parts[-1])
    for x, y, turn, scale in ((6.82, -.28, 2.33, 1.11), (6.23, 1.61, 2.67, 1.09),
                              (4.98, 3.75, 2.87, .93)):
        with k.place((x, y, 0.), (.02, -.17, turn), scale):
            _greens(k)
        _drape(surface, k.parts[-1])
    # 从后排向前搭，后沿略微抬起靠在上一片上。
    cuts = ((-2.02, 3.98, -.13, .21, .96), (-2.84, 2.08, .24, .31, 1.07),
            (-3.07, .54, .39, .15, 1.11), (-3.27, -1.03, .45, .27, 1.02),
            (-2.51, -3.12, .48, .54, 1.02), (1.67, 1.51, .12, .53, 1.01),
            (2.37, -.38, .42, .29, 1.05), (2.91, -2.47, .46, .41, 1.08),
            (.73, -4.05, .54, .71, .96))
    for x, y, tilt, turn, size in cuts:
        with k.place((x, y, 0.), (tilt, .078*x, turn), size):
            _barbecue(k)
        hill.reserved.append(((x, y, surface(x, y)), 2.4))
        _drape(surface, k.parts[-1])
    hill.grains(430)


def _jubako(k):
    """黑溜外漆、朱红内壁，口沿有一道细金线。外壁和底足同一张闭合网。"""
    profile = [(0., -2.69, "211616"), (.77, -2.69, "231616"),
               (.79, -2.93, "251815"), (.84, -2.93, "2a1714"), (.85, -2.66, "241419"),
               (.946, -2.63, "2f1816"), (.96, -2.58, "491e18"), (.966, -2.49, "241415"),
               (.969, -2.34, "461e19"), (.97, -2.29, "a45b28"), (.972, -2.24, "331918"),
               (.992, .24, "371718"), (.996, .37, "411d17"), (.999, .43, "af6830"),
               (1., .495, "e9af54"), (.998, .556, "9e391d"), (.992, .59, "741912"),
               (.956, .59, "c63b16"), (.949, .529, "b82e0f"), (.944, .39, "ac250f"),
               (.924, -2.08, "831906"), (.907, -2.19, "8b1f0e"),
               (.875, -2.21, "a52a16"), (0., -2.21, "8a2110")]
    colors = {}

    def point(u, v):
        side, step = divmod(round(u*32), 8)
        a = (side+step/7)*pi/2
        r, z, tint = profile[round(v*(len(profile)-1))]
        x = (7.77 if side in (0, 3) else -7.77)+.59*cos(a)
        y = (6.11 if side < 2 else -6.11)+.59*sin(a)
        p = r*x, r*y, z
        colors[p] = tint
        return p

    k.grid("漆重箱", 32, len(profile)-1, point, lambda *p: colors[p], rough=.206)


def _box_rice(k):
    # 贴近内壁但留出端盘惯性的空隙；边角可看见蒲烧汁浸入白米。
    colors = {}
    foot = ((0., -2.21), (.96, -2.21), (1., -2.04), (1., .13))

    def point(u, v):
        i = round(v*31)
        a = tau*u
        r, z = foot[i] if i < len(foot) else ((31-i)/28, .478)
        d = r/(cos(a)**16+sin(a)**16)**(1/16)
        x, y = 7.29*d*cos(a), 5.91*d*sin(a)
        tuft = sin(3.6*x+1.9*y)*cos(3.8*y-.49*x)+.71*sin(11*x-7*y)
        if i >= len(foot):
            z += .113*tuft+.14*(1-r*r)
        p = x, y, z
        stain = .71+.27*sin(1.7*x+y)+.21*cos(3*y-.7*x)+.24*tuft
        colors[p] = k.mix("ce8638", "fffef6", stain)
        return p

    bed = k.grid("饭心", 116, 31, point, lambda *p: colors[p], rough=.35)
    surface = _Surface()
    surface.add(bed)
    rng = Random(741)
    for _ in range(608):
        x, y = rng.uniform(-7.09, 7.09), rng.uniform(-5.77, 5.77)
        if abs(y) < 4.21 and abs(x) < 6.14 and abs(abs(x)-2.22) > .37:
            continue
        z = surface(x, y)
        if z < .22:
            continue
        with k.place((x, y, z), (0., 0., rng.uniform(0., pi))):
            _grain(k, rng, ("dc9852", "fffef0"))
    return surface


def _kabayaki(k, width, length, tail):
    """顺着鳗身纵向取截面。中缝收低，斜向肌节在脊上鼓起、两缘焦卷。"""
    phase = k.rng.uniform(0., tau)
    colors = {}
    # 横剖面从左到右是两瓣软肉，再沿皮底返回。
    profile = [(-1., .25), (-.992, .62)]
    profile += [(s/14, 1.) for s in range(-13, 14)]
    profile += [(.992, .68), (1., .25), (.992, .04)]
    profile += [(s/14, 0.) for s in range(13, -14, -1)]
    profile += [(-.992, .04)]

    def point(u, v):
        s, h = profile[round(u*len(profile))]
        i = round(56*v)
        t = min(1., max(0., (i-1)/54))
        y = (t-.5)*length+.25*s*sin(phase)+.097*sin(5*s+phase)
        w = 1-.08*(2*t-1)**4-tail*t**3+.043*sin(14*t+phase)+.033*cos(38*t+phase)
        x = width*s*w+.111*sin(8*t+phase)+.054*cos(16*t+4*s)
        # 两片鱼肉受热收紧，脊沟两侧有斜向的肌瓣和零星焦斑。
        a = abs(s)
        arch = 1-exp(-14*s*s)
        grain = 7.89*y-3.04*a+1.18*sin(4*y+phase)+.57*sin(8*s+phase)+1.51*s
        seam = (.5+.5*cos(grain))**3
        grill = sin(8*x-3*y+phase)*cos(5.4*y+3*s)+.42*sin(15*x+8*y)
        rise = .665+.478*arch-.153*seam+.075*grill+.066*sin(3*y+phase)-.453*a**4
        bottom = .053*sin(2*y+phase)-.083*t*t+.063*a
        if i in (0, 56):
            # 刀口压成一线，纵向最后两圈围出浅色的鱼肉断面。
            p = x, y+(.033 if i else -.033), bottom+.43*rise
            colors[p] = k.mix("c46d23", "ffdc90", .73+.28*grill)
        else:
            p = x, y, bottom+h*rise
            spice = .48+.26*grill+.17*arch-.38*seam+.21*sin(5*y-2*x+phase)
            glaze = k.mix("872102", "f98b26", spice)
            burn = -.25*grill+.39*seam+.85*a**6+.34*exp(-80*s*s)-.13+.19*sin(6*x+3*y)
            toasted = k.mix(glaze, "2b0d05", burn)
            flesh = k.mix("88421a", "ffe28e", .67+.3*grill)
            skin = k.mix("2c1916", "5b3115", .55+.43*grill)
            colors[p] = skin if h < .1 else (flesh if h < .4 else toasted)
        return p

    k.grid("蒲烧鳗", len(profile), 56, point, lambda *p: colors[p], rough=.168)


def eel_rice(k: Kitchen):
    _jubako(k)
    surface = _box_rice(k)
    for x, y, turn, w, length, tail in ((-4.32, .08, .016, 2.19, 10.51, .02),
                                        (0., -.11, -.026, 2.18, 10.74, .07),
                                        (4.25, .07, .059, 2.06, 10.23, .37)):
        with k.place((x, y, 0.), (0., 0., turn)):
            _kabayaki(k, w, length, tail)
        _drape(surface, k.parts[-1])
