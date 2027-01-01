"""意式腊肠披萨与芝士海鲜焗饭。尺寸为厘米，开口朝向前排。"""
from math import atan2, cos, exp, hypot, pi, sin, tau
from random import Random

from noodler import _Surface
from wok_favorites import _land


def _melt(k, x, y, tomato):
    """同一片融酪随鼓泡上色，披萨薄处露番茄，焗饭厚处留奶油白。"""
    a = x+.24*cos(2.1*y+x)
    b = y+.32*sin(1.7*x-.6*y)
    pool = .58*sin(2*a+1.56*b)+.6*cos(2.8*b-a)+.4*sin(3.2*a-b)
    bubble = .47*cos(4.4*a+1.2*b)+.47*sin(4.7*b-1.7*a)+.34*cos(6*x-4*y)
    fleck = .26*cos(11.8*y+4.2*x)+.16*sin(13.4*x-7.2*y)
    heat = bubble+.42*pool+fleck if tomato else .74*bubble+.71*pool+fleck+.17
    butter = k.mix("ffb328", "fff4c2", .82-.67*heat)
    toast = k.mix("fe9513", "842509", (heat-.71)*1.3)
    cheese = k.mix(butter, toast, 1.87*(heat-.52))
    if tomato:
        sauce = k.mix("a32408", "ff6022", .44+.38*bubble+fleck)
        cheese = k.mix(cheese, sauce, .28-1.13*pool+.21*bubble+.9*max(0., hypot(x, y)-5.85))
    return cheese, .092*pool+.063*bubble+.039*heat**2


def _pizza_sector(k, wedge):
    # 同一张饼的两段圆弧，向外鼓起的面包与薄底连续。用封闭的剖面显出断口。
    start, stop, steps = (-.53, .53, 32) if wedge else (.53, tau-.53, 150)
    section = [(.32*i, 0., .65) for i in range(21)]
    section += [(6.56, 0., .79), (6.69, 0., 1.05), (6.82, 0., 1.28),
                (6.95, 0., 1.47), (7.09, 0., 1.56), (7.24, .01, 1.65),
                (7.38, .03, 1.67), (7.55, .068, 1.62), (7.69, .13, 1.52),
                (7.81, .21, 1.38), (7.91, .37, 1.19), (7.98, .55, .99),
                (8.01, .76, .76)]
    points, faces, colors = [], [], {}

    def vertex(p, color):
        colors[p] = color
        points.append(p)
        return len(points)-1

    # 在鼓边沿弧长撒焦斑，切走的角与整饼沿用同一张分布。
    oven = Random(513)
    spots = [(oven.uniform(-.53, tau-.53), oven.uniform(-.4, 2.64), oven.uniform(.14, .48))
             for _ in range(94)]

    def row(t):
        nearby = [(7.4*abs(u-t), angle, size) for u, angle, size in spots if abs(u-t) < .11]

        def skin(r, h):
            along = atan2(h-.76, r-7.26)
            flour = .21*cos(81*t+17*h)+.18*sin(37*t+29*h)
            roast = k.mix("ffe3a1", "bd5511", .01+.32*h+flour+.14*cos(9*t+h))
            distance = min((hypot(dx, .82*(along-angle))/size for dx, angle, size in nearby),
                           default=2.)
            return k.mix(roast, "2e1511", 2.65-2.1*distance+flour)

        bottom, top = [], []
        for r, lo, hi in section:
            puff = min(1., max(0., (r-6.4)*2.1))
            shift = (.102*sin(4*t)-.06*cos(9*t)+.046*cos(17*t+1.3*r))*puff
            d = r+shift
            x, y = d*cos(t), d*sin(t)
            rise = .12*cos(11*t)+.072*sin(5*t)+.055*sin(23*t+2*r)+.038*cos(37*t+4*r)
            low = lo*(1+rise)
            bottom.append(vertex((x, y, low), skin(r, low)))
            if r == section[-1][0]:
                top.append(bottom[-1])
                continue
            cheese, lift = _melt(k, x, y, True)
            high = hi*(1+puff*rise)+(1-puff)*lift
            tint = k.mix(cheese, skin(r, high), (r-6.42)*4.8)
            top.append(vertex((x, y, high), tint))
        return bottom, top

    def join(left, right, reverse):
        for i in range(len(left)-1):
            q = (left[i], right[i], right[i+1], left[i+1])
            faces.append(q[::-1] if reverse else q)

    for i in range(steps+1):
        angle = start+(stop-start)*i/steps
        base, lid = row(angle)
        if i:
            join(prev_base, base, False)
            join(prev_lid, lid, True)
        prev_base, prev_lid = base, lid
        if i not in (0, steps):
            continue

        # 刀口上层是红酱和芝士，下层面瓤的气孔往切面内凹。
        prior = base
        for j in range(1, 11):
            layer = []
            for a, b in zip(base, lid):
                x, y, z = points[a]
                r = hypot(x, y)
                height = points[b][2]-z
                h = j/10
                if j == 10 or a == b:
                    layer.append(b)
                    continue
                pore = sin(17*r+3*h)+cos(18*h-4*r)+.54*sin(29*r+22*h)
                # 外壁和顶皮在切面边缘很薄，孔深随剩余面瓤厚度收至零。
                inner = max(0., min(1., (r-6.55)*5, (7.86-r)*3.5))
                depth = inner*max(0., pore-.71)*min(.073, .27*height*min(h, 1-h))
                inset = depth if i == 0 else -depth
                color = k.mix("ffecbc", "ae5b20", .16+.28*pore+3*depth)
                if r <= 6.55 and j >= 6:
                    color = k.mix("ba2b0a", colors[points[b]], (j-6)*.42)
                layer.append(vertex((x-inset*sin(angle), y+inset*cos(angle), z+h*height), color))
            join(prior, layer, i == 0)
            prior = layer

    return k.mesh("披萨切角" if wedge else "披萨饼", points, faces,
                  lambda *p: colors[p], rough=.42)


