"""柳州螺蛳粉与桂林卤菜米粉。厘米制，碗口内侧的水线为 z = 0。"""
from math import cos, exp, hypot, pi, sin, tau

from glazed_meats import _loft, _signed_power
from noodler import _base, _bend, _Nest, _scallion, _Surface


def _land(top, p, sink, *, tilt=True):
    """从实模找承重点。宽片向低处倾，不能用一角顶起后面一叠配料。"""
    xs, ys, _ = zip(*p.verts)
    cx, cy = sum(xs)/len(xs), sum(ys)/len(ys)
    gaps = [(x-cx, y-cy, top(x, y)-z) for x, y, z in p.verts]

    def rest(dx, dy):
        h = max(gap-dx*x-dy*y for x, y, gap in gaps)
        return h+.14*(dx*dx+dy*dy), h, dx, dy

    _, h, dx, dy = rest(0, 0)
    if tilt:
        for step in (.29, .15, .08, .04, .02):
            _, h, dx, dy = min(rest(dx+i, dy+j) for i in (-step, 0, step)
                               for j in (-step, 0, step))
    p.verts = [(x, y, z+h+dx*(x-cx)+dy*(y-cy)-sink) for x, y, z in p.verts]
    top.add(p)


def _scatter(k, top, name, cx, cy, spread, count):
    rng = k.rng
    rand = rng.uniform
    used = []
    space = .82 if name in ("炸花生", "酸豆角") else .46
    for _ in range(20*count):
        x, y = rng.gauss(cx, spread), rng.gauss(cy, spread*.76)
        if hypot(x, y) > 6.5 or not -.12 < top(x, y) < 2.55:
            continue
        if any(hypot(x-a, y-b) < space for a, b in used):
            continue
        ring = [top(x+.42*cos(i*pi/4), y+.42*sin(i*pi/4)) for i in range(8)]
        if max(ring) > 2.78 or max(ring)-min(ring) > .94:
            continue
        used.append((x, y))
        rot = (rand(-.3, .3), rand(-.49, .49), rand(0, tau))
        with k.place((x, y, 0), rot):
            if name == "炸花生":
                tone = rand(.21, .62)

                def skin(a, b, c):
                    seam = exp(-45*(a+.21*b+.23)**2)
                    return k.mix("741604", "ffb255", tone+.54*c+.27*seam+.14*sin(8*a-5*b))

                p = k.ell(name, (0, 0, 0), (rand(.46, .58), .353, .31),
                          skin, 10, 6, power=.86, rough=.23)
            elif name == "酸豆角":
                # 把腌青的长豆角短切，切口浅，中心微凹。
                length = rand(.34, .56)

                def bean(a, ring):
                    t, r, cut = ring
                    q = r*(.246+.019*sin(3*a+t))
                    side = k.mix("4d5519", "b2b632", .45+.34*sin(a)+.18*sin(5*a+2*t))
                    return (length*t, q*cos(a), q*sin(a)+.05*t*t), k.mix(side, "eeea85", cut)

                rings = [(-.85, 0, .3), (-1, .7, 1), (-1, .96, .42), (0, 1, 0),
                         (1, .96, .42), (1, .7, 1), (.85, 0, .3)]
                p = _loft(k, name, 8, rings, bean, .31)
            else:
                p = _scallion(k, rng, 0, 0, 0, rand(.205, .30), rand(.11, .71), name == "红椒")
        _land(top, p, .05, tilt=False)
        if len(used) == count:
            break


def _chili_broth(k, top, radius):
    def surface(u, v):
        d = radius*(1-v)
        return d*cos(tau*u), d*sin(tau*u), .075*(1-v)**44

    def stock(x, y, z):
        cloud = .42+.22*sin(.82*x-1.54*y)+.12*cos(1.25*x+2*y)+.19*sin(4*x)*cos(3*y)
        return k.mix("7e1103", "fc5705", cloud+4*z)

    top.add(k.grid("汤底 · 螺蛳粉", 64, 12, surface, stock, rough=.12))
    rand = k.rng.uniform
    for _ in range(57):
        a, r, s = rand(0, tau), rand(.55, .955)*radius, rand(.09, .29)
        x, y = r*cos(a), r*sin(a)
        k.ell("红油花", (x, y, 0), (s, .93*s, .035),
              k.mix("bd2104", "ffb71b", rand(.1, .97)), seg=7, rings=3, rough=.09)


