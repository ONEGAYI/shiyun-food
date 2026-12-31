"""麻辣小龙虾。厘米制，单只侧卧时额角朝 -X，背甲朝 +Y。"""
from math import cos, pi, sin, tau

from kitchen import Kitchen
from leafy_sides import _Bed
from potage import _coriander
from wok_favorites import _aromatics, _sauce


def _rest(k, bed, first):
    # 整只虾一起落下。取所有向下三角面在下层的最高支点，须和钳尖也算在内。
    group = k.parts[first:]
    height = max(bed.support(p.verts, ((a, c, b) for a, b, c in p.faces))[0] for p in group)
    for part in group:
        part.verts = [(x, y, z+height) for x, y, z in part.verts]
        bed.add(part)


def _shell(k, phase):
    # 额角收尖、两颊渐宽。颈沟斜切到鳃盖前，后沿翻起一道窄边。
    rows = ((-2.78, 0., .48, .21), (-2.26, .21, .35, .58),
            (-2.15, .42, .18, .31), (-1.93, .69, .09, .50),
            (-1.56, .96, .04, .78), (-1.13, 1.12, 0., .70),
            (-.79, 1.16, 0., .79), (-.71, 1.09, 0., .32),
            (-.61, 1.17, 0., .75), (-.21, 1.22, 0., .91),
            (.35, 1.23, .02, .85), (.94, 1.21, .03, .71),
            (1.32, 1.18, .04, .60), (1.44, 1.19, .04, .92),
            (1.51, 1.08, .03, .32), (1.51, 0., .03, .24))
    tint = {}

    def section(u, v):
        x, r, h, hue = rows[round(v*(len(rows)-1))]
        back, side = cos(tau*u), sin(tau*u)
        grain = sin(11*x+15*side+phase)*cos(13*back-7*x)
        y = h+r*back*(1.02+.024*grain)
        z = r*side*(.97+.04*back+.022*grain)
        x += .24*side**2*r*cos(1.6*x+.43)
        p = x, y, z
        red = k.mix("860b04", "ff3b08", hue+.17*grain+.13*sin(4*y+phase)-.18*back)
        tint[p] = k.mix(red, "ffb339", max(0., -back-.36)*1.43*hue)
        return p

    k.grid("头胸甲", 18, len(rows)-1, section, lambda *p: tint[p], rough=.13)


def _tail(k, phase):
    # 围绕腹下的圆心折回。六节腹甲共用连续网格，叠边有浅金薄唇和深色窄沟。
    arc = k.rng.uniform(2.46, 2.79)
    radius = 1.38
    rows = [(0., 0., .22)]
    for i in range(6):
        for u, ridge, hue in ((.0, .87, .23), (.12, 1., .79), (.56, 1.02, .95),
                              (.86, .98, .79), (.94, .96, .46)):
            t = (i+u)/6
            rows.append((t, (1.1-.42*t**1.7)*ridge, hue))
    rows.extend(((1., .51, .36), (1., 0., .24)))
    tint = {}

    def section(u, v):
        t, r, hue = rows[round(v*(len(rows)-1))]
        back, side = cos(tau*u), sin(tau*u)
        a = arc*t-.09*side**2*r*sin(pi*t)
        d = radius+r*back
        p = 1.46+d*sin(a), d*cos(a)-radius, r*side*(1.035-.13*t)
        red = k.mix("870900", "ff3605", hue+.16*cos(8*a-6*side+phase))
        lip = max(0., 1.-abs(hue-.46)*8)
        tint[p] = k.mix(red, "ffb332", .52*lip+max(0., -.38-back)*1.28)
        return p

    k.grid("卷腹甲", 14, len(rows)-1, section, lambda *p: tint[p], rough=.145)

    # 尾扇在腹足下收拢，三片薄壳边窄头宽。
    def blade(u, v):
        w = .32*(.47+v)*sin(pi*v)**.56
        return 1.26*v, w*.35*cos(tau*u)-.22*v*v, w*sin(tau*u)

    end = 1.46+radius*sin(arc), radius*(cos(arc)-1), 0.
    with k.place(end, rot=(0, 0, -arc)):
        for j in (-1, 0, 1):
            with k.place((-.08, -.09*abs(j), .16*j), (.18*j, .4*j, 0)):
                k.grid("尾扇", 7, 5, blade,
                       lambda x, y, z: k.mix("861404", "f85315", .9-.6*x+.21*sin(19*z)),
                       rough=.21)


