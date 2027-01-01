"""新疆孜然羊肉串与炭烤中翅。局部 X 沿铁签或翅骨，单位为厘米。"""
from math import atan, atan2, copysign, cos, exp, hypot, pi, sin, tau
from random import Random

from filled_dumplings import _plate
from glazed_meats import _loft, _pile
from kitchen import Kitchen
from noodler import _Surface


def _flat(x, power):
    return copysign(abs(x)**power, x)


def _iron(k):
    # 扁签手把拧成麻花，近火处发蓝发黑，另一端只露出半截尖。
    twist = [(-10.6+.29*i, 1., i*pi/5) for i in range(11)]
    profile = [(-12.85, 0, 0), (-12.77, 1.2, 0)] + twist
    profile += [(-6.4, .77, 0), (7., .77, 0), (8.4, .75, 0), (9.4, 0, 0)]

    def steel(a, section):
        x, r, turn = section
        y, z = .21*r*_flat(cos(a), .55), .084*r*_flat(sin(a), .55)
        shine = .29+.57*max(0., sin(a+turn))-.23*(x > -7.)
        color = k.mix("202532", "cdd6d6", shine)
        return (x, y*cos(turn)-z*sin(turn), z*cos(turn)+y*sin(turn)), color

    _loft(k, "扁铁签", 10, profile, steel, .21)


def _lamb(k, start, length, fat):
    phase = k.rng.uniform(0, tau)
    width = k.rng.uniform(.91, 1.09)
    depth = k.rng.uniform(.88, 1.11)
    shade = k.rng.uniform(-.11, .12)
    grain = Random(phase)
    # 两端刀口收得快，瘦肉留棱，羊尾油受热圆缩。
    rings = (-1., -.975, -.916, -.79, -.65, -.49, -.30, -.14, 0.,
             .14, .30, .49, .65, .79, .916, .975, 1.)

    def roast(a, t):
        c, s = cos(a), sin(a)
        rough = grain.uniform(-1., 1.)
        crease = sin(4*a+3*t+phase)+.52*cos(5*a-8*t+phase)+.33*sin(9*a+13*t)
        fold = sin(4*t+phase)+.66*sin(7*t-2*a+phase)
        r = (1-t**4)**(.43 if fat else .32)
        r *= 1+.068*crease+.076*fold+.058*rough
        x = start+.5*length*(1+t+.29*(1-t*t)*sin(a+phase))
        power = .86 if fat else .68
        y = width*r*_flat(c, power)+.126*sin(3*t+phase)
        z = depth*r*_flat(s, power)+.13*cos(4*t+phase)
        # 火先燎到刀口和卷起的肉边，纹理沿肌纤维断续起伏。
        heat = .64+shade+.15*fold+.17*rough+.115*crease
        brown = .45*abs(t)**5+.19*max(0., crease)+.33*(rough**4)
        if fat:
            skin = k.mix("c3540a", "ffe68b", heat+.08)
            color = k.mix(skin, "843007", brown-.16)
        else:
            skin = k.mix("79200b", "f68830", heat)
            color = k.mix(skin, "331305", brown+.24*abs(t)**3+.09*cos(5*a-3*t+phase))
        return (x, y, z), color

    _loft(k, "羊尾油" if fat else "羊腿肉", 18, rings, roast, .19 if fat else .29)


def _lay_spit(top, row, angle):
    # 钢签不弯。取肉串中点两侧的支点，调俯仰至整串贴住下层。
    c, s = cos(angle), sin(angle)
    gaps = [(x*c+y*s, top(x, y)-z) for p in row for x, y, z in p.verts]
    meat = gaps[len(row[0].verts):]
    mid = .5*(max(x for x, _ in meat)+min(x for x, _ in meat))
    lo, hi = -.16, .16
    for _ in range(13):
        tilt = .5*(lo+hi)
        height, support = max((h-tilt*x, x) for x, h in gaps)
        if support > mid:
            lo = tilt
        else:
            hi = tilt
    for part in row:
        part.verts = [(x, y, max(0., z+height+tilt*(x*c+y*s)-.017))
                      for x, y, z in part.verts]
        if part is not row[0]:  # 撒料时只取肉面，不往裸签上粘。
            top.add(part)


def _cumin(k, top, spread):
    # 以烤肉的可见表面为准，让长粒孜然、辣椒碎顺着局部斜率粘在油上。
    rng = k.rng
    landed = []
    for _ in range(365):
        u, v = rng.uniform(-6.45, 7.6), rng.uniform(-4.87, 4.87)
        x, y = u*cos(spread)-v*sin(spread), u*sin(spread)+v*cos(spread)
        z = top(x, y)
        dx = (top(x+.13, y)-top(x-.13, y))/.26
        dy = (top(x, y+.13)-top(x, y-.13))/.26
        if z < 1.18 or hypot(dx, dy) > 1.12 or any(hypot(x-a, y-b) < .32 for a, b in landed):
            continue
        seed = rng.random() < .68
        tint = rng.choice(("f9bd56", "af5e1c", "e4a034")) if seed else "ed4010"
        size = (rng.uniform(.166, .218), .067, .055) if seed else (.116, .081, .037)
        with k.place((x, y, z), (0., -atan(hypot(dx, dy)), atan2(dy, dx))):
            part = k.ell("孜然粒" if seed else "辣椒碎", (0, 0, 0), size, tint,
                         seg=6, rings=3, rot=(0, 0, rng.uniform(0., pi)), rough=.39)
        lift = max(top(a, b)-h for a, b, h in part.verts)-.03
        if lift > .072:
            k.parts.pop()
            continue
        part.verts = [(a, b, h+lift) for a, b, h in part.verts]
        landed.append((x, y))