def _tangle(k, top, bundles, nest=None):
    # 同一笊篱下来的几股粉先并行再散开；汤粉两头回到汤下，干粉向下搭住已有粉条。
    rand = k.rng.uniform
    for count, knots in bundles:
        for strand in range(count):
            phase = rand(0, tau)
            trail = []
            for j, (x, y) in enumerate(knots):
                a, b = knots[max(j-1, 0)]
                c, d = knots[min(j+1, len(knots)-1)]
                offset = (.39*(strand-(count-1)/2)+.129*cos(j+phase))/hypot(c-a, d-b)
                trail.append((x-offset*(d-b), y+offset*(c-a)))
            line = _bend(trail, .64)
            path = []
            for j, (x, y) in enumerate(line):
                t = j/(len(line)-1)
                wave = tau*t+phase
                x += .11*cos(2*wave+.54*t)
                y += .14*sin(1.72*wave)
                if nest:
                    scale = max(1., hypot(x, y)/6.83)
                    path.append((x/scale, y/scale))
                else:
                    z = .27+.17*sin(1.7*wave)+.13*cos(3*wave)-.98*(2*t-1)**6
                    path.append((x, y, z))
            if nest:
                path = [(x, y, .77*z-.28) for x, y, z in nest.drape(path, .172)]

            def rice(x, y, z):
                glaze = .55+.14*sin(x-1.1*y+phase)+.08*cos(2*x+3*y)
                if nest:
                    return k.mix("ba7126", "fffbea", glaze+.25*z+.14)
                return k.mix("cf510a", "fffced", glaze+1.7*z)

            top.add(k.tube("圆米粉", path, rand(.163, .187), rice, sides=6, rough=.22))


def _sheet(k, top, x, y, yaw, tilt, length, width, leaf=False):
    """折起的炸腐竹和汆青菜：正反面沿撕口合拢，保留菜心与叶缘的高差。"""
    phase = k.rng.uniform(0, tau)

    def blade(i, j, sign):
        t, v = i/6-1, j/15
        s = 2*v-1
        rough = sin(9*s+5*t+phase)+.63*cos(13*t-5*s)
        a = length*.5*s
        b = width*.5*t
        if leaf:
            b *= (.21+.79*sin(pi*v)**.7)*(1+.035*rough)
            mid = .15*rough*abs(t)+.32*t*t+.12*sin(5*s)-.22*s*s
        else:
            b *= 1+.031*rough+.14*sin(2*s+phase)
            a += .078*sin(11*t+phase)+.15*t
            mid = .215*cos(7*t+3*s+phase)+.11*rough+.16*s*s+.14*t
        thick = .07*min(1., 8*v, 8*(1-v), 7*(1-abs(t)))
        return a, b, mid+sign*thick

    def tint(a, b, c):
        if leaf:
            vein = exp(-32*b*b)+.14*cos(9*a-6*abs(b))
            return k.mix("08441d", "a8d536", vein+.24+.15*sin(4*a+2*b))
        heat = .45+.42*c+.24*sin(11*a-4*b+phase)+.16*sin(17*b+6*c)
        return k.mix("ae4305", "ffe77d", heat)

    # 正反两层的三角形沿同一条对角线拆分。四角换向，避免切出三点都在折边上的面。
    points, faces = [], []
    for sign in (1, -1):
        base = len(points)
        points.extend(blade(i, j, sign) for j in range(16) for i in range(13))
        for j in range(15):
            for i in range(12):
                a = base+j*13+i
                quad = [a, a+1, a+14, a+13]
                if (i, j) in ((0, 14), (11, 0)):
                    quad = quad[1:]+quad[:1]
                faces.append(quad if sign < 0 else [quad[0], *quad[:0:-1]])
    with k.place((x, y, 0), rot=(.12, -tilt, yaw)):
        p = k.mesh("青菜叶" if leaf else "炸腐竹", points, faces, tint, rough=.21 if leaf else .38)
    _land(top, p, .105)


