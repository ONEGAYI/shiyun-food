"""沿鸭边腿斜斩，连皮、骨和刀面放样。以厘米为单位。"""
from math import ceil, cos, exp, pi, sin
from random import Random

import numpy as np

from glazed_meats import _loft
from kitchen import Kitchen
from noodler import _Surface
from wok_favorites import _land, _sauce


# 刀位、偏向、半宽、下缘、上缘。宽扁的后腿偏向一侧，收紧的皮一直裹到胫骨根部。
_CUTS = (
    ((-6.32, -1.03, 2.47, 0, 2.56), (-5.74, -.94, 3.06, 0, 2.93),
     (-4.97, -.81, 3.47, 0, 3.07)),
    ((-4.72, .17, 3.83, 0, 3.31), (-3.75, .16, 4.39, 0, 3.56),
     (-2.94, .22, 4.51, 0, 3.72)),
    ((-2.66, -.23, 4.43, 0, 3.71), (-1.59, -.31, 4.42, 0, 3.79),
     (-.69, -.21, 4.10, 0, 3.96)),
    ((-.40, .41, 4.12, 0, 4.05), (.32, .77, 3.93, 0, 3.94),
     (1.10, 1.08, 3.46, 0, 3.73)),
    ((1.32, .42, 3.16, 0, 3.53), (1.96, .70, 2.89, 0, 3.61),
     (2.48, 1.08, 2.37, .09, 3.32), (3.18, 1.18, 1.69, .22, 3.10),
     (3.78, 1.16, 1.19, .48, 2.57), (4.17, 1.14, .91, .68, 2.26),
     (4.49, 1.11, .71, .86, 2.11), (4.67, 1.09, .74, .84, 2.09),
     (4.86, 1.08, .54, .91, 1.98)),
)
_ANKLE = (
    (4.98, 1.07, .452, .99, 1.89), (5.22, 1.05, .396, 1.04, 1.82),
    (5.58, 1.02, .358, 1.09, 1.78), (6.13, .92, .321, 1.12, 1.77),
    (6.62, .82, .323, 1.11, 1.79), (7.11, .68, .365, 1.07, 1.80),
    (7.42, .61, .447, 1.02, 1.89), (7.67, .56, .628, .87, 2.04),
    (7.94, .51, .755, .75, 2.18), (8.35, .41, .859, .72, 2.29),
    (8.58, .37, .792, .78, 2.27), (8.72, .34, .69, .86, 2.12),
    (8.83, .32, .48, 1.11, 1.95), (8.87, .32, 0, 1.48, 1.48),
)


def _slice(k, u, r, y, z, s, grain):
    # 髓心、骨壁、深色贴骨肉向外过渡到浅色熟肉，斜向细丝在筋膜两侧换向。
    fibre = sin(16*z+7*y+2*sin(2*y+u))+.65*cos(12*y-17*z)
    light = .48+.24*fibre+grain
    if r <= .085:
        return k.mix("38130e", "933e22", light)
    if r <= .161:
        return k.mix("d49552", "ffebba", light+.14)
    if r >= .90 and s > -.12:
        return k.mix("d79055", "fff2cc", light+.16)
    lean = k.mix("84412c", "f6c5a7", light+.11*s)
    seam = z+.24*y-1.54+.24*sin(1.6*y+.7*u)
    lean = k.mix(lean, "f2c297", .74*exp(-(seam/.103)**2))
    return k.mix("6c2d1b", lean, 3.1*(r-.14))


def _glaze(k, u, a, s, fold, pore, grain):
    # 酱皮在肌肉隆起处色薄，侧缘卷褶和鸭皮毛孔里的卤色深。
    light = .44+.12*s+.12*fold+.13*sin(1.6*u-3*a)+grain-.22*pore
    skin = k.mix("460e05", "cf5119", light)
    skin = k.mix(skin, "ffac54", 1.46*(light-.73))
    if u < 4.6:
        return skin
    # 胫骨中段露出蜜色骨干；两端仍附着收紧的深褐色筋皮。
    line = sin(5*a+.74*u)+.43*cos(9*a-u)
    amber = .34+.14*line+.13*s+grain+.39*exp(-((u-6.3)/1.41)**4)
    bone = k.mix("491508", "ffb55a", amber)
    return k.mix(skin, bone, 2.4*(u-4.6))


def _pores(k, part, seed):
    # 在较宽的朝上皮面内插单个凹点或油珠，沿用三角形边界，避免另贴一层斑点。
    rng = Random(seed)
    triangles = np.asarray(part.faces)
    xyz = np.asarray(part.verts)[triangles]
    rgb = np.asarray(part.colors)[triangles]
    a, b, c = xyz.transpose(1, 0, 2)
    normal = np.cross(b-a, c-a)
    area = np.linalg.norm(normal, axis=1)
    longest = np.linalg.norm(xyz-np.roll(xyz, 1, axis=1), axis=2).max(1)
    skin = (xyz[:, :, 2].min(1) > 1.55) & (rgb[:, :, 2].max(1) < 66)
    for i in np.flatnonzero(skin & (area > .023) & (normal[:, 2] > .38*area)):
        if rng.random() > .44:
            continue
        pore = rng.random() < .72
        # 最短高的三分之一是重心到边的余量；瘦长的面只能压浅孔。
        rise = area[i]/longest[i]*rng.uniform(.08, .13)*(-1 if pore else .82)
        t = len(part.verts)
        part.verts.append(tuple(xyz[i].mean(0)+rise*normal[i]/area[i]))
        part.colors.append(k.mix(rgb[i].mean(0), "340e04" if pore else "ffaf49", .87))
        x, y, z = part.faces[i]
        part.faces[i] = (x, y, t)
        part.faces.extend(((y, z, t), (z, x, t)))


