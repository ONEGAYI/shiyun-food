"""鸡胸肉沙拉与牛油果沙拉。白瓷长盘和青釉圆碗的平底都在 z=0。"""
from math import cos, exp, hypot, pi, sin, sqrt, tau

from glazed_meats import _loft, _signed_power
from leafy_sides import _Bed, _drop, _leaf
from noodler import _Surface


def _china(k, oval):
    # 留出一圈空盘，菜叶和水果在端盘的惯性位移内仍落在平底上。
    if oval:
        name = "长碟 · 白瓷沙拉盘"
        edge = [(8.36, -.37), (9., -.21), (9.65, .22), (9.98, .68), (10., .82),
                (9.94, .91), (9.85, .95), (9.77, .91), (9.45, .59), (8.89, .19),
                (8.55, .05), (8.3, 0.)]
    else:
        name = "釉碗 · 青瓷沙拉碗"
        edge = [(8.05, -.44), (8.84, -.29), (9.42, .02), (9.79, .5), (9.96, 1.2),
                (10., 1.6), (9.96, 1.71), (9.88, 1.76), (9.77, 1.74), (9.68, 1.64),
                (9.53, .97), (9.32, .46), (9.12, .18), (8.76, 0.)]
    foot = [(0., -.59), (3.45, -.59), (3.68, -1.07), (3.86, -1.14),
            (4.09, -1.14), (4.24, -.66), (5.18, -.51)]

    def glaze(x, y, z):
        r = hypot(x, y)
        light = .66+.12*cos(1.66*r)+.14*sin(.54*x+.73*y)
        if oval:
            return "48747a" if z > .9 else k.mix("d5e0dd", "fffefa", light)
        if r-.28*z > 9.3 or z < 0:
            return k.mix("143f40", "39837b", .36+.26*cos(7*z)+.21*sin(.57*x-y))
        return k.mix("a4cac7", "f0fae5", light)

    with k.place(scale=(1.24 if oval else 1., 1., 1.)):
        k.lathe(name, foot+edge+[(r, 0.) for r in (7., 5.6, 4., 2., 0.)],
                glaze, seg=80, rough=.25)


def _greens(k, spinach=False):
    """垫菜的叶根压在盘心，薄边在盘沿自然翘起。"""
    rng, bed = k.rng, _Bed()
    scale = (1.11, 1.11) if spinach else (1.31, 1.065)
    name = "嫩菠菜" if spinach else "卷边生菜"
    rings = ((14, 5.17), (7, 2.56), (2, .48)) if spinach else ((14, 5.17), (8, 3.55), (1, 0.))
    for count, radius in rings:
        start = rng.random()*tau
        for i in range(count):
            a = start+tau*i/count+rng.uniform(-.11, .11)
            r = radius+rng.uniform(-.28, .32)
            center = r*scale[0]*cos(a), r*scale[1]*sin(a)
            phase = tau*rng.random()
            angle = a+rng.uniform(-.87, .9)
            width = rng.uniform(1.68, 2.11) if spinach else rng.uniform(1.85, 2.39)
            length = rng.uniform(5.14, 6.03)
            lime = rng.random()

            def blade(t, v):
                rib = exp(-((v/(.11+.19*(1-t)))**2))
                vein = 19*t-5*abs(v)+phase
                fold = sin(7*t+2*v+phase)
                if spinach:
                    spread = .052+sin(pi*t)**.68*(1.32-.64*t)
                    rise = .21*t+.35*v*v+.21*fold+.51*t*t*sin(phase)+.12*rib
                    green = k.mix("064d2d", "83b62b", .22+.42*lime+.15*fold-.22*t)
                    if lime < .18:
                        green = k.mix("4d1831", "791d36", .83*t+.23*fold)
                else:
                    ripple = sin(26*t+phase+v)+.45*sin(45*t-2*v+phase)
                    spread = (.16+.24*t+sin(pi*t)**.65*(.37+.83*t))*(1+.13*ripple*v)
                    rise = .52*v*v+.33*fold+.19*ripple*v*v+.58*t*t+.33*t*v*sin(phase)
                    # 被鸡胸压住的内层叶片摊平，外圈仍有舒展的波褶。
                    if radius < 4.:
                        rise *= .18+.55*t**3
                    green = k.mix("14721b", "b9eb30", .64+.38*lime-.63*t+.18*ripple)
                x = (t-.5)*length
                y = v*spread*width+.35*sin(4*t+phase)
                light = (.91*rib+.34*max(0., sin(vein))**4)*(1.-.61*t)
                color = k.mix(green, "f3f7ae", light)
                return x, y, rise, .065+.13*rib*(1.-t)+.035*light, color

            _leaf(k, bed, name, center, angle, 12, 8, blade, .59, .32, scale)
    return bed


