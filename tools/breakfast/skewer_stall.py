"""串串摊。煮串以红油面为零，炸串以钢盘底为零；竹签从尖端指向手柄。"""
from math import atan, atan2, cos, hypot, pi, sin, sqrt, tau
from random import Random

from chicken_plates import _pepper
from flower_sides import _floret
from glazed_meats import _loft, _signed_power
from kitchen import Kitchen
from noodler import _scallion, _Surface
from spice_wok import _lotus


def _bamboo(k, tip, end, wet):
    # 吸了汤的尖端偏橘，露出的握把仍是青黄竹色。截面中心都在同一直线上。
    phase = k.rng.random()*tau

    def wood(x, y, z):
        fiber = .15*sin(15*x+4*y+phase)+.09*cos(9*y-6*z)
        dry = k.mix("b67230", "ffecac", .74+fiber)
        return k.mix("af4007", dry, .24+.49*(z if wet else x-3.8))

    points = [tuple(a+(b-a)*t for a, b in zip(tip, end))
              for t in (0., .055, .29, .49, .66, .996, 1.)]
    k.tube("竹签", points, (0., .117, .129, .131, .134, .134, .106),
           wood, sides=9, rough=.34)


def _fold(k, tofu):
    # 薄片沿 X 来回穿签，正反面共用褶线。肉遇热收缩，豆皮两侧保留宽而脆的裙边。
    phase = k.rng.random()*tau
    rows, cols = (68, 14) if tofu else (31, 8)
    length, width, height = (10.36, 1.42, .87) if tofu else (2.93, 1.24, .78)
    pts, faces, colors = [], [], {}
    for i in range(rows+1):
        t = i/rows
        for j in range(cols+1):
            v = 2*j/cols-1
            wave = tau*t*(4.38 if tofu else 1.86)+phase+.53*sin(5*v+8*t)+.68*sin(11*t+phase)
            curl = .55*sin(3*v+13*t+phase)+.45*cos(22*t-8*v)
            # 肉片刀边在收缩时向内卷；豆皮边沿则炸出小泡。
            x = (t-.5)*length + (.093 if tofu else .21)*sin(6*v+phase)
            y = width*v*(.96+.088*cos(19*t+phase)+.06*sin(9*t))
            grain = sin(39*t+8*v)*cos(24*v-32*t+phase)
            z = height*(.93*sin(wave)+.43*curl+(.32*v*v+.12*grain if tofu else .13*grain))
            d = (.084 if tofu else .134)*(1+.24*grain)
            if tofu:
                crust = .72+.37*grain+.24*sin(7*v+7*t)-.29*v**6
                tint = k.mix("ac4009", "ffdc64", crust)
                tint = k.mix(tint, "a62d06", .13+.36*cos(7*v+2*t)+.22*curl)
            else:
                lean = k.mix("681909", "ed793a", .58+.31*grain+.19*curl+.18*sin(wave))
                tint = k.mix(lean, "ffbc64", .86-2.8*abs(v+.46*sin(9*t+phase)))
            for h in (z-d, z+d):
                p = x, y, h
                colors[p] = tint
                pts.append(p)
            n = len(pts)-2
            step = 2*(cols+1)
            if i and j:
                faces.extend(((n-step-2, n-step, n, n-2), (n-step-1, n-1, n+1, n-step+1)))
            if i and j in (0, cols):
                faces.append((n-step, n, n+1, n-step+1)[::1 if not j else -1])
            if j and i in (0, rows):
                faces.append((n-2, n, n+1, n-1)[::-1 if not i else 1])
    return k.mesh("炸豆皮" if tofu else "牛肉片", pts, faces, lambda *p: colors[p], rough=.22)


_FLOOR = -4.20