def lamb_skewers(k: Kitchen):
    angle = .68
    with k.place(rot=(0, 0, angle-pi/2), scale=(.94, 1.15, 1.)):
        _plate(k, long=True)
    top = _Surface()
    top.add(k.parts[0])
    # 四串落底，两串斜搭；每串的两块油脂不在同一排。
    layout = ((.38, -4.32, -.028, (1, 4)), (-.45, -1.44, -.011, (2, 4)),
              (.22, 1.44, .01, (1, 3)), (-.12, 4.32, .026, (1, 4)),
              (-.44, -1.94, -.08, (2, 4)), (.21, 1.36, .135, (1, 4)))
    for x, y, turn, fats in layout:
        first = len(k.parts)
        with k.place(rot=(0., 0., angle)), k.place((x, y, 0.), (0., 0., turn)):
            _iron(k)
            spans = [k.rng.uniform(1.24, 1.78) if i in fats else k.rng.uniform(2.11, 3.02)
                     for i in range(6)]
            start = k.rng.uniform(-6.42, -5.92)
            scale = (k.rng.uniform(7.51, 8.06)-start)/sum(spans)
            for i, length in enumerate(spans):
                _lamb(k, start, length*scale-.04, i in fats)
                start += length*scale
        _lay_spit(top, k.parts[first:], angle+turn)
    _cumin(k, top, angle)


def _wingette(k, length):
    phase = k.rng.uniform(0., tau)
    grain = Random(phase)
    width = k.rng.uniform(1.69, 1.89)
    bend = k.rng.choice((-1, 1))*k.rng.uniform(1.14, 1.42)
    brush = k.rng.uniform(-.18, .23)
    rings = [-1., -.99, -.965] + [i/28 for i in range(-26, 27)] + [.965, .99, 1.]

    def skin(a, t):
        c, s = cos(a), sin(a)
        r = (1-t**4)**.52
        wrinkle = cos(31*t+5*a+phase)+.6*sin(47*t-7*a-2*phase)
        grainy = grain.uniform(-1., 1.)
        # 腕部向侧后方折起，薄皮在两粒高低不同的骨节之间勒出沟。
        wrist = exp(-((t-.883)/.135)**2)
        joint = exp(-((abs(t)-.914)/.118)**2)
        knob = exp(-((c-.42)/.3)**2)+.7*exp(-((c+.56)/.24)**2)
        neck = exp(-((t-.767)/.143)**2)
        y = bend*(t*t-.32+.14*wrist)+.21*t
        y += r*c*(width-.54*t-.21*neck+.056*wrinkle+.14*joint)
        x = .5*length*t+.42*joint*r*t*knob+r*r*(brush*c+.37*c+.074*sin(3*a+phase))
        # 双骨间一条浅凹，皮缘收缩，背上留下顺肉走向的小褶。
        fold = .66*exp(-((c+.07)/.27)**2)+.37*exp(-((c-.71)/.13)**2)
        ridge = .20*exp(-((c-.36)/.42)**2)-.205*fold
        bumps = .044*wrinkle*(.5+abs(c))+.047*grainy
        z = r*s*(1.03-.18*t+ridge+bumps+.49*knob*joint)
        z += .23*wrist+.14*r*c+.085*cos(4*t+phase)
        # 火印随肉面弧度变窄，侧边和两骨之间的低处烤不到。
        mark = t+.019*sin(5*c+phase)+.015*grainy+.023*sin(phase)
        bar = max(exp(-((mark-i)/.054)**2) for i in (-.36, 0., .37))
        hot = .86+.23*sin(7*c+phase+12*t)+.27*grainy-.33*fold
        sear = bar*hot*min(1., max(0., 2.9*s-.53))
        crisp = .52+.14*sin(4*t+3*c+phase)+.11*wrinkle+.16*grainy+.09*s
        honey = k.mix("b73a06", "ffbd4b", crisp)
        scorch = .72*joint+.32*abs(c)**7+.16*max(0., wrinkle)+.19*grainy
        toasted = k.mix(honey, "391408", 1.24*sear+scorch-.10)
        bone = joint*knob*max(0., s)*max(0., 1.-5*(1-abs(t)))
        return (x, y, z), k.mix(toasted, "ffde93", 2.35*bone)

    return _loft(k, "烤中翅", 36, rings, skin, .246)


def grilled_wings(k: Kitchen):
    with k.place(scale=(1.08, 1.08, 1.)):
        _plate(k)
    layout = ((-1.53, -5.07, -14, 7.32), (4.75, -1.57, 66, 7.49),
              (1.58, 4.65, 166, 7.66), (-4.91, 1.55, -111, 7.45),
              (-.12, -.19, 27, 7.24), (-2.27, 1.33, -62, 7.73),
              (1.94, -.74, 155, 7.79))
    _pile(k, layout, _wingette)