def _salami(k, top, cx, cy, radius):
    phase = k.rng.uniform(0., tau)
    cup = k.rng.uniform(.12, .26)
    # 保留卷起的肠衣和薄片中间积油的浅洼，下表面贴合融酪。
    rings = [(0., 0.), (.37, 0.), (.68, 0.), (.92, .015), (1., .092),
             (.97, .152), (.82, .156), (.68, .145), (.52, .131), (.37, .14), (0., .13)]
    colors = {}

    def point(u, v):
        a = tau*u
        r, h = rings[round(v*(len(rings)-1))]
        wave = sin(3*a+phase)+.66*cos(5*a-phase)+.46*sin(7*a+phase)
        d = radius*r*(1+.032*wave)
        x, y = cx+d*cos(a), cy+d*sin(a)
        up = r**4*(cup+.094*wave)
        z = top(x, y)-.034+h+max(0., up)
        p = (x, y, z)
        speck = k.rng.random()
        oil = k.mix("8c0c04", "ed4011", .26+.17*wave+.64*speck)
        meat = k.mix(oil, "ffcb6c", (speck-.78)*4.1)
        colors[p] = k.mix(meat, "6c1508", (r-.86)*4.45+.16*wave)
        return p

    return k.grid("意式腊肠", 20, len(rings)-1, point, lambda *p: colors[p], rough=.135)


def _leaf(k, top, x, y, direction, size):
    """叶脉凹下，两边翻弯。先弯叶片，再将它落在下方的实际三角面上。"""
    def blade(u, v):
        length = (2*v-1)*size
        width = .45*size*sin(pi*v)**.79
        cross = cos(u*tau)
        across = width*cross
        rise = width*(.17+.22*abs(cross)+.12*sin(tau*u)+.11*sin(5*v))
        return length, across, rise+.12*length**2

    with k.place((x, y, 0), (0, 0, direction)):
        k.grid("罗勒", 10, 8, blade,
               lambda a, b, c: k.mix("1d540f", "9dd337", .35+.29*cos(15*b)+.4*c), rough=.38)
    _land(k, -1, top, .032)