def _frills(k, bed):
    # 从菜堆露出的几截嫩叶：叶尖沿主脉撑起，横向卷曲的薄边由深绿过渡到嫩黄。
    scale = (1.31, 1.065)
    for x, y, a in [(-8.52, -1.73, 3.13), (-4.12, -5.95, 3.75),
                    (-1.72, -5.85, 4.4), (1.04, -5.47, 5.39), (8.24, .54, .48),
                    (-5.97, 4.08, 2.96)]:
        phase = k.rng.random()*tau

        def edge(t, v):
            ripple = sin(10*v+phase+3*t)+.53*sin(16*v-phase+t)
            width = .38+1.06*t+.14*sin(8*t+phase)
            side = v*width+.24*sin(5*t+phase)
            rise = (.78+.41*sin(6*t+phase)+.31*ripple+.62*v*v)*t
            rib = exp(-20*v*v)*(1.-t)
            green = k.mix("287917", "d3f253", .68-.35*t+.21*ripple+.25*v+.42*rib)
            reach = 2.43*(t-.5)+.12*t*sin(5*side+phase)-.15*side*side
            return reach, side, rise, .057+.075*rib, green

        _leaf(k, bed, "卷边生菜", (x, y), a, 8, 14, edge, 1.03, .29, scale)


def _breast(k, left, right, tilt):
    """沿整块鸡胸的长轴斜下刀。烤架接触处着色，浅色纤维只在切面露出。"""
    rng = k.rng
    mid = (left+right)*.5
    rings = [] if left == -6. else [(left, r) for r in (0., .68, .94)]
    count = 13 if left == -6. or right == 6. else 7
    rings += [(left+(right-left)*j/count, 1.) for j in range(count+1)]
    if right != 6.:
        rings += [(right, r) for r in (.977, .91, .8, .65, .5, .32, .16, 0.)]

    def section(a, ring):
        s, radius = ring
        a += .34*cos(a)
        u = s/6.
        body = sqrt(max(0., 1-u*u))*(1-.35*u)
        y = 3.48*body*radius*cos(a)
        y *= 1.+.04*sin(3*a+.62*s)+.025*cos(4*a-1.3*s)
        y += .29*sin(.72*s)
        crown = _signed_power(sin(a), .84 if sin(a) > 0 else .47)
        z = 1.67*body*radius*crown*(1.+.06*sin(3*y+s)+.036*cos(2*s))
        x = .89*(s-mid)+.042*sin(1.78*y+z)
        noise = rng.uniform(-1., 1.)
        if radius == 1.:
            toast = .58+.18*cos(4*s+1.5*y)+.12*sin(5*y-s)+.28*noise
            crust = k.mix("88340b", "ffb648", toast)
            trace = cos(3.68*(y+.42*s)+.31*sin(2*s)+.17*noise)
            sear = max(0., trace)**1.6*max(0., .33+.82*crown)*(.98+.34*noise)
            color = k.mix(crust, "391306", sear*1.39+.1*(1-crown))
            # 刀口处薄烤边和肉芯共用原截面，避免烤痕的凹陷压穿内圈。
            relief = min(1., 5.*(s-left), 5.*(right-s))
            z += (.066*noise-.062*sear)*body*relief
        else:
            fibre = sin(11*y-5*z+1.2*sin(3*z+y))
            meat = k.mix("ddae7c", "fffce9", .77+.29*fibre+.19*noise)
            color = k.mix(meat, "bd6222", (radius-.84+.022*noise)*7.1)
        return (x*cos(tilt)-z*sin(tilt), y, x*sin(tilt)+z*cos(tilt)), color

    return _loft(k, "烤鸡胸斜片", 40, rings, section, .29)