def _pot(k):
    profile = [(0., -4.58), (7.84, -4.58), (8.33, -4.48), (8.71, -4.12),
               (8.89, -3.45), (9.01, -.48), (9.04, .51), (9.16, .63), (9.21, .76),
               (9.13, .87), (8.98, .88), (8.82, .77), (8.8, 0.), (8.63, -3.47),
               (8.48, -3.87), (8.21, -4.12), (7.74, _FLOOR), (0., _FLOOR)]

    def steel(x, y, z):
        a = atan2(y, x)
        shine = .46+.23*sin(5*a+.3*z)+.22*cos(13*a)+.11*sin(24*a)
        tint = k.mix("34404c", "dde1da", shine)
        if hypot(x, y) < 8.85:
            return k.mix(tint, "9d401b", .72-.77*z)
        return k.mix(tint, "fffeeb", 3.4*(z-.61))

    k.lathe("釉碗 · 钢锅", profile, steel, seg=88, rough=.18)
    for side in (-1, 1):
        loop = [(8.65, -1.92, -.59), (9.94, -1.91, .07), (10.69, -1.8, .42),
                (11.21, -1.56, .54), (11.42, -1.19, .59), (11.42, 1.19, .59),
                (11.21, 1.56, .54), (10.69, 1.8, .42), (9.94, 1.91, .07), (8.65, 1.92, -.59)]
        with k.place(scale=(1., 1., .61)):
            k.tube("釉碗 · 锅耳", [(side*x, y, z) for x, y, z in loop],
                   (.31, .24, .29, .32, .34, .34, .32, .29, .24, .31), steel, 10, rough=.19)
        for y in (-1.92, 1.92):
            k.ell("釉碗 · 铆钉", (side*8.80, y, -.4), (.21, .36, .36), "aeb8bb", 10, 6, rough=.18)

    def oil(u, v):
        r = 8.805*(1-v)
        x, y = r*cos(tau*u), r*sin(tau*u)
        z = .019*sin(3*x-2*y)*cos(2*x+3*y)+.064*(1-v)**48
        return x, y, z

    def stock(x, y, z):
        wave = .23*sin(.86*x+1.2*y)+.18*cos(1.4*x-.83*y)+.14*sin(3*y+4*x)
        tint = k.mix("590302", "f83106", .62+wave)
        return k.mix(tint, "ff8209", -.36+1.2*wave+5*z+.30*(hypot(x, y)/8.8)**6)

    k.grid("汤底 · 红油", 80, 19, oil, stock, rough=.12)


def _shiitake(k):
    # 六条刀口往外逐渐收尖，沟底陷下去、露出菌肉，帽缘仍是完整的栗色皮。
    phase = k.rng.random()*tau
    profile = [(0., -.68), (.23, -.65), (.28, -.32), (.47, -.27), (.83, -.48),
               (.94, -.42), (1., -.23), (.97, .09), (.83, .37), (.68, .54),
               (.5, .66), (.31, .74), (.16, .77), (0., .79)]

    def cap(a, ring):
        r, z = ring
        grain = .048*sin(3*a+phase)+.033*cos(5*a-2*z)
        x, y = 1.72*r*cos(a)*(1+grain), 1.62*r*sin(a)*(1+grain)
        if z < -.34:
            tint = k.mix("a76322", "ffe7ab", .46+.35*cos(20*a))
        else:
            tint = k.mix("350e06", "bc5721", .47+.23*sin(4*x+y+phase)+3*grain)
        if z > .30:
            cut = max(0., min(1., 1.35-5*r*abs(sin(3*a)), 4.3-5*r))
            z -= .24*cut
            tint = k.mix(tint, "fff0b4", 1.55*cut)
        return (x, y, z+.08*r*sin(3*a+phase)), tint

    _loft(k, "花菇", 60, profile, cap, .185)


