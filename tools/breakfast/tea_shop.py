"""两杯冰茶。碟心为零；杯侧透影用贴合杯壁的曲面，不依赖透明通道。"""
from math import atan2, copysign, cos, exp, hypot, pi, sin, tau
from random import Random

from kitchen import Kitchen


def _glass(k, name, level, foot, taper, tint):
    def glass(x, y, z):
        a = atan2(x, -y)-.11
        edge = sin(a)**12
        shine = exp(-((a+.79)/.072)**2) + .55*exp(-((a-1.05)/.105)**2)
        clear = k.mix("8ca7a8", "f8ffff", .52+.27*sin(14*a)+.33*edge+.45*shine)
        if z < .69 or z > level+.06:
            return clear
        reflection = .28*edge + (.54+.19*cos(.86*z))*shine
        return k.mix(tint(a, z), "effaff", reflection)

    lip = level+.62
    mouth = foot+taper*lip
    inside = mouth-.21
    bottom = [(0, .13), (foot-.42, .13), (foot-.25, 0), (foot-.12, 0), (foot-.02, .08),
              (foot, .24), (foot+.61*taper, .61), (foot+.68*taper, .68)]
    heights = (.71, .89, 1.24, 1.67, 2.11, 2.84, 3.65, 4.43, 5.22, 6.23, 7.15,
               7.9, 8.43, 9.05, level-.65, level-.23, level+.05, level+.09, lip-.11)
    rim = [(mouth, lip-.065), (mouth-.046, lip), (mouth-.13, lip), (mouth-.187, lip-.052)]
    well = [(0, .77), (foot-.43, .77), (foot-.19, .94), (inside, level+.049)]
    wall = [(foot+taper*z, z) for z in heights]
    k.lathe(name+" · 玻璃杯", bottom+wall+rim+well[::-1], glass, seg=96, rough=.103)

    def tea(x, y, z):
        a = atan2(x, -y)
        depth = hypot(x, y)/inside
        light = .07*cos(3*x+2*y)+.09*sin(4*y-x)+.53*depth**9
        return k.mix(tint(a, level-.67), "fff2cf", .08+light)

    surface = [(inside-.09, level+.012)] + [(inside*t, level) for t in (.92, .81, .69, .56, .4, .2, 0)]
    body = [(max(0, r-.01), z+.01) for r, z in well[:-1]]
    k.lathe(name+" · 茶汤", body+well[-1:]+surface, tea, seg=72, rough=.13)


def _straw(k, name, pos, tilt, radius, color):
    # 口沿翻进管内，内腔由亮到暗。两种管径分别对应粉圆和清茶。
    def tube(x, y, z):
        if hypot(x, y) < radius-.044:
            return k.mix("22171d", color, max(0, z-3.55))
        light = .09+.24*max(0, -x/radius)**6 + .46*max(0, (z-3.82)*10)
        return k.mix(color, "fffaea", light)

    wall = [(radius, z) for z in (-1.23, .05, .22, 1.6, 3.78, 3.87)]
    opening = [(radius-.022, 3.89), (radius-.056, 3.88), (radius-.066, 3.83),
               (radius-.066, 3.33), (radius-.066, -1.23)]
    with k.place(pos, (0, tilt, .03)):
        k.lathe(name+" · 吸管", wall+opening+wall[:1], tube, seg=28, rough=.26)


def _ice(k, level, placements, color):
    # 融冰的上沿较亮，茶水在中央凹面聚成一层浅色水膜。
    profile = [(0, -.97), (.82, -.97), (.99, -.77), (1., .67), (.98, .87),
               (.88, .98), (.74, .95), (.58, .90), (.31, .865), (0, .86)]
    for x, y, radius, roll, pitch, twist in placements:
        def point(u, v):
            a = tau*u
            w, h = profile[round(v*(len(profile)-1))]
            w *= 1+.042*cos(5*a+3*h+x)+.025*sin(6*a-4*h+y)
            i, j = (w*copysign(abs(t)**.37, t) for t in (cos(a), sin(a)))
            return i, j, h+.048*w*sin(3*a-y)

        def frost(i, j, h):
            d = max(abs(i), abs(j))
            light = .26*sin(5*i+3*j+x)+.15*cos(9*j-7*i+y)
            ridge = exp(-((d-.84)/.14)**2)
            return k.mix(color, "e4fbff", .17+light+.19*h+(.34+.24*sin(4*i+x))*ridge)

        with k.place((x, y, level-.44*radius), (roll, pitch, twist), radius):
            k.grid("茶冰", 28, len(profile)-1, point, frost, rough=.108)