def _tomato(k):
    # 切面由外红皮、浅果壁、两瓣籽瓤和中央白筋组成。
    profile = [(0., -1.), (.42, -.91), (.77, -.66), (.95, -.36), (1., -.08),
               (1., -.01), (.94, .0), (.81, 0.), (.73, -.035), (.61, -.044),
               (.53, -.04), (.39, -.044), (.26, -.025), (.15, -.01), (0., 0.)]

    def section(a, ring):
        r, z = ring
        x, y = r*cos(a), 1.09*r*sin(a)
        if z < -.05 or r == 1.:
            color = k.mix("b10807", "ff3612", .66+.28*z+.14*cos(7*x))
        else:
            color = k.mix("ff3b19", "be1607", (r-.65)*4.)
            color = k.mix(color, "ff7e33", 1.-9*abs(r-.78))
            if .25 < r < .74:
                color = k.mix("cb1208", "ff5e0e", .32+.25*cos(3*a))
                if r == .53 and cos(8*a) > .4:
                    color = "ffdf72"
            color = k.mix(color, "ffc566", 1.15-6.*abs(x)-.8*r)
        return (x, y, z), color

    return _loft(k, "小番茄切半", 24, profile, section, .18)


def chicken_salad(k):
    _china(k, oval=True)
    bed = _greens(k)
    surface = _Surface()
    cuts = [(-6., -3.95, -6.56, .23, .49), (-3.95, -2.35, -4.18, .06, .61),
            (-2.35, -.78, -1.96, -.13, .65), (-.78, .91, .27, .11, .68),
            (.91, 2.56, 2.56, -.11, .62), (2.56, 4.05, 4.75, .13, .7),
            (4.05, 6., 7.04, -.06, .6)]
    # 左前方露出切面，鸡胸的厚头保留在右后方。
    with k.place(rot=(0., 0., -pi+.49)):
        for left, right, x, y, tilt in cuts:
            with k.place((x, y, 0.), rot=(0., 0., .031*sin(x))):
                cut = _breast(k, left, right, tilt)
            _drop(bed, cut)
            surface.add(cut)
    # 胡椒碎附在肉面上，不落入刀缝。
    for _ in range(83):
        x, y = k.rng.uniform(-6.3, 5.1), k.rng.uniform(-3.4, 3.9)
        if surface(x, y) < 2.4:
            continue
        size = k.rng.uniform(.035, .094)
        pepper = k.ell("碎黑椒", (x, y, 0.), (size, size*.73, size*.57), "492108",
                       seg=5, rings=3, rot=(.19, .14, 3*x))
        _drop(bed, pepper)
    for x, y, size, tilt, lean in [(7.82, -1.42, 1.05, .39, -.57), (5.54, -3.86, 1.21, .18, .29),
                                  (3.37, -5.28, 1.15, .81, -.18), (-1.68, 5.45, 1.18, .58, -.16),
                                  (-4.21, 4.23, 1.08, .4, .48), (-6.49, 2.7, 1.26, .82, -.22),
                                  (-7.29, .1, 1.05, -.12, .52)]:
        with k.place((x, y, 0.), (tilt, lean, y), size):
            _drop(bed, _tomato(k))
    _frills(k, bed)


def _avocado(k, length, width, slope):
    """纵刀沿梨形果身走，果核靠宽头；靠皮一侧厚且绿，去核处浅黄。"""
    profile = [(1., -.55), (.99, .41), (.96, .64), (.91, .69), (.83, .7),
               (.72, .7), (.56, .69), (.39, .69), (.18, .68), (.035, .66),
               (0., .57), (.01, -.47), (.11, -.59), (.46, -.62), (.87, -.6)]

    def section(a, t):
        u, h = profile[round(a/tau*len(profile))]
        # 两个尖端都收为一点，弧形核窝保留在纵切面中段。
        shape = max(0., sin(pi*t))**.59*(.74+.52*t)
        pit = max(0., 1-((t-.611)/.267)**2)**.52
        inner = 1.71*pit
        outer = 3.05*shape
        y = (inner+(outer-inner)*u)*width
        z = slope*y+.64*shape*h+.046*sin(11*t+u)*shape
        # 窄头相叠，最外一片搭得最高，软熟果肉从核窝开始向下垂。
        z -= (1.32+3.65*(.52-slope))*t**2
        gold = k.mix("fff3ac", "e0ed62", .22+.49*u+.21*sin(t*4.)-.25*pit)
        color = k.mix(gold, "93c736", (u-.47)*2.35+.12*cos(9*t))
        color = k.mix(color, "438321", (u-.82)*5.8+.055*sin(22*t+u))
        return (t*length, y, z), color

    return _loft(k, "牛油果纵片", len(profile), [i/28 for i in range(29)], section, .33)