def _boil(k, name, x, y, z, dx, dy, height):
    # 每串用食材处的落点和签斜率决定两端。藕和菇沿切面穿，给镜头留出刀口。
    def at(h):
        return x+dx*(h-z), y+dy*(h-z), h

    _bamboo(k, at(_FLOOR), at(height), True)
    elevation = atan(1/hypot(dx, dy))
    azimuth = atan2(dy, dx)
    if name in ("藕", "菇"):
        with k.place(at(z), (elevation, 0., azimuth-pi/2)):
            if name == "藕":
                with k.place((0, 0, -.10), (0., 0., pi/8), (1.02, 1.02, 1.19)):
                    _lotus(k)
            else:
                _shiitake(k)
    else:
        with k.place(at(z), (0., -elevation, azimuth)):
            if name == "花":
                with k.place((1., 0, 0), scale=.705):
                    _floret(k, dry=False)
            elif name == "丸":
                for h in (-1.42, 1.13):
                    k.ell("鱼丸", (h, 0, 0), (1.23, 1.21, 1.25),
                          lambda a, b, c: k.mix("ce6114", "fff7bf", .79+.17*sin(7*a+4*b)*cos(8*c)),
                          seg=18, rings=12, rough=.23)
            else:
                _fold(k, tofu=False)


def _spices(k, top):
    rng = Random(719)
    # 椒段吃水约半截。先用实面剔掉碰到签或主料的落点，余下油面留给花椒和油星。
    for i in range(120):
        a = rng.uniform(0., tau)
        r = 7.85*sqrt(rng.random())
        x, y = r*cos(a), r*sin(a)
        with k.place((x, y, .06), (rng.random(), 0, a+1.57+rng.uniform(-1., 1.)), .92):
            _pepper(k)
        p = k.parts[-1]
        if any(hypot(u, v) > 8.28 or top(u, v) > -.26 for u, v, _ in p.verts):
            k.parts.pop()
            continue
        p.name = "干辣椒"
        top.add(p)
    for i in range(416):
        a, r = tau*rng.random(), 8.18*sqrt(rng.random())
        x, y = r*cos(a), r*sin(a)
        if top(x, y) > -.08:
            continue
        d = rng.uniform(.076, .196)
        if i % 5 == 0:
            p = k.ell("辣椒籽", (x, y, .024), (d, .78*d, .041), "ffd465",
                      6, 3, rot=(.27, .09, a), rough=.25)
        elif i % 3:
            color = rng.choice(("ff980e", "ec5304", "ffb51c"))
            p = k.ell("红油花", (x, y, .004), (d, .87*d, .038), color, 6, 3, rough=.13)
        else:
            p = k.ell("花椒", (x, y, .048), (d, d, .94*d),
                      lambda u, v, z: k.mix("2b0808", "9e3513", .32+2*z), 7, 4, rough=.26)
        top.add(p)


def chuanchuan(k: Kitchen):
    _pot(k)
    first = len(k.parts)
    for row in (
        ("肉", -5.65, -3.34, .68, -.82, .12, 7.18),
        ("藕", -2.34, -4.22, .74, -.34, .47, 8.13),
        ("肉", 1.26, -4.50, .53, .28, .32, 6.95),
        ("菇", 4.9, -3.25, .58, .68, .46, 7.95),
        ("花", -5.92, .23, .07, -.71, .22, 7.7),
        ("丸", -3.48, -.22, .38, -.43, .32, 8.54),
        ("菇", .08, -.68, .54, -.01, .73, 8.6),
        ("花", 3.12, -.04, .06, .14, .31, 8.57),
        ("肉", 6.33, .35, .44, .49, .217, 9.2),
        ("肉", -4.4, 3.64, .82, -.60, .43, 9.5),
        ("花", -1.24, 3.8, .25, -.20, .32, 9.37),
        ("肉", 2.33, 4.47, .78, .28, .54, 8.87),
        ("丸", 5.39, 3.85, .52, .46, .25, 8.6),
    ):
        _boil(k, *row)
    top = _Surface()
    for p in k.parts[first:]:
        if p.name != "竹签":
            for i, (x, y, z) in enumerate(p.verts):
                oil = .11*cos(7*x+3*y)*sin(8*y+z)
                p.colors[i] = k.mix(p.colors[i], "b72001", .45-.38*z+oil)
        top.add(p)
    _spices(k, top)


