"""芝麻贝果与双色淋面甜甜圈。厘米制，盘心为零。"""
from collections import defaultdict
from math import acos, asin, atan2, cos, dist, exp, floor, pi, sin, tau
from random import Random

import numpy as np


def _platter(k, rx, ry, dark, light, edge):
    """长圆浅盘，宽平盘底留出端盘时的滑动余量。"""
    profile = [(0., -.46), (.65, -.46), (.68, -.52), (.69, -.73), (.72, -.73),
               (.73, -.45), (.91, -.34), (.975, -.15), (1., .19), (.998, .34),
               (.987, .39), (.976, .36), (.961, .23), (.952, .18), (.942, .09),
               (.918, 0.), (.69, 0.), (.36, 0.), (0., 0.)]
    palette = {}

    def point(u, v):
        j = round(v*(len(profile)-1))
        r, z = profile[j]
        c, s = cos(tau*u), sin(tau*u)
        scale = r / (abs(c)**3+abs(s)**3)**(1/3)
        x, y = rx*scale*c, ry*scale*s
        p = x, y, z
        tint = k.mix(dark, light, .47+.16*sin(1.32*x+.79*y)+.12*cos(3*y-x)+.21*z)
        palette[p] = k.mix(tint, edge, {9: .48, 10: 1., 13: .59}.get(j, 0.))
        return p

    k.grid("青釉 · 点心盘", 80, len(profile)-1, point, lambda *p: palette[p], rough=.27)


def _scatter(k, surface, rng, count, size, topping, min_up):
    """沿实际三角面撒料，面法线决定倾角。长彩针只落在较平缓的糖衣上。"""
    a, b, c = np.asarray(surface.verts)[surface.faces].transpose(1, 0, 2)
    cross = np.cross(b-a, c-a)
    area = np.linalg.norm(cross, axis=1)
    normals = cross/area[:, None]
    weights = np.where(normals[:, 2] > min_up, area, 0.)
    used = defaultdict(list)
    for face in rng.choices(range(len(area)), weights=weights, k=count*9):
        t, s = rng.random(), rng.random()
        if t+s > 1.:
            t, s = 1-t, 1-s
        xyz = tuple(a[face]*(1-t-s)+t*b[face]+s*c[face])
        ix, iy = (floor(v/size) for v in xyz[:2])
        if any(dist(xyz, p) < size for i in range(ix-1, ix+2) for j in range(iy-1, iy+2)
               for p in used[i, j]):
            continue
        used[ix, iy].append(xyz)
        x, y, z = normals[face]
        with k.place(offset=xyz, rot=(0., acos(z), atan2(y, x))):
            with k.place(rot=(0., 0., rng.uniform(0, tau))):
                topping(k, rng)
        count -= 1
        if count == 0:
            return


def _sesame(k, rng):
    # 薄扁的籽，一端稍尖；底面压进韧皮，向阳的一面留浅色种皮。
    length, width = rng.uniform(.145, .175), rng.uniform(.074, .095)
    points = [(0., 0., -.022), (-.024, 0., .084)]
    faces = []
    for i in range(8):
        a = i*tau/8
        points.append((length*cos(a), width*sin(a)*(1-.31*cos(a)), .024))
        j = (i+1)%8+2
        faces.extend([(0, j, i+2), (1, i+2, j)])
    husk = k.mix("fdd585", "fffae0", rng.random())
    k.mesh("芝麻", points, faces, lambda x, y, z: k.mix("a14a1a", husk, .65+6*z), rough=.34)


_CUT = 1.93
_ARCS = 96
_SEAT = .065  # 从盖片内孔向外量的承托位置，按切面宽度计。


def _bagel_radius(a, t):
    """上下两片沿同一圈刀口，内孔收得比外缘更不规则。"""
    inside = 1.13+.13*cos(2*a+.42)+.102*sin(3*a)+.057*cos(5*a+2.)
    outside = 5.54+.114*sin(3*a+.92)+.085*cos(5*a)+.049*sin(9*a-2.06)+.028*cos(17*a)
    return inside+(outside-inside)*t


def _malt(k, heat):
    gold = k.mix("ffda8e", "e07a1b", 1.85*heat)
    return k.mix(gold, "7e260a", (heat-.46)*1.94)


