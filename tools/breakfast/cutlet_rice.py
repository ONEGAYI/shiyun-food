"""半盘浓咖喱配炸鸡排；一碗带皮照烧鸡腿饭。坐标以厘米计。"""
from math import atan2, cos, hypot, sin, tau
from random import Random

from flower_sides import _choy
from glazed_meats import _loft, _scatter, _signed_power
from kitchen import Kitchen
from noodler import _Surface
from rice_bowls import _Mound
from wok_favorites import _land


class _Rice(_Mound):
    """沿用连续的饭心和低卧的米腹；上面还有整块鸡肉，少排几圈。"""

    sides, rings = 114, 36

    def grains(self, count):
        # 饭肩最外沿靠饭心自身的软起伏，不另放会支出斜面的独粒。
        self.reserved.extend((p, .58) for p in self.rows[-1][::2])
        super().grains(count)


def _curry(k):
    # 先盛饭再浇汁，浓稠咖喱的后缘藏在饭下。沿浅碟内坡留一圈宽边。
    profile = ((0, .01), (7.73, 0), (8.22, 0), (8.89, .175), (9.21, .386),
               (9.08, .511), (8.79, .58), (8.14, .632), (7.43, .655),
               (6.65, .67), (5.7, .664), (4.79, .665), (3.9, .66),
               (3.01, .66), (2.14, .66), (1.22, .67), (0, .667))

    def flow(u, v):
        a = tau*u
        r, z = profile[round(v*(len(profile)-1))]
        r *= 1-.55*max(0., sin(a))**1.4+.009*cos(6*a)+.006*sin(15*a)
        x, y = r*cos(a), r*sin(a)
        if z > .45:
            z += .033*sin(1.6*x+y)*cos(1.79*y)+.013*sin(6*x-3*y)
        return x, y, z

    def color(x, y, z):
        edge = (hypot(x, y)/8.7)**5
        grain = .14*sin(7*x+3*y)+.09*cos(4*y-8*x)
        return k.mix("78300b", "e6971f", .45+grain+.16*sin(x+1.5*y)+.33*edge)

    k.grid("酱汁底 · 咖喱", 72, len(profile)-1, flow, color, rough=.196)


def _stew(k):
    # 土豆滚刀块和短段胡萝卜埋入芡汁，顶面也留一层咖喱色。
    potato = ((-5.73, -3.73, .94, .7), (-4.83, -5.08, 1.12, -.45),
              (-.45, -5.12, 1.16, .04), (1.41, -4.54, .94, -.68),
              (4.97, -5.37, .78, .17), (6.83, -.81, .91, -.56))
    carrot = ((-6.61, -2.12, 1.04, .51), (-3.32, -4.86, .94, -1.17),
              (-.13, -7.02, 1.12, .13), (4.45, -4.16, 1.14, .7),
              (6.86, -2.32, 1.08, -.28))
    for orange, chunks in enumerate((potato, carrot)):
        for x, y, size, turn in chunks:
            def glaze(a, b, z):
                film = .36+.78*(z-.65)+.11*sin(4*a+3*b)
                if orange:
                    return k.mix("ac430b", "ff7914", film)
                return k.mix("aa5109", "ffd166", film)

            with k.place((x, y, 0), rot=(0., 0., turn), scale=(size, size, 1.)):
                piece = k.ell("胡萝卜块" if orange else "土豆块", (0, 0, .53+.08*sin(x)),
                              (.74, .47, .376) if orange else (.82, .73, .431),
                              glaze, 12, 6, rot=(.28*sin(y), .22*cos(x), .09),
                              power=.61 if orange else .36, rough=.213)
            piece.verts = [(a+.31*(z-.5), b+.24*(z-.5), max(.018, z)) for a, b, z in piece.verts]