def _pearls(k, foot, taper):
    rng = Random(58)
    # TR01 无透射。把外层粉圆的可见半球沿视深压扁，贴合锥形杯壁；
    # 最外缘略埋入杯壁，杯脚和侧轮廓仍然连贯。
    for layer in range(3):
        for i in range(21):
            a = tau*(i+.5*(layer%2)+rng.uniform(-.065, .065))/21
            z = 1.38+1.03*layer+.07*sin(3*a)+rng.uniform(-.055, .055)
            if layer == 2:
                z += .27*cos(4*a)+.15*sin(7*a)
                if rng.random() < .36:
                    continue
            size = rng.uniform(.54, .593)
            warmth = rng.uniform(0, .17)

            def gloss(x, y, h):
                shine = exp(-((x+.36)**2+(y-.36)**2)/.046)
                glaze = .15+.18*y+.17*h+warmth+.11*cos(5*x-2*y+a)
                base = k.mix("130d19", "68392b", glaze)
                return k.mix(base, "ffeedd", .56*shine+.12*sin(a)**8)

            def lens(u, v):
                t = .5*pi*v
                return cos(tau*u)*cos(t), sin(tau*u)*cos(t), sin(t)

            p = k.grid("珍珠奶茶 · 粉圆", 16, 6, lens, gloss, rough=.15)
            points = []
            for x, y, h in p.verts:
                height = z+size*y
                wall = foot+taper*height
                angle = a+x*size/wall
                r = wall-.019+.086*h
                points.append((r*sin(angle), -r*cos(angle), height))
            p.verts = points


def pearl_milk_tea(k: Kitchen):
    def milk(a, z):
        syrup = .46+.25*sin(5*a+.66*z)+.31*cos(9*a-1.16*z)+.15*cos(14*a+z)
        blend = 1-exp(-max(0, z-1.52-1.67*syrup)/1.61)
        caramel = k.mix("64281a", "d28d53", 1.-syrup)
        cream = k.mix("c47a43", "ffe1b4", .63+.29*syrup+.1*sin(4*a+.8*z))
        return k.mix(caramel, cream, blend)

    level, foot, taper = 10.35, 3.7, .041
    k.plate(19.8)
    _glass(k, "珍珠奶茶", level, foot, taper, milk)
    _pearls(k, foot, taper)
    _ice(k, level, [(-1.37, 1.45, .94, .12, .18, -.15),
                    (-1.6, -1., .98, -.13, .18, .17),
                    (1.22, -1.17, 1.12, .19, -.13, -.25)], "a97344")
    _straw(k, "珍珠奶茶", (2.13, 1.53, level), .39, .67, "332337")


def _lemon(k, name, radius, slit):
    # 一圈黄皮，白瓤向心分隔不等宽的房瓣。卡杯的那片从下缘切至果心。
    profile = [(0, -.168), (.7, -.168), (.95, -.17), (1., -.145), (1., .135),
               (.977, .168), (.945, .175), (.91, .174), (.85, .176), (.82, .18),
               (.74, .197), (.65, .20), (.51, .202), (.33, .195), (.16, .192), (.1, .17), (0, .155)]
    segments = 90

    def point(u, v):
        r, h = profile[round(v*(len(profile)-1))]
        a = (tau-2*slit)*u-pi/2+slit+.035*sin(4*tau*u)
        ridge = cos(9*tau*u)
        if .12 < r < .84 and h > 0:
            h = .163 if ridge > .98 else h-.008*ridge+.012*sin(29*r+6*a)
        return radius*r*cos(a), radius*r*sin(a), h

    def zest(x, y, z):
        r = hypot(x, y)/radius
        a = atan2(y, x)
        mottled = .5+.26*sin(13*x+21*y)+.18*sin(8*a+31*r)
        if r > .93:
            return k.mix("efa400", "ffec21", mottled)
        if r > .84 or r < .12:
            return k.mix("ffed9b", "ffffea", mottled)
        if z < .17:
            return "fffce0"
        return k.mix("ebaf0c", "ffffa9", mottled)

    k.grid(name, segments, len(profile)-1, point, zest, wrap_u=not slit, rough=.32)
    if slit:
        # 封住切口两壁，避免从窄缝里看到背面。
        for side in (0, 1):
            edge = [point(side, j/(len(profile)-1)) for j in range(len(profile))]
            face = list(range(len(edge)))
            k.mesh("柠檬茶 · 切口", edge, [face[::-1] if side else face], "ffef96", rough=.36)


def lemon_tea(k: Kitchen):
    def amber(a, z):
        facets = .071*cos(12*a)+.033*sin(24*a+.3)
        glimmer = .14*sin(4*a+z)+.13*cos(8*a-.56*z)+.09*sin(9*a+2.2*z)
        backlight = .53*exp(-((z-1.12)/1.31)**2)+.49*exp(-((z-9.86+.46*sin(7*a))/1.34)**2)
        return k.mix("a42e04", "ffbb33", .33+facets+glimmer+backlight)

    level = 11.01
    k.plate(19.3)
    _glass(k, "柠檬茶", level, 3.12, .088, amber)
    with k.place((-4.027, .67, level+1.76), (1.02, 0, 0)):
        _lemon(k, "柠檬茶 · 卡沿柠檬", 2.49, .076)
    with k.place((0, -1.46, level+.013), (.081, -.052, .32)):
        _lemon(k, "浮柠檬", 1.89, 0.)
    _ice(k, level, [(-2.12, .86, .82, -.23, -.12, .04),
                    (-.28, 2.1, .91, .11, .23, -.23),
                    (2.29, .41, .8, .17, .22, -.19)], "b75819")
    _straw(k, "柠檬茶", (1.93, 2.19, level), .39, .284, "0d7869")