def _pore(verts, colors, faces, rim, rng):
    """沿面筋向切面下陷，孔口宽窄随原有网格变化。"""
    n = len(rim)
    center = tuple(sum(verts[i][j] for i in rim)/n for j in (0, 1))
    f = len(verts)
    depth = rng.uniform(.19, .26) if n > 4 else rng.uniform(.085, .21)
    verts.append((*center, _CUT-depth))
    colors.append(rng.choice(("ad6c32", "bb884f", "c89262", "986640")))
    scale = rng.uniform(.86, .95) if n > 4 else rng.uniform(.49, .94)
    for j, a in enumerate(rim):
        b = rim[(j+1)%n]
        for t in (.248, .752):
            x, y = ((1-t)*u+t*v for u, v in zip(verts[a][:2], verts[b][:2]))
            r = scale*rng.uniform(.84, 1.)
            verts.append((center[0]+(x-center[0])*r, center[1]+(y-center[1])*r,
                          _CUT-rng.uniform(.009, .046)))
            colors.append(rng.choice(("fff0cb", "f8d99b", "ffe5b8")))
        i = f+1+2*j
        prev, nxt = (i-1 if j else f+2*n), (i+2 if j < n-1 else f+1)
        faces.extend(((a, i, prev), (a, b, i+1, i), (i, i+1, f), (i+1, nxt, f)))


def _cut_half(k, rng):
    # 从刀口外缘横过面瓤，到达内孔再绕盘底回到外缘。
    verts, colors, faces = [], [], []
    layers = 19
    underside = [(.004, .89), (.026, .62), (.072, .33), (.15, .11), (.23, .018),
                 (.32, 0), (.56, 0), (.7, 0), (.79, .028), (.891, .16),
                 (.955, .40), (.99, .7), (.999, .91)]
    rows = layers+1+len(underside)
    for j in range(rows):
        for i in range(_ARCS):
            a = tau*i/_ARCS
            if 0 < j < layers:
                a += tau*rng.uniform(-.19, .19)/_ARCS
                t = 1-(j+rng.uniform(-.19, .19))/layers
                if j in (1, layers-1):
                    t = .974 if j == 1 else .026
                speck = rng.random()**4
                z = _CUT-.044*speck
                color = k.mix("fff5d9", "d3aa78", .91*speck+.08*sin(7*a+11*t))
            else:
                t, h = underside[j-layers-1] if j > layers else (1-j/layers, 1.)
                z = _CUT*h
                color = _malt(k, .4+.13*sin(5*a+3*t)+.08*sin(16*a-h)+rng.uniform(-.15, .16))
            r = _bagel_radius(a, t)
            if j > layers:
                r += .05*sin(17*a+4*h)*sin(pi*h)
            verts.append((r*cos(a), r*sin(a), z))
            colors.append(color)
    for j in range(rows):
        p, q = j*_ARCS, ((j+1)%rows)*_ARCS
        i = 0
        while i < _ARCS:
            # 少数相邻的孔眼沿揉面的方向连成长孔，同时保留共边顶点。
            hole = 0 < j < layers-1 and rng.random() < .24
            wide = hole and j < 10 and i+1 < _ARCS and rng.random() < .22
            end = i+(2 if wide else 1)
            arc = [u%_ARCS for u in range(i, end+1)]
            rim = [p+u for u in arc]+[q+u for u in reversed(arc)]
            if hole:
                _pore(verts, colors, faces, rim, rng)
            else:
                faces.append(rim)
            i = end
    palette = dict(zip(verts, colors))
    k.mesh("贝果 · 切面", verts, faces, lambda *p: palette[p], rough=.58)