def pizza(k):
    # 扁平的深色陶盘让开切缝，盘沿以内给整份披萨留出端动余量。
    k.lathe("青釉 · 黑陶盘", [(0, -.7), (6., -.7), (6.16, -.89), (6.52, -.89),
            (6.6, -.69), (9.7, -.49), (10.13, -.32), (10.23, -.13), (10.2, .055),
            (10.11, .13), (9.96, .12), (9.85, 0.), (7., 0.), (3.8, 0.), (0, 0.)],
            lambda x, y, z: k.mix("22303c", "52616a", .3+.15*cos(x-y)+3*z),
            seg=96, rough=.33)

    # 以切角的中线为局部横轴，保留角尖两侧的空隙。
    portions = [
        (-1.10, -.57, [(3.19, 3.73, 1.18), (.67, 4.78, 1.2), (-1.74, 4.5, 1.07),
                       (-3.67, 3.12, 1.08), (-5.26, 1.42, .97), (-4.65, -1.17, 1.22),
                       (-3.59, -3.65, 1.13), (-1.28, -4.59, .94), (1.23, -4.91, 1.19),
                       (3.58, -3.82, 1.01), (-1.19, .06, 1.04), (-2.12, -1.96, .95),
                       (.37, -2.18, 1.19), (.52, 2.11, 1.03)]),
        (1.16, -.608, [(2.31, .09, .94), (4.78, 1.16, 1.09), (4.94, -1.24, 1.12)]),
    ]
    top = _Surface()
    for offset, angle, sites in portions:
        cx, cy = offset*cos(-.57), offset*sin(-.57)
        with k.place((cx, cy, 0.), (0, 0, angle)):
            top.add(_pizza_sector(k, offset > 0))
        for a, b, radius in sites:
            x, y = cx+a*cos(angle)-b*sin(angle), cy+a*sin(angle)+b*cos(angle)
            top.add(_salami(k, top, x, y, radius))
    for leaf in [(-2., 3.94, .58, .99), (-3.15, 3.81, 2.8, .82), (-.95, -2.57, -.76, .88)]:
        _leaf(k, top, *leaf)


def _casserole(k):
    def glaze(x, y, z):
        d = hypot(x, y)
        red = k.mix("501112", "b1371c", .54+.17*z+.1*cos(.7*x-.9*y))
        gold = k.mix(red, "e29b56", (z-.61)*2.8)
        return k.mix(gold, "fff1ce", (8.19-d)*6.8) if z > -.2 else red

    with k.place(scale=(1., .82, 1.)):
        k.lathe("釉碗 · 焗碟", [(0., -2.), (5.4, -2.), (5.48, -2.17), (5.85, -2.17),
                (5.94, -2.), (7.38, -1.89), (7.74, -1.78), (8.02, -1.62),
                (8.21, -1.27), (8.35, -.45), (8.42, .54), (8.49, .69), (8.47, .83),
                (8.37, .935), (8.22, .955), (8.08, .91), (7.99, .81), (7.94, .56),
                (7.81, -.58), (7.68, -1.04), (7.46, -1.33), (7.19, -1.48),
                (6.88, -1.55), (4., -1.55), (0., -1.55)], glaze, seg=88, rough=.24)

    for side in (-1, 1):
        arm = [(7.98, -1.78, .42), (8.47, -1.78, .52), (9.31, -1.78, .73),
               (9.57, -1.71, .79), (9.73, -1.52, .82), (9.77, -1.25, .825)]
        path = arm+[(9.77, 0., .825)]+[(x, -y, z) for x, y, z in reversed(arm)]
        k.tube("釉碗 · 耳柄", [(side*x, y, z) for x, y, z in path],
               [.37, .33]+[.29]*9+[.33, .37],
               lambda x, y, z: k.mix("651610", "ba3b1d", (z-.31)*1.3), sides=13, rough=.23)


def _scoop(x, y):
    # 舀口向前偏右，前边薄，后半留着成片的芝士顶。
    return (hypot((x-1.32)/4.05, (y+2.68)/2.34)
            + .041*sin(4*x+y)+.031*cos(3*y-2*x))


def _gratin(k, prawns):
    base = [(0., -1.55), (6.26, -1.55), (6.75, -1.40), (7.11, -.98),
            (7.32, -.35), (7.45, .42), (7.48, .71)]
    rows = len(base)+44
    colors = {}

    def point(u, v):
        j = round(v*rows)
        a = tau*u
        if j < len(base):
            r, z = base[j]
            return r*cos(a), .82*r*sin(a), z
        r = (rows-j)/44
        x, y = 7.47*r*cos(a), 6.12*r*sin(a)
        cheese, lift = _melt(k, x, y, False)
        shape = sin(1.4*x+1.2*y)+.61*cos(2.3*y-.58*x)+.4*sin(3.9*x-2.1*y)
        # 虾仁的弯腹压出浅窝，边缘的芝士沿虾背隆起。
        hollow = max(exp(-5.4*(hypot(x-cx, y-cy)/size-.97)**2)
                     for cx, cy, _, size in prawns)
        cap = 1.07+.61*(1-r*r)+.17*shape+lift-.37*hollow
        # 软饭和芝士共用一张闭合网格，裂口处的酱色向下渗进米隙。
        coarse = sin(6*x-3*y)+cos(7.2*y+4*x)+.84*sin(11*x+9*y)
        rice = .89+.058*shape+.047*coarse
        tint = k.mix("de691d", "ffefb2", .61+.24*coarse+.15*shape)
        cover = min(1., max(0., 4.9*(_scoop(x, y)-.85)))
        z = rice+cover*(max(.84, cap)-rice)
        p = (x, y, z)
        colors[p] = k.mix(tint, cheese, 1.75*cover-.43)
        return p

    return k.grid("芝士焗饭", 144, rows, point, lambda *p: colors.get(p, "db923b"), rough=.275)


