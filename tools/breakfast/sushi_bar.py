"""什锦握寿司和手捏鲑鱼饭团。局部零面是碟心，单位为厘米。"""
from math import atan2, cos, exp, pi, sin, sqrt, tau

from noodler import _Surface
from picnic import _grains


def _loft(k, name, rows, rough, loop=False):
    """缝合带顶点色的截面，首尾可收成极点，或绕回第一圈。"""
    n, m = len(rows[0]), len(rows)
    colors = {p: tint for row in rows for p, tint in row}
    steps = m if loop else m-1

    def point(u, v):
        return rows[round(v*steps) % m][round(u*n)][0]

    return k.grid(name, n, steps, point, lambda *p: colors[p], wrap_v=loop, rough=rough)


def _dish(k, oval=False):
    # 寿司用铁青釉角盘；饭团的底边较宽，放在低口椭圆碟上。
    if oval:
        rx, ry, power = 10.4, 7.15, 3.4
        dark, light, rim = "357179", "85abaa", "253f4d"
    else:
        rx, ry, power = 10.2, 6.83, 6
        dark, light, rim = "172735", "53626a", "98c5bd"
    profile = (
        (0, -.42), (.48, -.42), (.51, -.79), (.53, -.84), (.58, -.84),
        (.60, -.47), (.85, -.31), (.95, -.13), (.997, .30), (1, .47),
        (.995, .53), (.987, .56), (.977, .53), (.97, .47), (.966, .42),
        (.957, .34), (.95, .24), (.926, .054), (.90, 0), (.65, 0), (.38, 0), (0, 0))
    rows = []
    for r, z in profile:
        row = []
        for i in range(80):
            a = tau*i/80
            d = r/(abs(cos(a))**power+abs(sin(a))**power)**(1/power)
            x, y = d*rx*cos(a), d*ry*sin(a)
            haze = .37+.22*sin(4*a+8*r)+.14*cos(.5*x+y)+.09*sin(3*y+x)
            color = k.mix(dark, light, haze if r else .4)
            if z == .53 or z == .56:
                color = k.mix("90502b", "d79753", .71+.28*sin(7*a))
            if z in (.42, .34):
                color = k.mix(color, rim, .76+.16*sin(11*a))
            row.append(((x, y, z), color))
        rows.append(row)
    _loft(k, "长碟 · 青瓷" if oval else "长碟 · 铁青釉", rows, .28)


def _rice_color(k, h, speck):
    return k.mix("ccbdab", "fffef7", .37+.83*h+speck)


def _nori(k, x, y, z):
    crimp = .28*sin(16*x-7*y+17*z) + .17*cos(21*y+11*x-5*z)
    return k.mix("101019", "48513e", .35+.18*cos(4*x+y+5*z)+crimp)


def _arch(x, y):
    # 一条弧同时决定握过的饭顶和鱼片底。伸出饭身的两端继续下垂。
    t = x/3.14
    return 2.16-.48*t*t-.51*t**4-.19*y*y


def _shari(k, phase):
    profile = [(0, 0), (.65, 0), (.83, 0), (.926, .04)]
    profile += [(.942+.049*sin(pi*i/10), .085+.835*i/10) for i in range(11)]
    profile += [(.90, .977), (.825, 1.), (.60, 1.), (.31, 1.), (0, 1.)]
    rings = []
    for r, h in profile:
        row = []
        for i in range(44):
            t = tau*i/44
            grain = r*(1+.025*sin(3*t+phase)+.013*cos(7*t+2*h))
            x = 2.30*grain*cos(t)*(1+.24*sin(t)**2)
            y = 1.31*grain*sin(t)*(1+.28*cos(t)**2)
            row.append((x, y, h*_arch(x, y)))
        rings.append(row)
    relief = _grains(k.rng, rings)
    rows = []
    for ring, (_, height) in zip(rings, profile):
        row = []
        for x, y, z in ring:
            h, tone = relief[x, y, z]
            bump = .105*h if .03 < height < .95 else 0
            p = x+x*bump/2.3, y+y*bump/1.31, z
            row.append((p, _rice_color(k, h, tone)))
        rows.append(row)
    _loft(k, "手握醋饭", rows, .31)