def _claw(k, side):
    # 弯折的长节接到腕节。上面一只贴腹收回，另一只越过额角向前搭。
    up = side > 0
    wrist = (-1.48, -2.18, .94) if up else (-2.39, -1.44, -.65)
    if up:
        elbow = [(-1.04, -1.24, .85), (-.88, -1.5, .81),
                 (-.99, -1.76, .79), (-1.19, -1.97, .84)]
    else:
        elbow = [(-1.35, -1.2, -.85), (-1.54, -1.42, -.89),
                 (-1.8, -1.48, -.83), (-2.07, -1.46, -.78)]
    arm = [(-1.57, -.46, .59*side), (-1.38, -.9, .78*side), *elbow, wrist]
    k.tube("螯臂", arm, [.21, .23, .235, .16, .203, .275, .23],
           lambda x, y, z: k.mix("a61002", "ff7923", .56+.35*cos(9*y+x)), 8, rough=.18)

    turn = pi+(.24 if up else -.22)+k.rng.uniform(-.16, .13)
    roll = k.rng.uniform(-.35, .23)
    with k.place(wrist, (roll, .12*side, turn), 1. if up else .91):
        profile = ((-.18, 0.), (0., .32), (.18, .39), (.5, .55), (.84, .62),
                   (1.1, .66), (1.36, .61), (1.56, .46), (1.69, .2), (1.7, 0.))

        def palm(u, v):
            x, r = profile[round(v*(len(profile)-1))]
            edge = cos(tau*u)
            r *= 1+.068*cos(5*tau*u+11*x)
            return x, r*edge+.094*sin(2*x), .68*r*sin(tau*u)

        def red(x, y, z):
            grain = sin(14*x+8*z)*cos(15*y-6*x)
            return k.mix("79040b", "ff3012", .7+.23*grain+.19*cos(7*x)-.4*y*y)

        k.grid("螯掌", 12, len(profile)-1, palm, red, rough=.16)
        # 一长一短，两侧内刃分开，钩尖再向中间收。内侧露出一点橘色。
        opening = k.rng.uniform(.48, .63)
        for finger in (-1, 1):
            line = [(1.17, .24*finger, 0.), (1.57, .34*finger, .01),
                    (1.92, .41*finger, .03), (2.33, opening*finger, .05),
                    (2.84, .94*opening*finger, .07), (3.18, .40*finger, .1),
                    (3.41+.095*finger, .16*finger, .11)]

            def tip(x, y, z):
                edge = max(0., .46-finger*y)
                coral = k.mix("bb0a02", "ff6b14", .24+edge+.19*cos(18*x-7*y))
                return k.mix(coral, "510108", (x-2.57)*1.18)

            k.tube("钳指", line, [.245, .266, .221, .185, .138, .086, .018],
                   tip, sides=7, rough=.17)


def _whole(k):
    phase = k.rng.random()*tau
    _shell(k, phase)
    _tail(k, phase)
    for side in (-1, 1):
        k.ell("虾眼", (-2.03, .16, .55*side), (.168, .16, .155), "230f0a",
              seg=8, rings=4, rough=.12)
        # 须根从两眼之间探出，贴盘的那根从钳指上方掠过。
        sweep = k.rng.uniform(-.3, .52)
        arch = (.44, .39, .28, .2) if side > 0 else (-.01, .12, .13, .1)
        k.tube("触须", [(-2.06, -.05, .22*side), (-2.5, -.08, .36*side),
                      (-3.14, -.05, .32*side), (-3.86, .23*side, arch[0]),
                      (-4.63, .37*side+sweep, arch[1]), (-5.31, .26*side+sweep, arch[2]),
                      (-5.76, -.14*side+sweep, arch[3])],
               [.11, .084, .067, .054, .041, .029, .015], "b8340b", sides=5, rough=.21)
        for i in range(4):
            x = -.73+.49*i
            knee = x+.31+.09*sin(i+phase)
            reach = -1.68-.14*sin(4*i+phase)
            leg = [(x, -.51, .68*side), (x+.06, -.99, .86*side),
                   (knee, reach+.09, .78*side), (knee+.1, reach, .72*side),
                   (knee+.39, reach-.08, .55*side), (knee+.71, reach-.04, .33*side)]
            k.tube("步足", leg, [.115, .137, .084, .107, .081, .025],
                   lambda a, b, c: k.mix("c63609", "ffa537", .54+.41*sin(9*b+4*a)),
                   sides=5, rough=.2)
        _claw(k, side)