def _berry(k):
    """纵剖的草莓，白芯从摘蒂处向尖端收窄。"""
    rings = [(0., -1.13), (.46, -1.), (.74, -.76), (.86, -.55), (.945, -.37),
             (.987, -.2), (1., -.08), (.992, -.025), (.97, 0.), (.89, 0.),
             (.74, 0.), (.59, 0.), (.45, 0.), (.32, 0.), (.19, 0.), (0., 0.)]

    def section(a, ring):
        r, z = ring
        y = r*sin(a)
        x = r*cos(a)*(1.+.49*y)
        red = k.mix("bd0014", "ff3041", .56+.32*y+.18*cos(7*a))
        if z < 0:
            if r in (.86, .987) and cos(12*a+9*z) > .68:
                red = "ffc061"
        else:
            core = .5+.41*y-.034*cos(15*a)-r
            red = k.mix(red, "ffb199", .31+.19*cos(16*a)-.41*r+1.07*core)
            red = k.mix(red, "fff4ce", 3.7*core)
        return (1.19*x, 1.66*y-.22*y**6, z), red

    return _loft(k, "草莓纵切", 32, rings, section, .23)


def _feta(k, bed, x, y, size):
    rng = k.rng

    def shade(a, b, c):
        return k.mix("e6d5b4", "fffef5", rng.random()+.23)

    # 捏碎的奶酪有断角，不能像工厂切的方糖。
    with k.place((x, y, 0.), (.24, -.18, rng.random()*pi), size):
        p = k.ell("菲达奶酪", (0., 0., 0.), (.56, .46, .38), shade,
                  seg=8, rings=5, power=rng.uniform(.29, .64), rough=.51)
    p.verts = [(x+(a-x)*rng.uniform(.74, 1.2), y+(b-y)*rng.uniform(.78, 1.12),
                c*rng.uniform(.75, 1.22)) for a, b, c in p.verts]
    _drop(bed, p)


def avocado_salad(k):
    _china(k, oval=False)
    bed = _greens(k, spinach=True)
    # 窄头在后方收拢，宽头在前方错开，上一片的绿边斜搭着下一片的浅色果肉。
    fan = [(-.59, 1.29, 8.23, .91, .52), (-.91, 1.38, 8.51, .94, .52),
           (-1.2, 1.46, 8.68, 1., .52), (-1.52, 1.21, 8.8, 1.03, .52),
           (-1.84, 1.3, 8.69, .97, .44), (-2.16, 1.32, 8.4, .96, .28),
           (-2.48, 1.27, 8.18, .89, .13)]
    for a, r, length, width, slope in fan:
        with k.place((r*cos(a), 4.75+r*sin(a), 0.), (0., 0., a)):
            _drop(bed, _avocado(k, length, width, slope))
    for x, y, size, angle in [(-6.31, 2.42, .94, -.7), (-3.12, 5.82, .91, .77),
                              (2.83, 6.08, .9, -1.1), (-3.34, -5.68, 1.02, 2.04),
                              (4.75, -4.78, .93, .51)]:
        with k.place((x, y, 0.), (.4*sin(angle), .34*cos(angle), angle), size):
            _drop(bed, _berry(k))
    for x, y, size in [(-7.2, .77, .75), (-6.53, 1.01, .34), (-5.17, 4.77, .49),
                       (-3.26, 3.9, 1.04), (-2.12, 4.1, .49), (.72, 5.93, .92),
                       (1.45, 6.49, .38), (3.52, 3.6, .71), (6.21, 3.34, 1.05),
                       (6.74, 2.32, .37), (6.89, -3.04, .7), (3.16, -5.81, .43),
                       (1.18, -6.5, 1.08), (.33, -6.07, .42), (-5.39, -4.53, .8),
                       (-6.11, -4.17, .44), (-5.28, -3.51, .34), (3.81, 2.95, .27),
                       (.86, -5.81, .35), (6.29, -3.35, .24), (-6.23, -4.68, .3),
                       (-7.48, .19, .3), (7.14, -1.97, .44)]:
        _feta(k, bed, x, y, size)