def _topping(k, kind, phase):
    # 沿鱼片的斜刀纹排截面。脂纹从鱼背翻到侧面，收口薄，中段保留厚度。
    shrimp = kind == "熟虾"
    salmon = kind == "鲑鱼刺身"
    stations = [(-1, 0), (-.98, 0), (-.94, 0), (-.88, 0)]
    for center in (-.748, -.46, -.16, .17, .49, .75):
        t = center+(.02 if shrimp else .054)*sin(8*center+phase)
        width = (.079 if shrimp else .030)*(.88+.24*cos(11*center+phase))
        stations.extend(((t-width*1.52, 0), (t-width*.55, 1), (t+width*.42, .91),
                         (t+width*1.38, 0)))
    stations.extend(((.88, 0), (.94, 0), (.98, 0), (1, 0)))
    section = [(-.88, .019), (-.58, 0), (0, 0), (.58, 0), (.88, .019),
               (.978, .11), (1., .43), (.99, .76), (.93, .94)]
    section += [(i/7, 1.) for i in range(6, -7, -1)]
    section += [(-.93, .94), (-.99, .76), (-1., .43), (-.978, .11)]
    rows = []
    for t, band in stations:
        end = min(1., max(0, (1-abs(t))*8))**.32
        width = (1.45+.09*cos(3*t+phase)-.11*t*t)*end
        if shrimp:
            width *= .88+.23*t-.16*t*t
        row = []
        for side, h in section:
            y = side*width + .098*sin(4*t+phase)
            x = 3.12*t
            if shrimp:
                x += (.32*y*y-.17*y)*(.95-.5*t*t)
                thickness = .84-.29*exp(-23*y*y)-.21*abs(side*end)**3-.08*band
                color = k.mix("ed6b27", "fff0db", .18+.09*cos(20*t)+.76*band+.22*abs(side))
            else:
                x += (.65*y-.105*y*y+.15*y*sin(4*t+phase)+.05*sin(3*y+phase))*(1-.74*t*t)
                thickness = .51+.11*cos(2*t+phase)-.087*(side*end)**2-.027*band
                if salmon:
                    flesh = k.mix("e84722", "ffa24d", .46+.27*cos(6*t+phase)+.21*side)
                    color = k.mix(flesh, "ffe4b9", (.73+.12*sin(7*t+2*y))*band)
                else:
                    flesh = k.mix("9d0e26", "fb5662", .69+.16*sin(5*t+phase)-.16*side)
                    color = k.mix(flesh, "ffbbbb", .095*band)
            z = _arch(x, y)-.037+thickness*(.36+end*(h-.36))
            row.append(((x, y, z), k.mix(color, "892717", .24*(1-h))))
        rows.append(row)
    _loft(k, kind, rows, .19)
    if shrimp:
        # 对剖的虾身末端留两片尾扇，橙红硬边渐薄。
        for side in (-1, 1):
            def fan(u, v):
                span = sin(pi*v)**.47 if 0 < v < 1 else 0
                x = -4.42+1.65*v
                y = side*(.14+.49*(1-v)**1.35) + .245*span*cos(tau*u)
                z = .61+.95*v*v+.19*(1-v)**6+.14*span*sin(tau*u)
                return x, y, z

            k.grid("虾尾", 10, 10, fan, lambda x, y, z: k.mix(
                "d44013", "ffbf60", .37+.22*cos(28*y)+.22*(x+4)), rough=.26)