def _cap(k, rng):
    steps = 21
    back = (.026, _SEAT, .26, .54, .83, .974)
    palette = {}

    def point(u, v):
        a, j = tau*u, round(v*(steps+1+len(back)))
        if j <= steps:
            b = pi*j/steps
            t = (1+cos(b))/2
            # 面绳搭接处收一道斜褶，拱肩上保留轻微的水煮皱纹和烤斑。
            seam = exp(-((a-4.37-.33*b)/.076)**2)
            crease = .043*sin(5*a+b)+.024*cos(11*a-1.9*b)+.012*cos(21*a+4*b)
            bump = rng.uniform(-.023, .024)+.012*cos(35*a+7*b)
            z = sin(b)*(2.21*(1+crease-.13*seam)+bump)
            r = _bagel_radius(a, t)+sin(b)*(.08*cos(4*a+b)+bump-.10*seam)
            heat = .36+.42*sin(b)+.086*cos(7*a-3*b)+.065*sin(21*a+6*b)
            tone = _malt(k, heat+rng.uniform(-.123, .117)-.48*seam)
        else:
            r = _bagel_radius(a, back[j-steps-1])
            z, tone = 0., "f7deaf"
        p = (r*cos(a), r*sin(a), z)
        palette[p] = tone
        return p

    return k.grid("贝果 · 芝麻盖", _ARCS, steps+1+len(back), point,
                  lambda *p: palette[p], wrap_v=True, rough=.32)


def bagel(k):
    rng = Random(6014)
    # 盖片右沿落盘，靠孔的左侧抵住下片刀口。两支点的高度差确定倾角；
    # 刀口两侧用同一坐标，手机压缩时不会分别取整而互相穿进面瓤。
    edge, seat = _bagel_radius(0., 1.), _bagel_radius(pi, _SEAT)
    angle = asin(_CUT/(edge+seat))
    distance = edge+seat*cos(angle)
    with k.place(rot=(0., 0., .51)):
        _platter(k, 10.95, 7.84, "112b36", "426269", "d9b774")
        with k.place(offset=(-distance/2, 0., 0.)):
            _cut_half(k, rng)
        with k.place(offset=(distance/2, 0., edge*sin(angle)), rot=(0., angle, 0.)):
            cap = _cap(k, rng)
    _scatter(k, cap, rng, 520, .35, _sesame, .42)


# 沿外圈的角度、滴宽和下坠量。巧克力积得厚，草莓糖衣有几处相连的短滴。
_COCOA = ((.52, .15, .33), (1.33, .074, .50), (2.52, .11, .69),
          (3.48, .12, .64), (3.82, .053, .28), (4.43, .088, .81),
          (5.25, .16, .47), (5.87, .072, .60))
_BERRY = ((.18, .074, .65), (.85, .18, .30), (1.93, .067, .31),
          (2.21, .101, .55), (3.18, .12, .36), (3.84, .083, .84),
          (4.08, .093, .43), (4.85, .065, .55), (5.54, .078, .75),
          (5.76, .103, .24))


def _angles(drops):
    # 每个长滴都在滴心和两肩落点，平缓的糖沿才等距细分。
    knots = sorted(a+w*t for a, w, depth in drops if depth >= .5
                   for t in (-1.25, -.87, -.51, 0., .51, .87, 1.25))
    for a, b in zip(knots, knots[1:]+[knots[0]+tau]):
        steps = max(1, round((b-a)/.057))
        for i in range(steps):
            yield (a+i*(b-a)/steps)%tau


def _drips(a, drops, berry):
    edge = .40+.07*sin(5*a)+.064*cos(9*a+1.21)+.034*sin(22*a)
    for angle, width, depth in drops:
        d = 2*sin((a-angle)/2)/width
        edge -= depth/(1+.18*d*d+.62*d**6)
    inside = .4+.089*cos(4*a)-.113*sin(7*a+.44)-.31*max(0., sin(3*a+2*berry))**10
    return edge, inside


def _fried_color(k, a, b):
    # 两面入油后，浮在油面上的一圈面皮仍是浅麦色。
    spot = .10*cos(26*a+8*b)+.06*sin(51*a-13*b)+.058*cos(8*a+4*b)
    pale = (sin(b)-.037*cos(4*a)-.044*sin(7*a+1.4*b))/(.126+.038*cos(11*a+6*b))
    toast = k.mix("ffb746", "b4490c", .45+spot+.12*cos(a-6*b)+.093*cos(5*a+2*b))
    return k.mix(toast, "ffe39e", 1.04*exp(-pale*pale)+.39*spot)