def _tray(k):
    # 冲压盘的底面是平的，四角圆滑，边缘向外翻出一道窄亮边。
    profile = [(0., -.33), (.85, -.33), (.91, -.24), (.94, -.06), (.97, .33),
               (.998, .37), (1., .42), (.996, .49), (.96, .49), (.948, .43),
               (.927, .13), (.901, .025), (.881, 0.), (.69, 0.), (.42, 0.), (0., 0.)]

    def steel(a, ring):
        r, z = ring
        c, s = cos(a), sin(a)
        d = r/(c**14+s**14)**(1/14)
        x, y = 7.52*d*c, 11.38*d*s
        shine = .61+.17*cos(11*a)+.16*sin(6*a)+.09*sin(2*x+y)
        tint = k.mix("334155", "cbd5d8", shine-.31*(.05 < z < .37))
        return (x, y, z), k.mix(tint, "f2f3e9", 6*(z-.407))

    _loft(k, "长碟 · 钢盘", 80, profile, steel, .196)


def _sausage(k, count, lean):
    # 每刀斜切到肠芯外，切口两翼炸得鼓起；不把一根肠拆成几颗球。
    rng = k.rng
    phase = rng.uniform(0, tau)
    rings = [(-5.6, 0., 0.), (-5.51, .43, 0.), (-5.29, .78, 0.),
             (-5.05, .92, 0.), (-4.76, .99, 0.)]
    for i in range(count):
        center = -4.+8.*i/(count-1)+rng.uniform(-.064, .064)
        for t, radius, cut in ((-.41, 1., 0.), (-.28, 1.067, .04), (-.21, 1., .36),
                               (0., .38, 1.), (.19, 1., .41), (.26, 1.06, .05), (.42, 1., 0.)):
            rings.append((center+t, radius, cut))
    rings.extend(((-x, r, cut) for x, r, cut in reversed(rings[:5])))

    def section(a, ring):
        t, r, cut = ring
        c, s = cos(a), sin(a)
        facing = .68*s-.73*c
        opened = min(1., max(0., 1.49*facing-.15))
        grain = sin(6*a+5*t+phase)*cos(7*t-3*a)
        radius = 1.15*(r if abs(t) > 4.5 else 1.+opened*(r-1.))
        radius *= 1.+.028*grain+.039*cos(4*a+t)+.034*sin(t+phase)
        x = t+lean*(.68*c+.73*s)*min(1., 5.60-abs(t))
        shade = .58+.23*grain+.14*cos(3*t+a)+.12*sin(9*a+phase)
        tint = k.mix("8c2007", "f95914", shade)
        tint = k.mix(tint, "ffad55", 2.34*opened*cut)
        tint = k.mix(tint, "570e05", (cut**3)*opened+.58*(abs(t)/5.6)**8)
        return (x, radius*c, radius*s), tint

    return _loft(k, "花刀肠", 24, rings, section, .167)


def _cake(k, length):
    phase = k.rng.uniform(0., tau)
    rings = [-1., -.994, -.975, -.947]+[.9*i/19 for i in range(-19, 20)]+[.947, .975, .994, 1.]

    def section(a, t):
        r = (1.-t**18)**.36
        x = length*t/2
        y = 1.34*r*_signed_power(cos(a), .41)
        z = .74*r*_signed_power(sin(a), .42)
        grain = sin(11*x+6*y)*cos(9*y-3*x+phase)
        crust = .045*sin(7*a+20*t)+.063*grain+.042*cos(4*t+phase)
        point = x, y*(1+crust), z*(1+crust)+.069*cos(7*t+phase)
        base = k.mix("d2630e", "ffe488", .64+.42*grain)
        sauce = k.mix("912004", "f55f06", .61+.26*grain+.21*sin(3*x-5*y))
        stroke = .54+.31*cos(8*y+.44*x+phase)+.18*sin(3*y+x)+.32*z-.30*t**8
        return point, k.mix(base, sauce, stroke)

    return _loft(k, "脆皮年糕", 24, rings, section, .23)