def _roll(k, kind, phase):
    """海苔、压实的米圈和卷心共用不规则的内外边。切口略朝前。"""
    n = 36

    def contour(i, fraction):
        t = tau*i/n
        c, s = cos(t), sin(t)
        pressure = 1+.044*cos(4*t+phase)+.023*sin(3*t)+.014*cos(9*t+phase)
        edge = 1.65*pressure
        heart = .83+.074*sin(3*t+phase)+.072*cos(5*t)
        x = c*edge*fraction+(1-fraction)*(.105+1.05*heart*c)
        y = s*edge*fraction+(1-fraction)*(.088+.93*heart*s)
        return x, y

    def cut(x, y):
        return 2.31+.147*y+.032*sin(5*x-2*y+phase)

    profile = [(.992, .01), (1, .04), (1, .17), (1, .36), (1, .52),
               (1, .72), (1, .91), (1, .99), (.975, 1), (.93, .99), (.93, .01)]
    rows = []
    for fraction, h in profile:
        row = []
        for i in range(n):
            t = tau*i/n
            f = fraction + .027*sin(10*t+5*h+phase)+.016*cos(17*t-4*h)
            x, y = contour(i, f)
            p = x, y, h*(cut(x, y)+.045*sin(7*t))
            row.append((p, _nori(k, *p)))
        rows.append(row)
    _loft(k, "卷海苔", rows, .33, loop=True)

    profile = [(0, 0), (.85, 0), (.951, .025), (.954, .93), (.939, .99)]
    profile += [(.9-i*.102, 1) for i in range(9)]
    profile += [(-.014, .975), (0, .84)]
    rings = []
    for fraction, h in profile:
        row = []
        for i in range(n):
            x, y = contour(i, fraction)
            row.append((x, y, cut(x, y)*h))
        rings.append(row)
    relief = _grains(k.rng, rings)
    rows = []
    for ring in rings:
        row = []
        for x, y, z in ring:
            h, tone = relief[x, y, z]
            p = x, y, z+(.089*h if z > 1.75 else 0)
            row.append((p, _rice_color(k, h, tone)))
        rows.append(row)
    _loft(k, "卷醋饭", rows, .32, loop=True)

    profile = [(0, 0), (.96, 0), (1.026, .025), (1.024, .97), (.98, 1)]
    profile += [(i/8, 1) for i in range(7, -1, -1)]
    rows = []
    for r, h in profile:
        row = []
        for i in range(n):
            a, b = contour(i, 0.)
            x, y = a*r, b*r
            z = h*(cut(x, y)+.08+.047*cos(7*x+6*y)+.03*sin(8*y-7*x+phase))
            if kind == "金枪鱼":
                tint = k.mix("a21529", "f95962", .55+.32*sin(8*x+3*y))
            elif kind == "鲑鱼":
                tint = k.mix("ff6b25", "ffdc98", .85*max(0, cos(10*x-7*y))**4)
            else:
                seam = x+.16*sin(5*y)-.12
                z -= .13*h*exp(-75*seam*seam)
                tint = k.mix("ffc721", "f68478", .5+7*seam)
            row.append(((x, y, z), tint))
        rows.append(row)
    _loft(k, "卷心 · "+kind, rows, .24)


def _garnish(k):
    # 薄姜片带两道弯，逐片按下方已落盘的实际三角面定高。
    top = _Surface()
    for j in range(6):
        a = j*2.42
        width = .84-.047*j
        length = 1.47-.085*j
        curl = .13+.026*j

        def wafer(u, v):
            x = (v*2-1)*length
            r = sin(pi*v)**.46 if 0 < v < 1 else 0
            y = r*width*cos(tau*u)
            z = .068*r*sin(tau*u)+curl*(y/width)**2+.071*sin(3*x+a)+.092*x*x
            return x, y, z

        with k.place((6.57+.31*sin(a), -2.72+.36*cos(a), 0), (0, 0, a)):
            piece = k.grid("姜片", 14, 11, wafer, lambda x, y, z:
                           k.mix("e86055", "ffe3c7", .45+.5*z+.08*cos(10*y)), rough=.25)
        dz = max(max(0., top(x, y))-z for x, y, z in piece.verts)
        piece.verts = [(x, y, z+dz) for x, y, z in piece.verts]
        top.add(piece)

    profile = [(0, 0), (.72, 0), (.94, .06), (1., .23), (.94, .47), (.81, .61),
               (.75, .75), (.61, .93), (.51, 1.13), (.38, 1.27), (.21, 1.34), (0, 1.42)]

    def mound(u, v):
        r, h = profile[round(v*(len(profile)-1))]
        a = tau*u
        b = .14*sin(7*a+3*h)+.107*cos(12*a-6*h)+.052*sin(5*a)
        d = r*(1+b)
        return d*cos(a)+.145*h, .87*d*sin(a), h+.11*h*r*sin(8*a+4*h)

    with k.place((4.63, -4.23, 0)):
        k.grid("山葵", 32, len(profile)-1, mound, lambda x, y, z:
               k.mix("739329", "d2e16c", .44*z+.28*cos(14*y-9*x)), rough=.52)


def sushi(k):
    _dish(k)
    for x, y, angle, kind in ((-5.65, 2.31, 1.05, "鲑鱼刺身"),
                              (-1.81, 2.41, 1.16, "金枪鱼赤身"),
                              (1.96, 2.48, 1.02, "鲑鱼刺身"),
                              (5.70, 2.41, 1.21, "熟虾")):
        with k.place((x, y, 0), (0, 0, angle)):
            _shari(k, x)
            _topping(k, kind, x)
    for x, y, a, kind in ((-5.93, -3.47, -.14, "金枪鱼"), (-2.11, -3.78, .23, "蛋与蟹柳"),
                          (1.62, -3.49, -.31, "鲑鱼")):
        with k.place((x, y, 0), (0, 0, a)):
            _roll(k, kind, x)
    _garnish(k)