def _iced_ring(k, berry):
    """炸面圈和糖衣在同一张弧面上贴合，内外两圈糖沿向外卷圆。"""
    drops = _BERRY if berry else _COCOA
    rings = list(_angles(drops))
    n, contact = len(rings), 6
    phase = 1.53 if berry else 0.
    dark, light = ("e74777", "ffacc2") if berry else ("371012", "80351d")
    dough, glaze = [], []
    crust, icing = {}, {}
    for a in rings:
        u = a+phase
        outer = (4.33 if berry else 4.5)+.092*sin(3*u)+.052*cos(5*u)+.028*cos(12*u)
        inner = (1.21 if berry else 1.4)+.115*sin(2*u)+.082*cos(5*u-.41)
        h = (1.71 if berry else 1.79)+.088*sin(3*u-.4)+.067*cos(5*u+1)

        def skin(b, depth=0.):
            ripple = .027*cos(7*u+3*b)+.019*sin(19*u-3*b)+.013*cos(31*a+6*b)
            r = (outer+inner)/2+((outer-inner)/2+depth+ripple)*cos(b)
            z = 1.53+.054*cos(4*u)+(.992*h+depth+ripple)*sin(b)
            return r*cos(a), r*sin(a), max(0., z)

        lo, hi = _drips(a, drops, berry)
        # 以拱顶为分界线，在翻过顶点后收向孔内的浅滴。
        def crown(t, inset=0.):
            return pi/2 + t*(pi/2-(lo if t < 0 else hi)-inset)

        join = [crown(2*j/contact-1) for j in range(contact+1)]
        bottom = [pi-hi+(.64+hi)*j/7 for j in range(1, 8)]
        bottom += [pi+.64+(pi-1.28)*j/8 for j in range(1, 9)]
        bottom += [tau-.64+(.64+lo)*j/9 for j in range(1, 9)]
        for b in join+bottom:
            p = skin(b)
            dough.append(p)
            crust[p] = _fried_color(k, u, b)

        lip = [(-.043, .034), (-.061, .089), (-.027, .141)]
        profile = [(b, 0.) for b in reversed(join)]
        profile += [(lo+db, d) for db, d in lip]
        profile += [(crown(j/5, .069), .153+.014*cos(6*u+.87*j)) for j in range(-5, 6)]
        profile += [(pi-hi-db, d) for db, d in reversed(lip)]
        for b, depth in profile:
            p = skin(b, depth)
            glaze.append(p)
            gloss = .46+.112*sin(5*u+4*b)+.06*cos(11*u-6*b)+.141*sin(b)
            icing[p] = k.mix(dark, light, gloss + (.19 if berry else -.073))

    def mesh(name, points, palette, rough, flip=False):
        m = len(points)//n
        faces = []
        for i in range(n):
            a, b = i*m, (i+1)%n*m
            for j in range(m):
                q = (j+1)%m
                face = (a+j, b+j, b+q, a+q)
                # 糖衣底面的绕序相反，换一个起点才能与面团共用接触面的对角线。
                faces.append(face[1:]+face[:1] if flip and j < contact else face)
        return k.mesh(name, points, faces, lambda *p: palette[p], rough=rough)

    mesh("炸面圈", dough, crust, .54)
    return mesh("草莓淋面" if berry else "巧克力淋面", glaze, icing, .19 if berry else .15, True)


def _sprinkle(k, rng):
    color = rng.choice(("fff9d8", "ffcf1c", "ff4875", "42d9d2", "ff7556", "a7e36b", "fff6e9"))
    length = rng.uniform(.198, .248)
    bend = rng.uniform(-.046, .046)
    p = [(-length, 0., .028), (-length+.043, 0., .034),
         (length-.043, bend, .038), (length, bend, .031)]
    k.tube("彩针", p, (.045, .081, .076, .043), color, sides=5, rough=.32)


def doughnut(k):
    rng = Random(3406)
    with k.place(rot=(0., 0., -.28)):
        _platter(k, 11.34, 6.73, "dac7ab", "fffffa", "a46645")
        with k.place(offset=(-4.76, .21, 0.)):
            chocolate = _iced_ring(k, False)
        with k.place(offset=(4.85, -.24, 0.)):
            strawberry = _iced_ring(k, True)
    _scatter(k, chocolate, rng, 53, .52, _sprinkle, .67)
    _scatter(k, strawberry, rng, 69, .52, _sprinkle, .67)