def _prawn(k, top, x, y, turn, scale):
    # 虾背朝外、腹部朝内；六个收缩节沿弧线逐段细下去，末节向内扣。
    colors = {}
    curl = k.rng.uniform(4.52, 4.98)

    def point(u, v):
        a, t = tau*u, turn+curl*(v-.5)
        ring = .5+.5*cos(tau*(5.7*v-.11*cos(a)+.06*sin(a)))
        taper = sin(.5*pi*min(1., 13*v, 10*(1-v)))
        fat = (.71-.13*v-.28*v**3)*(1-.105*ring**3)*taper
        spine = .97-.18*v**4
        d = scale*(spine+fat*cos(a))
        px, py = x+d*cos(t), y+d*sin(t)
        high = scale*(fat*(1-sin(a))+.05*sin(pi*v))
        # 贴着融软的芝士压进去，虾背仍是一段连续的弧面。
        support = top(px, py)
        axis = top(x+scale*spine*cos(t), y+scale*spine*sin(t))
        z = support-.114+high*(1.+.67*(axis-support))
        p = (px, py, z)
        stripe = .33+.34*cos(a)+.17*v+.57*ring**3-.14*sin(9*a+4*t)
        flesh = k.mix("fff1cc", "ff985c", stripe*1.36)
        colors[p] = k.mix(flesh, "dc3910", 1.59*(stripe-.55))
        return p

    return k.grid("焗虾仁", 17, 38, point, lambda *p: colors[p], rough=.27)


def _rice_grains(k, top, prawns):
    rng = k.rng
    placed = []
    for _ in range(350):
        x, y = rng.uniform(-2.35, 4.98), rng.uniform(-4.87, -.55)
        if _scoop(x, y) > .84 or any(hypot(x-px, y-py) < .347 for px, py in placed):
            continue
        if any(hypot(x-cx, y-cy) < 1.75*s+.25 for cx, cy, _, s in prawns):
            continue
        placed.append((x, y))
        tint = rng.uniform(.48, .98)
        k.ell("拌饭米粒", (x, y, 0), (rng.uniform(.19, .26), .115, .107),
              lambda a, b, c: k.mix("dc7829", "fff3c9", tint+2.1*c),
              seg=8, rings=4, rot=(0., rng.uniform(-.31, .31), rng.random()*pi), rough=.32)
        _land(k, -1, top, .088)
        if len(placed) == 62:
            break


def baked_rice(k):
    _casserole(k)
    top = _Surface()
    prawns = [(2.16, -2.52, 2.55, 1.), (-4.12, -1.61, .48, 1.06),
              (-1.78, 2.58, 3.84, .91), (3.87, 1.68, -1.02, .97)]
    top.add(_gratin(k, prawns))
    _rice_grains(k, top, prawns)
    for prawn in prawns:
        top.add(_prawn(k, top, *prawn))

    # 欧芹只撒在几处芝士上，留出舀口。
    for x, y in [(-5.05, 1.5), (-2.76, -3.23), (-1.43, .32), (1.14, 3.43), (5.38, -.58)]:
        for _ in range(k.rng.randint(4, 8)):
            a = x+k.rng.uniform(-.44, .44)
            b = y+k.rng.uniform(-.36, .36)
            k.ell("欧芹碎", (a, b, 0.), (k.rng.uniform(.095, .18), .077, .049),
                  k.rng.choice(("365910", "55841a", "277320")), seg=6, rings=4,
                  rot=(0., 0., k.rng.uniform(0., pi)), power=.73)
            _land(k, -1, top, .026)