# 饭团局部 X 沿着底边，Y 方向是厚度。竖着从正中掰开，两半各自转向镜头。
_HALF = 3.83
_BAND = .42
_TOE = (0, .006, .021, .048, .082, .12)


def _tear(y, z, phase):
    return .297*(z-2.82)+.063*sin(3*y+z+phase)+.053*cos(4*z-2*y)


def _heart(a, phase):
    r = 1+.087*sin(4*a+phase)+.055*cos(9*a-1)+.037*sin(13*a)
    return .13+1.28*r*cos(a), 2.78+1.84*r*sin(a)


def _size(t, phase):
    # 肩部捏出两道斜边，到底角才迅速收圆。裹海苔的底面空出一层薄片。
    s = sqrt(1-t**8)
    taper = (sqrt(t*t+.080)-sqrt(.080))/(sqrt(1.080)-sqrt(.080))
    base = .85*(1-s)+.064*min(1, max(0, (.48-abs(t))/.06))
    height = (6.54+.105*sin(phase+5*t)-5.13*taper)*s
    depth = 2.04*(1-.084*t*t)*s**.78
    return base, height, depth


def _flank(t, side, f, split, phase):
    """同一份捏痕供白米和海苔取样。f 从平底升到圆顶。"""
    base, height, depth = _size(t, phase)
    if f < .12:
        roundness = .77+.23*sqrt(1-(1-f/.12)**2)
    elif f > .74:
        roundness = sqrt(max(0., 1-((f-.74)/.26)**2))
    else:
        roundness = 1.
    wave = .025*sin(4*f+6*t+phase)+.015*cos(11*t-7*f)
    y = side*depth*roundness*(1-.093*f+wave)
    z = base+f*height
    x = _HALF*t+(_tear(y, z, phase)*(1-t)**2 if split else 0.)
    return x, y, z


def _pocket(rim, phase):
    # 将断面的每条射线接到馅边。米层在边沿翻进掰口，凹面藏在鲑鱼下面。
    rows = []
    for i in range(10):
        q = i/10
        row = []
        for _, y, z in rim:
            a = atan2((z-2.78)/1.84, (y-.13)/1.28)
            b, c = _heart(a, phase)
            py = b+(y-b)*q
            pz = c+(z-c)*q
            x = _tear(py, pz, phase)+.42*(1-q)**12+.067*sin(15*a-3*q)
            row.append((x, py, pz))
        rows.append(row)
    return rows


def _triangle(k, split, phase):
    heights = (*_TOE, *(.15+.035*i for i in range(22)), .91, .938, .962, .981, .995, 1.)
    path = [(0, 0), (.53, 0)] + [(1, f) for f in heights]
    path += [(-1, f) for f in reversed(heights[:-1])] + [(-.53, 0)]
    start = 0 if split else -28
    rings = [[_flank(i/28, side, f, split, phase) for side, f in path]
             for i in range(start, 29)]
    if split:
        rings = _pocket(rings[0], phase)+rings

    # 沿连续表面压出米粒的亮肩。海苔下把米压紧，掰口则留下松散的边。
    relief = _grains(k.rng, rings)
    rows = [[((.66, .13, 2.78), "d1b593")]*len(path)] if split else []
    for j, ring in enumerate(rings):
        t = 1-(len(rings)-1-j)/28
        row = []
        for (x, y, z), (side, f) in zip(ring, path):
            h, tone = relief[x, y, z]
            if split and t < 0:
                x -= .165*h
            else:
                press = min(1, max(0, (abs(t)-_BAND)*13, (z-3.95)*2))
                lift = .105*h*press
                x += lift*t
                y += lift*y/2.04
                z += lift*max(0, (f-.66)*2.9)*(1-t**8)
            row.append(((x, y, z), _rice_color(k, h, tone)))
        rows.append(row)
    _loft(k, "掰开白饭" if split else "三角白饭", rows, .30)