def _piece(k, profile, shank):
    # 从骨髓往外到皮，经过一段带皮的肉，再沿对面刀口往里收；末段改接骨杆和骨节。
    end = (0., .085, .117, .161, .19, .23, .34, .47, .61, .74, .83, .90, .948, .978)
    rings = [(r, profile[0]) for r in end]
    for p, q in zip(profile, profile[1:]):
        steps = ceil((q[0]-p[0])/.15)
        for j in range(steps):
            rings.append((1., tuple(x+(y-x)*j/steps for x, y in zip(p, q))))
    rings.append((1., profile[-1]))
    if shank:
        rings.extend((1., station) for station in _ANKLE)
    else:
        rings.extend((r, profile[-1]) for r in reversed(end))

    def section(a, ring):
        r, (u, cy, w, base, top) = ring
        # 多留一些经线给看得见的上表面。
        a += .32*cos(a)
        c, s = cos(a), sin(a)
        height = top-base
        skin = min(1., max(0., 5.13-u))
        knob = min(1., max(0., u-7.12))
        fold = sin(3*a+2*u) + .53*sin(7*a-1.21*u)
        # 一道浅沟分开两束肌肉，近盘底处压扁。到关节处，沟转到两侧髁之间。
        groove = exp(-((c-.28-.11*sin(1.2*u))/.22)**2)
        lobes = .049*sin(4*a-.78*u)+.027*fold-.089*groove
        z = .42 + (.58*s**.91+s*lobes if s >= 0 else -.42*(-s)**.52)
        joint = .5+.5*s*(1+.071*fold-.39*knob*exp(-(c/.28)**2))
        z = base+height*(skin*z+(1-skin)*joint)
        y = cy+w*c*(1+.026*fold+.038*knob*sin(4*a))
        grain = k.rng.uniform(-.175, .175)
        pore = k.rng.random()**4
        wave = sin(6.5*u-9*a)+.47*cos(12*u+13*a)
        cut = u == profile[0][0] or (not shank and u == profile[-1][0])
        # 同一刀面共用一条轮廓。毛孔不能分别挤压薄脂内外两圈，挤翻了面。
        ripple = min(w, 1.)*(.025*wave if cut else .035*wave+.029*grain-.079*pore)
        y += ripple*c
        z += ripple*max(0., s)

        # 骨干偏向厚肉；从近圆的骨截面过渡到外侧鸭皮的扁拱形。
        if r < 1:
            radius = 2.96*min(r, .19)*(1+.134*fold+.043*sin(6*a))
            by, bz = cy-.12*w+radius*c, base+.42*height+radius*s
            t = max(0., (r-.19)/.81)
            y, z = by+t*(y-by), bz+t*(z-bz)
        x = u + skin*(.245*(z-1.35)-.345*y+.081*sin(2*y+.7*u+1.3*z))
        x += knob*w*(.16*c-.25*exp(-(c/.26)**2))
        # 刀口的皮边略向里缩，纤维只在肉面起毛，不拆成悬空的细丝。
        if cut:
            x += (.061 if u == profile[0][0] else -.061)*r**26
            x += r*(.014*sin(17*z+8*y)+.043*grain)
        if r < .978:
            color = _slice(k, u, r, y, z, s, grain)
        else:
            color = _glaze(k, u, a, s, fold, pore, grain)
        return (x, y, z), color

    name = "带皮鸭腿 · " + ("胫骨" if shank else "斩件")
    part = _loft(k, name, 60, rings, section, .135)
    _pores(k, part, profile[0][0])


def _choy(k, length):
    phase = k.rng.uniform(0., 2*pi)

    def leaf(a, t):
        c, s = cos(a), sin(a)
        blade = min(1., max(0., (t-.29)*3.6))
        cap = min(1., (10*t)**.61, (5.6*(1-t))**.61)
        curl = sin(34*t+phase)+.55*cos(56*t-phase)
        w = .59-.50*t+.84*blade*sin(pi*t)
        edge = w*c*cap*(1.+.049*blade*curl)
        # 鼓起的浅色叶柄一路收窄成叶脉，焯软的两翼卷起。
        rib = (1-abs(c))**5
        h = (.55-.22*t)*(1-.80*blade)+.047*blade
        z = .50-.32*t+.087*sin(7*t+phase)+cap*s*(h+.094*blade*rib)
        z += edge*edge*blade*(.26+.081*curl)+.13*edge*cos(9*t+phase)
        y = edge+.21*sin(4*t+phase)
        line = .12*sin(14*c+7*t)+.08*cos(32*t-5*abs(c))
        stalk = k.mix("76bd2b", "f6ffbf", .80-1.24*t+line+.18*s)
        tip = k.mix("044f27", "68ca34", .65-.44*t+line+.63*rib)
        return (t*length, y, z), k.mix(stalk, tip, blade-.19*rib)

    _loft(k, "菜心", 20, [i/26 for i in range(27)], leaf, .226)


def braised_duck_leg(k: Kitchen):
    k.plate(21.6)
    with k.place(rot=(0., 0., .46)):
        with k.place((-.88, .15, 0.), scale=(1., .86, 1.)):
            _sauce(k, "卤汁", 6.62, .107, "531806", "e7862d")
        for i, profile in enumerate(_CUTS):
            _piece(k, profile, i == len(_CUTS)-1)
        # 两片菜心沿盘沿略为展开，厚梗和软叶都能贴到盘底。
        greens = _Surface()
        for x, y, turn, length, width in ((7.04, -.88, .65, 6.4, 1.02),
                                          (5.26, -4.55, .29, 6.12, .93)):
            with k.place((x, y, 0.), rot=(0., 0., pi+turn), scale=(1., width, 1.)):
                _choy(k, length)
            _land(k, -1, greens, .043)