def _cutlet(k, width, reach, thickness, end):
    # 横向一刀贯穿浅肉芯、焦边和炸衣。两端的片一侧留圆头，不再露第二道白肉。
    phase = k.rng.random()*tau
    noise = Random(phase).uniform

    def cut(sign):
        if sign == end:
            return [(0., sign), (.46, .95*sign), (.79, .76*sign), (1., .46*sign)]
        return [(r, sign*t) for r, t in
                ((0., 1), (.43, 1), (.73, 1), (.81, 1), (.875, .997),
                 (.935, .98), (1., .902))]

    rows = cut(-1) + [(1., i/5) for i in range(-4, 5) if i*end < 2]
    rows += list(reversed(cut(1)))

    def section(a, ring):
        r, t = ring
        # 角度样本偏向看得见的上半面，错开相邻环，避免炸糠被拉成直纹。
        a += .49*cos(a)+.039*sin(17*t+13*a)
        crust = r >= .875 or end*t > .45
        flake = noise(-1., 1.)*r if crust else 0.
        y = reach*.5*r*cos(a)*(1+.045*sin(phase+3*a)+.048*t)
        buckle = .049*sin(2.55*y+phase)+.035*cos(5*y+2*t)
        z = .48*thickness*r*_signed_power(sin(a), .58)+buckle
        z += .126*flake+.042*r*sin(5*a+phase+2*t)
        x = .5*width*t+.56*z+.038*sin(2*y+phase)+.032*flake
        if crust:
            toast = .47+.17*sin(4*y-5*t+phase)+.54*flake+.14*z
            brown = k.mix("8f3104", "fa9315", toast)
            rgb = k.mix(brown, "ffda65", 1.83*toast-1.22)
        else:
            muscle = .62+.2*sin(11*y-7*z)+noise(-.18, .18)
            rgb = k.mix("db9961", "fff9e5", muscle)
        return (x, y+.053*flake, z), rgb

    return _loft(k, "炸鸡排", 44, rows, section, .41)


def _crumbs(k, meat):
    # 粗糠只落在朝上的炸衣上，不在平直的刀口撒一层黄点。
    rng, surface = k.rng, _Surface()
    for p in meat:
        surface.add(p)
    for p in meat:
        sites = [(x, y, z) for (x, y, z), (_, g, b) in zip(p.verts, p.colors)
                 if g-b > 45 and z > 1.48 and surface(x, y)-z < .04]
        for x, y, z in rng.sample(sites, min(30, len(sites))):
            with k.place((x, y, 0), rot=(.14, rng.uniform(-.42, .42), rng.random()*tau)):
                k.ell("酥糠", (0, 0, 0), (rng.uniform(.101, .213), .084, .093),
                      k.mix("c05308", "ffdb71", rng.random()), 5, 3, rough=.49, power=.61)
            _land(k, -1, surface, .061)


def _pickles(k, top):
    # 福神渍的薄片有折痕，一撮落在饭、咖喱和鸡排相接的位置。
    for i in range(13):
        x, y = -6.42+.62*cos(i*2.4), 3.24+.61*sin(i*2.4)
        with k.place((x, y, 0.), rot=(.31, .43*sin(i), i*.94)):
            k.ell("福神渍", (0., 0., 0.), (.62, .39, .112),
                  lambda a, b, z: k.mix("930617", "ff4324", .43+.42*sin(4*a)+z),
                  8, 4, power=.61, rough=.19)
        _land(k, -1, top, .044)


def curry_cutlet_rice(k: Kitchen):
    k.plate(21.8)
    with k.place(rot=(0, 0, .69)):
        first = len(k.parts)
        _curry(k)
        _stew(k)
        with k.place((0, 2.83, 0), scale=(1.22, .92, 1.)):
            rice = _Rice(k, Random(822), 5.21, 2.53, .32, .14, ("f4e7ce", "ffffff"))
            rice.grains(169)
        top = _Surface()
        for p in k.parts[first:]:
            top.add(p)
        cuts = ((-6.04, .24, 1.29, 3.77, 1.32, -1),
                (-3.84, -.59, 1.58, 5.74, 1.64, 0),
                (-1.73, -.27, 1.78, 6.41, 1.64, 0),
                (.42, -.11, 1.86, 6.76, 1.72, 0),
                (2.46, .14, 1.79, 6.17, 1.58, 0),
                (4.52, .55, 1.89, 5.12, 1.47, 0),
                (6.36, 1.19, 1.39, 3.54, 1.29, 1))
        start = len(k.parts)
        # 从远端逐片向镜头铺，斜刀背不能反向把相邻肉片一层层垫高。
        for x, y, width, length, height, end in reversed(cuts):
            with k.place((x, y, 0.), rot=(.321+.043*cos(x), .026*x, .031*sin(x))):
                _cutlet(k, width, length, height, end)
            _land(k, -1, top, .164)
        meat = k.parts[start:]
        _pickles(k, top)
    _crumbs(k, meat)