def _potato(k):
    phase = k.rng.uniform(0., tau)
    profile = [(0., -.38), (.61, -.37), (.89, -.36), (.98, -.28), (1., -.12), (1., .24),
               (.96, .37), (.84, .39), (.68, .40), (.5, .42), (.31, .43), (.15, .42), (0., .41)]

    def slice_face(a, ring):
        r, h = ring
        ripple = cos(3*a+phase)+.45*sin(8*a)
        x, y = 2.43*r*cos(a)*(1+.035*ripple), 1.85*r*sin(a)*(1+.058*ripple)
        grain = cos(11*x-7*y)*sin(6*x+9*y+phase)
        z = h+.062*grain+.16*r**3*ripple+.096*y*y
        edge = k.mix("ac3c06", "ffd159", .62+.24*ripple+.22*grain)
        sauce = k.mix("812006", "ff6e0d", .62+.37*grain+.17*cos(4*y-2*x))
        return (x, y, z), k.mix(edge, sauce, 1.33-r+.19*sin(8*y+phase))

    return _loft(k, "炸土豆片", 32, profile, slice_face, .254)


def _dress(k, top):
    rng = Random(583)
    placed = []
    for i in range(1280):
        x, y = rng.uniform(-10.4, 10.4), rng.uniform(-11.4, 11.4)
        z = top(x, y)
        if z < .67 or any(hypot(x-u, y-v) < .32 for u, v in placed):
            continue
        dx, dy = (top(x+.095, y)-top(x-.095, y))/.19, (top(x, y+.095)-top(x, y-.095))/.19
        slope = hypot(dx, dy)
        if slope > 1.42:
            continue
        with k.place((x, y, z), (0., -atan(slope), atan2(dy, dx))):
            if i % 10 == 0:
                p = _scallion(k, rng, 0, 0, 0, rng.uniform(.16, .22), .21)
            else:
                seed = i % 3 != 0
                size = (.151, .078, .048) if seed else (.101, .09, .052)
                tint = rng.choice(("ffe598", "fff3ce", "ffd88c") if seed else ("c83404", "88200a"))
                p = k.ell("白芝麻" if seed else "辣椒碎", (0., 0., 0.), size, tint,
                          seg=6, rings=3, rot=(0., 0., rng.uniform(0., pi)), rough=.35)
        # 以配料的下缘找实面，不能让小粒浮在花刀的沟上面。
        lift = max(top(u, v)-h for u, v, h in p.verts)-.025
        if lift > (.205 if p.name == "葱花" else .13):
            k.parts.pop()
            continue
        p.verts = [(u, v, h+lift) for u, v, h in p.verts]
        placed.append((x, y))


def fried_skewers(k: Kitchen):
    top = _Surface()
    with k.place(rot=(0., 0., -.59)):
        _tray(k)
        # 同盘的长签朝右前方，柄的长短和开合角随手摆开。每一片都单独贴住盘底。
        for name, x, y, turn, end, h, rise in (
            ("肠", -.39, -8.27, -.078, 12.47, 1.18, .012),
            ("糕", .56, -5.16, -.048, 13.32, .78, .019),
            ("皮", -.53, -1.94, .012, 12.02, 1.06, .004),
            ("肠", .42, 1.25, -.019, 13.78, 1.16, .008),
            ("糕", -.37, 4.24, .029, 11.93, .76, .013),
            ("片", .43, 7.86, .065, 13.15, .54, .034),
        ):
            with k.place((x, y, 0), (0, 0, turn)):
                _bamboo(k, (-6.10, 0, h-6.10*rise), (end, 0, h+end*rise), False)
                first = len(k.parts)
                if name == "肠":
                    _sausage(k, 7 if y < 0 else 8, .54 if y < 0 else -.47)
                elif name == "糕":
                    _cake(k, 10.68 if y < 0 else 11.14)
                elif name == "皮":
                    _fold(k, tofu=True)
                else:
                    for center in (-2.65, 2.62):
                        with k.place((center, 0., 0.)):
                            _potato(k)
                for p in k.parts[first:]:
                    floor = min(z for _, _, z in p.verts)
                    p.verts = [(u, v, z-floor) for u, v, z in p.verts]
                    top.add(p)
    _dress(k, top)