def _wrap(k, split, phase):
    # 一张片的正反两层走同一条 U 形线，再沿两侧切边缝合，不能用扇面封住整个 U。
    verts, faces, colors = [], [], {}
    steps = 12 if split else 24
    start = 0 if split else -_BAND
    for i in range(steps+1):
        t = start+(_BAND-start)*i/steps
        base, height, _ = _size(t, phase)

        def at_side(side):
            high = 3.62+.11*sin(5*t+phase)+.048*cos(17*t)+.11*side
            reach = (high-base)/height
            return [(side, f) for f in _TOE] + [
                (side, .12+(reach-.12)*j/12) for j in range(1, 13)]

        path = at_side(-1)[::-1]+[(0, 0)]+at_side(1)
        n = len(path)
        for outer in (True, False):
            for side, f in (path if outer else reversed(path)):
                x, y, z = _flank(t, side, f, split, phase)
                wrinkle = .019*sin(11*x+7*z)+.022*cos(21*x-3*z+phase)
                thickness = .064+min(1., 7*f)*wrinkle if outer else -.019
                turn = min(1., f/.12)
                y += side*thickness*sqrt(1-(1-turn)**2)
                z -= thickness*(1-turn)
                p = x, y, max(z, 0)
                colors[p] = _nori(k, *p)
                verts.append(p)
        if i:
            for j in range(2*n):
                a = 2*n*(i-1)+j
                b = 2*n*(i-1)+(j+1) % (2*n)
                faces.append((a, b, b+2*n, a+2*n))
        if i in (0, steps):
            for j in range(n-1):
                a, b = 2*n*i+j, 2*n*(i+1)-1-j
                faces.append((a, b, b-1, a+1) if not i else (a, a+1, b-1, b))
    k.mesh("饭团海苔", verts, faces, lambda *p: colors[p], .29)


def _salmon(k, phase):
    # 熟鲑鱼沿肌节掰开。每道缝由深变浅，几片薄肉从同一切面翘起。
    def flesh(y, z):
        along = z+.46*y+.12*sin(3*y+phase)
        seam = (.5+.5*cos(7*along+phase-.36*cos(5*y)))**5
        fiber = sin(19*along+sin(11*y))
        x = .297*(z-2.82)-.161+.077*seam+.011*fiber
        tone = .73-.56*seam+.17*fiber+.125*cos(5*y+3*z)
        return x, k.mix("ec6332", "ffbb8c", tone)

    rows = []
    for r, inset in [(i/16, 0) for i in range(17)] + [(1.03, .15), (.95, .43), (0, .47)]:
        row = []
        for i in range(56):
            y, z = _heart(tau*i/56, phase)
            y = .13+(y-.13)*r
            z = 2.78+(z-2.78)*r
            x, tint = flesh(y, z)
            if inset:
                x = _tear(y, z, phase)+inset
            else:
                x += (.061+.044*cos(4*z-2*y))*r**5
            row.append(((x, y, z), tint))
        rows.append(row)
    _loft(k, "鲑鱼馅", rows, .39)

    for cy, cz, length, width, tilt in ((-.19, 3.98, .47, .19, 1.07),
                                        (.72, 3.40, .58, .34, .62),
                                        (-.67, 2.96, .51, .21, -.11),
                                        (.21, 2.61, .62, .33, .78),
                                        (.11, 1.67, .44, .20, 1.25)):
        angle = tilt+.22*sin(phase+3*cz)

        def flake(u, v):
            b = tau*u
            taper = sin(pi*v)**.24 if 0 < v < 1 else 0
            h = (2*v-1)*length
            w = width*taper*sin(b)*(1+.14*cos(21*v))+.084*v*v
            y = cy+w*cos(angle)+h*sin(angle)
            z = cz-w*sin(angle)+h*cos(angle)
            x = flesh(y, z)[0]+.082-.144*v+.061*taper*cos(b)
            return x, y, z

        k.grid("鲑鱼碎", 12, 9, flake, lambda x, y, z:
               k.mix("ff9962", "ffdab6", .35+.39*cos(9*y+16*z)), rough=.32)

    # 黏在掰口的几粒散米，一端仍在凹边内，不铺满整只饭团。
    for a in (.34, 1.45, 1.76, 2.49, 3.93, 4.2, 5.2):
        y, z = _heart(a, phase)
        x = _tear(y, z, phase)-.062
        k.ell("掰口米粒", (x, y, z), (.12, .13, .302), "fff6de",
              seg=7, rings=5, rot=(a-.24, .22, .08), rough=.29)


def onigiri(k):
    _dish(k, oval=True)
    for x, y, angle, split in ((-4.53, 1.39, .30, False),
                               (1.06, -2.86, 2.06, True), (5.39, -1.37, .93, True)):
        with k.place((x, y, 0), (0, 0, angle)):
            _triangle(k, split, x)
            _wrap(k, split, x)
            if split:
                _salmon(k, x)