def _shreds(k, top, x, y, direction, count, fungus=False):
    rand = k.rng.uniform
    for i in range(count):
        phase = rand(0, tau)
        length = rand(2.4, 3.7) if fungus else rand(3.2, 4.84)
        width = rand(.26, .39) if fungus else rand(.14, .224)

        def section(a, t):
            r = (1-t**8)**.38
            side = .14*sin(4*t+phase)+width*r*_signed_power(cos(a), .6)
            z = .116*r*_signed_power(sin(a), .69)
            if fungus:
                z += (.16+.55*side)*sin(6*t+phase)
                color = k.mix("170a10", "794133", .28+.7*z+.16*sin(4*a+3*t))
            else:
                z += .087*cos(5*t+phase)
                color = k.mix("b7630e", "fff3af", .61+.96*z+.19*sin(3*a+phase))
            return (t*length*.5, side, z), color

        dx, dy = rand(-1.15, 1.15), rand(-1.14, 1.14)
        # 湿木耳丝向两侧摊开，宽的一面弯曲；酸笋更直，切面露在汤外。
        if fungus:
            dx = .3*dx+.49*(i-count//2)
        with k.place((x+dx, y+dy, 0),
                     rot=(rand(-.46, .46), rand(-.25, .25), direction+rand(-.46, .46))):
            p = _loft(k, "木耳丝" if fungus else "酸笋丝", 8,
                      [-1, -.975]+[i/8 for i in range(-7, 8)]+[.975, 1], section, .24)
        _land(top, p, .09)


def luosifen(k):
    radius = 9.3
    k.bowl(2*radius, 5.85)
    top = _Surface()
    _chili_broth(k, top, radius*.922)
    _tangle(k, top, [
        (5, [(-5.6, -.6), (-5, -5.7), (-.3, -6.3), (4.5, -3.6), (4.4, .3)]),
        (4, [(-6, -3.7), (-2.6, -2), (1.7, -4.9), (4.6, -3), (5.9, -.6)]),
        (4, [(-3.7, 3.1), (-5.9, .2), (-4.3, -3.2), (-.8, -3.), (.8, .7)]),
        (3, [(-1.7, -4.7), (-3.1, .2), (-.4, 2.9), (4.4, 2.1), (5.4, -.6)]),
        (4, [(4.2, -2.8), (.1, -4.2), (-3., -1.2), (-.2, 1.2), (1.9, -.9), (.4, -2.)]),
        (3, [(-5., -2.4), (-1.7, -4.4), (-.5, -1.5), (1., 1.7), (5.4, 1.2)]),
    ])
    _shreds(k, top, -.1, 1.22, 1.42, 7, fungus=True)
    _shreds(k, top, 5.1, -1.82, 1., 10)
    for item in ((4.8, 2.3, .77, .21, 4.5, 2.8), (3.4, 3.6, 1.24, .16, 4.3, 2.6),
                 (1.95, 4.7, 1.79, .34, 4.2, 2.5)):
        _sheet(k, top, *item, leaf=True)
    for i in range(3):
        line = [(2.1+.63*i+1.46*t, 1.39+.27*i+2.22*t, .19*sin(3*t)) for t in (0, .3, .72, 1)]
        _land(top, k.tube("青菜梗", line, [.19, .19, .12, .07], "b5d841", rough=.21), .098)
    for item in ((-5.8, .44, 2.77, .26, 3.65, 2.6), (-4.55, 3.55, 2.1, .39, 3.56, 2.9),
                 (-2.63, 4.8, .18, .24, 3.6, 2.4), (-3.1, 1.84, -.27, -.21, 4.25, 2.65)):
        _sheet(k, top, *item)
    _scatter(k, top, "炸花生", -2.43, -.13, 1.39, 14)
    _scatter(k, top, "葱花", .66, -.31, 1.25, 18)
    _scatter(k, top, "红椒", .8, -.83, 2.3, 12)


def _lu_fen(k, top):
    nest = _Nest()

    def base(u, v):
        d = 6.9*(1-v)
        x, y = d*cos(tau*u), d*sin(tau*u)
        return x, y, .77*_base(x, y)-.28

    top.add(k.grid("酱汁底 · 卤水", 44, 10, base,
                   lambda x, y, z: k.mix("572007", "d18a3d", .41+.18*cos(4*x-3*y)+.28*z),
                   rough=.22))
    # 粉窝的四周顺着碗腹，中央保留拌开前的弯折，卤水只从粉缝透出。
    bundles = []
    for i, radius in enumerate((6.78, 5.94, 4.84, 3.42, 6.81, 5.69, 6.65, 4.24, 6.84)):
        sweep = 4.53+.55*sin(2*i)
        knots = []
        for j in range(10):
            a = i*2.38+sweep*j/9
            d = radius+.21*cos(3*a+i)
            knots.append((d*cos(a), d*sin(a)))
        bundles.append((2, knots))
    bundles.extend([
        (3, [(-6, .5), (-4, -2), (1, -3), (3, .1), (1, 2), (-2, .5)]),
        (3, [(4, -4), (7, -.3), (5, 4), (1, 5), (-3, 3), (-5, -.3)]),
        (3, [(-5, 2.3), (-6, -2), (-4, -5), (1, -6), (4, -4), (5, -.8)]),
        (3, [(-6, .2), (-3, 3.7), (1, 4.7), (3, 1.7), (2, -3.3), (-2, -5)]),
        (3, [(-2, -5), (-5, -1.7), (-3, 1.2), (2, 1.5), (5, -1.1), (5, -3.9)]),
        (3, [(2, 3), (-1, 2.4), (-2.1, -1), (1, -3), (3.5, -1.8), (3.4, .3)]),
        (2, [(-4.6, -1.), (-3, -4), (.7, -5.1), (5, -3.7), (6, -.4), (4, 2.)]),
        (3, [(1., -2.), (-1.4, -1), (-3.8, 1), (-3., 4.), (1.6, 5.), (4., 3.5)]),
        (3, [(-3, -.7), (-4.2, -3.5), (-.7, -6.1), (1.4, -3.9), (-.4, -2.2), (-2.3, .2)]),
        (2, [(-3, -2), (-1.45, -4.3), (1.05, -5.6), (4.6, -5.4), (3.9, -1.5)]),
    ])
    _tangle(k, top, bundles, nest)


def _guoshao(k, top, cx, cy, angle, length):
    """锅烧横切。切面朝前，脆皮沿一条长边，皮下白脂自然过渡到瘦肉。"""
    phase = k.rng.uniform(0, tau)
    # 从后侧沿切面到脆皮、再经背面收拢，留几道短起伏给炸皮小泡。
    profile = [(1, -.22), (1, .18), (.91, .26), (.71, .27), (.56, .26), (.4, .25),
               (.29, .28), (.19, .27), (.12, .29), (.04, .24), (-.1, .29), (-.21, .25),
               (-.3, .28), (-.41, .27), (-.53, .29), (-.6, .27), (-.68, .29),
               (-.73, .34), (-.8, .29), (-.85, .36), (-.94, .32), (-1, .23),
               (-1.02, .07), (-1, -.12), (-.95, -.23), (-.68, -.26), (0, -.25), (.81, -.26)]

    def section(a, t):
        v, h = profile[round(a/tau*len(profile)) % len(profile)]
        width = (1-t**6)**.39
        wave = sin(5*t+phase)+.46*sin(11*t)
        grain = sin(17*t+7*v+phase)*cos(13*v-4*t)
        blister = .5*cos(26*t+37*v+phase)+.42*sin(51*t-13*v)
        rind = v < -.65
        y = width*(1.15*v+.063*wave+.027*grain+.036*rind*blister)+.11*t*t
        z = width*(h+.072*wave+.104*rind*blister)+.11*t*t
        x = .5*length*t
        if rind or abs(t) > .93 or h < 0:
            color = k.mix("7b2103", "ffb620", .56+.36*blister+.24*grain+.3*h)
        else:
            meat = k.mix("913014", "ffbf99", .56+.34*grain+.15*sin(9*v-5*t))
            fat = k.mix("edab64", "fff5ce", .66+.28*grain)
            color = k.mix(meat, fat, .42-6*(v+.024+.117*wave)+.15*grain)
        return (x, y, z), color

    with k.place((cx, cy, 0), (.39, .03, angle)):
        p = _loft(k, "锅烧", len(profile), [-1, -.975, -.92]+[j/11 for j in range(-9, 10)]+
                  [.92, .975, 1], section, .29)
    _land(top, p, .088)


def _beef(k, top, x, y, angle):
    phase = k.rng.uniform(0, tau)

    def slice_face(a, row):
        r, z = row
        edge = 1+.087*cos(3*a+phase)+.05*sin(7*a)
        u, v = 1.96*r*edge*cos(a), 1.14*r*edge*sin(a)
        grain = cos(8*u+3*v)*sin(7*v-6*u+phase)
        color = k.mix("62230a", "cf7942", .64+.32*grain+.11*sin(9*v))
        sinew = exp(-44*(v-.28*cos(3*u+phase))**2)
        return (u, v, z+.1*sin(2*u)+.05*grain), k.mix(color, "dfa471", .72*sinew-.5*r**6)

    with k.place((x, y, 0), (.38, -.08, angle)):
        p = _loft(k, "卤牛肉", 22, [(0, -.24), (.94, -.23), (1, -.16), (.98, -.03)]
                  + [(i/9, 0) for i in reversed(range(9))], slice_face, .31)
    _land(top, p, .074)


def guilin_noodles(k):
    k.bowl(17., 5.2)
    top = _Surface()
    _lu_fen(k, top)
    for item in ((2.49, 3.98, -.48), (3.38, 2.55, -.54), (3.89, .93, -.71)):
        _beef(k, top, *item)
    for item in ((-1.55, 3.44, -.29, 4.3), (-2.37, 1.94, .17, 4.79),
                 (-2.91, .29, .32, 4.57), (-2.98, -1.36, .48, 4.1)):
        _guoshao(k, top, *item)
    _scatter(k, top, "酸豆角", 2.88, -2.65, 1.38, 21)
    _scatter(k, top, "红椒", 2.4, -2.38, 1.26, 14)
    _scatter(k, top, "炸花生", -.33, 4.68, 1.88, 15)
    _scatter(k, top, "葱花", .46, -.6, 1.68, 24)