def _garlic(k):
    def clove(u, v):
        d = (.54-.36*v)*sin(pi*v)**.53
        return 1.42*v-.71, d*cos(tau*u)+.36*v*v, 1.11*d*sin(tau*u)

    k.grid("蒜瓣", 9, 6, clove, lambda x, y, z: k.mix("b64404", "ffde77", .59+.61*z-.34*x),
           rough=.22)


def _season(k, bed):
    rng = k.rng
    for i, (x, y, yaw) in enumerate((
        (-4.45, -6., .25), (4.32, -5.62, -.43), (6.01, -2.64, .8),
        (-6.68, -.34, 1.31), (-4.75, 3.83, 2.5), (4.13, 4.25, .72),
        (2.26, 5.8, -.31), (-2.28, 2.8, 1.25), (1.23, -.81, .3),
        (-4.72, -2.64, -.43), (2.25, -6.43, 1.32), (7.16, 1.51, -.31),
        (-5.57, 2.47, 2.12), (3.46, 2.04, 2.1), (.37, -3.11, .37),
    )):
        first = len(k.parts)
        with k.place((x, y, 0), (rng.uniform(-.62, .64), rng.uniform(-.42, .42), yaw),
                     rng.uniform(.78, 1.07)):
            if i < 9:
                _aromatics(k, True)
            else:
                _garlic(k)
        _rest(k, bed, first)
    for x, y in ((-4.7, -4.7), (3.94, -5.1), (5.92, .41), (-3.23, 2.8),
                 (-.97, -1.56), (.68, 1.72), (1.67, -.26)):
        for _ in range(3):
            r = rng.uniform(.121, .165)
            point = x+rng.uniform(-.6, .6), y+rng.uniform(-.48, .48), 0.
            k.ell("花椒", point, (r, r, .92*r), rng.choice(("521806", "a44416", "6c4218")),
                  seg=6, rings=3, rough=.32)
            _rest(k, bed, -1)
    for x, y, yaw, size in ((-.59, .21, 2.48, 1.12), (.46, .42, .86, .98)):
        first = len(k.parts)
        with k.place((x, y, 0), (.09, -.08, yaw), size):
            _coriander(k, rng.random()*tau)
        _rest(k, bed, first)


def crayfish(k: Kitchen):
    k.plate(22.8)
    _sauce(k, "麻辣红油", 8.1, .28, "690f03", "fa5206")
    bed = _Bed()
    # 底圈侧卧，上一层斜跨虾背；先定朝向再随整只虾探高。
    for x, y, turn, scale, roll, pitch in (
        (-.297, -5.412, 3.048, .982, .128, .056),
        (.17, 5.259, .156, .982, .15, .064),
        (-.365, .318, -.207, .94, .089, .04),
        (5.727, -.105, -1.452, .956, .124, .053),
        (-5.971, .751, 1.546, .912, .088, .04),
        (-3.086, 1.947, -1.035, 1.027, .277, -.044),
        (2.803, 1.998, 2.183, 1.021, .085, .007),
        (.017, -3.503, -.27, 1.078, .625, .219),
    ):
        first = len(k.parts)
        with k.place((x, y, 0), (roll, pitch, turn), scale), k.place((1., 1., 0)):
            _whole(k)
        _rest(k, bed, first)
    _season(k, bed)