def _thigh(k, width, length, thick):
    # 鸡皮煎皱后再收汁。切开能看到一层皮下脂肪，酱色从褐皮渗下，不包一圈炸衣。
    phase = k.rng.random()*tau
    noise = Random(phase).uniform
    cut = ((0., 1.), (.23, 1.), (.44, 1.), (.65, 1.), (.78, .998),
           (.855, .996), (.906, .976), (.973, .93), (1., .846))
    rings = [(r, -t) for r, t in cut]+[(1., i/11) for i in range(-9, 10)]+list(reversed(cut))

    def section(a, ring):
        r, t = ring
        a += .37*cos(a)+.025*cos(8*a+17*t)
        y = .5*length*r*_signed_power(cos(a), .91)*(1+.058*cos(phase+3*a)+.085*t)
        wrinkle = sin(4*y+phase+1.7*t)+.46*cos(7*y-5*t)
        arc = .48*thick*r*_signed_power(sin(a), .69 if sin(a) > 0 else .44)
        z = arc+.14*sin(1.81*y+phase)+.11*r*wrinkle+.047*r*noise(-1, 1)
        x = .5*width*t-.43*z+.045*sin(3*y+phase)
        edge = r+.041*cos(6*y+phase)+.076*max(0., cos(3*y))**5
        if r == 1. or (arc > -.16 and edge > .929) or r > .958:
            sear = .49+.17*wrinkle+.23*sin(3*y-2*t)+.19*cos(8*y+5*t+phase)
            rgb = k.mix("390e03", "e7710d", sear+noise(-.21, .21))
        else:
            muscle = .45+.18*cos(8*y+5*z)+.19*sin(11*y-5*z)+noise(-.11, .11)
            rgb = k.mix("b06738", "ffe6b7", muscle+.22*arc)
            if arc > 0 and edge > .842:
                rgb = k.mix(rgb, "ffc376", .64)
        return (x, y, z), rgb

    return _loft(k, "照烧腿肉", 34, rings, section, .157)


def teriyaki_rice(k: Kitchen):
    k.bowl(15.9, 4.52)
    bowl = k.parts[0]
    bowl.colors = [k.mix("142e43", "418187", .59+.16*z+.113*cos(18*atan2(y, x)))
                   for x, y, z in bowl.verts]
    start = len(k.parts)
    rice = _Rice(k, Random(1823), 6.59, .88, .21, .167, ("f6e9d2", "ffffff"), depth=4.52)
    rice.grains(195)
    top = _Surface()
    # 先淋少量锅底收的汁，顺着米饭的凸凹渗开。
    for p in k.parts[start:]:
        for i, (x, y, z) in enumerate(p.verts):
            edge = y+.52*x+1.73+.78*sin(2*x+3*y)+.48*cos(6*y)
            stain = min(3.96-abs(edge), 5.54-hypot(x, y))
            p.colors[i] = k.mix(p.colors[i], "963807", .73*stain)
        top.add(p)
    meat = _Surface()
    with k.place((-.46, -.84, 0.), rot=(0., 0., -.58)):
        for x, y, width, length, height in (
            (-4.51, .14, 1.83, 3.68, 1.58), (-2.58, .13, 1.92, 5.49, 1.85),
            (-.53, -.13, 1.97, 6.08, 2.03), (1.64, -.24, 2.09, 5.76, 1.91),
            (3.69, .03, 1.81, 4.8, 1.69), (5.38, .56, 1.34, 3.21, 1.4),
        ):
            with k.place((x, y, 0.), rot=(.065, .034*x, .028*sin(x))):
                piece = _thigh(k, width, length, height)
            _land(k, -1, top, .17)
            meat.add(piece)
        first = len(k.parts)
        with k.place((3.56, 4.58, 0.), rot=(.214, -.115, 3.17), scale=.96):
            for side in (-1, 1, 0):
                _choy(k, side)
                # 厚梗压实在饭上，焯软的叶尖顺饭肩垂下。
                leaf = k.parts[-1]
                a, b, _ = leaf.verts[0]
                leaf.verts = [(x, y, z-.083*max(0., hypot(x-a, y-b)-2.45)**2)
                              for x, y, z in leaf.verts]
        _land(k, first, top, .109)
    _scatter(k, meat, 33, 5.04)
