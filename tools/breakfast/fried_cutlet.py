"""日式炸猪排：横切外脊，翻一片看刀口。单位厘米。"""
from math import cos, hypot, pi, sin, tau

import numpy as np

from glazed_meats import _loft
from kitchen import Kitchen, _transform
from noodler import _Surface


def _loin(k, width, length, height, end, turned):
    phase = k.rng.random()*tau

    def edge(sign):
        # 从肉芯经薄粉衣到蓬起的粗糠。首尾各留一面没下刀的圆头。
        if end == sign:
            rings = ((0., 1.), (.39, .96), (.65, .84), (.83, .62), (.97, .36))
        elif turned and sign > 0:
            rings = [(r, 1.) for r in (0., .14, .25, .36, .46, .55, .64, .72, .79)]
            rings += [(.84, .999), (.89, .994), (.95, .965), (1., .88)]
        else:
            rings = ((0., 1.), (.26, 1.), (.49, 1.), (.69, 1.), (.79, 1.),
                     (.84, .999), (.89, .994), (.95, .965), (1., .88))
        return [(r, t*sign) for r, t in rings]

    rows = edge(-1) + [(1., i/6) for i in range(-5, 6) if i*end < 2]
    rows += list(reversed(edge(1)))

    def cross_section(a, row):
        r, t = row
        # 薄炸衣各圈沿同一角度向外放，表面的粗糠只改变半径，不能折回刀口。
        a += .26*cos(a) + .023*cos(7*a+phase)
        tip = end*t > .32
        crust = max(0., (r-.90)*10) if not tip else r
        crisp = crust*k.rng.uniform(-1., 1.)
        bulge = 1+.03*sin(3*a+phase)+.032*cos(7*a+phase+2*t)+.027*sin(13*a+phase)
        scale = r*(bulge+.083*crisp)/(abs(cos(a))**3+abs(sin(a))**3)**(1/3)
        y = .5*length*scale*cos(a)
        z = height*.49*scale*sin(a)
        x = .5*width*t
        if r < .84 and not tip:
            fibre = .53+.20*sin(12*y+5*z+phase)+k.rng.uniform(-.14, .14)
            pink = k.mix("dc9e80", "fff7e6", fibre)
            # 外脊一头略带白脂，切面不是均匀的白板。
            rgb = k.mix(pink, "fff5d8", 5*(y/length-.24)+.18*sin(9*z))
        elif r < .90 and not tip:
            rgb = k.mix("a84c0a", "ffc260", .37+.32*sin(7*y-6*z+phase))
        else:
            heat = .52+.49*crisp+.17*sin(4*y-3*t+phase)+.073*z
            gold = k.mix("8b3004", "ffa21c", heat)
            rgb = k.mix(gold, "ffdb7a", 2.25*heat-1.57)
        return (x, y, z), rgb

    cut = _loft(k, "炸猪排", 40, rows, cross_section, .54)
    _fray(k, cut, turned)
    if not turned:
        def slant(x, y, z):
            if z < -.38*height:
                z = -.38*height+.20*(z+.38*height)
            return x-.31*z, y, z

        cut.verts = [slant(*p) for p in cut.verts]
    return cut


def _fray(k, cut, turned):
    # 从肉芯朝外掀起糠尖，不沿相邻凹面的法线向彼此生长。
    points, faces = np.asarray(cut.verts), np.asarray(cut.faces)
    a, b, c = points[faces].transpose(1, 0, 2)
    n = np.cross(b-a, c-a)
    area = np.linalg.norm(n, axis=1)
    nx, ny, nz = (n/area[:, None]).T
    _, green, blue = np.asarray(cut.colors).T
    gold = (green-blue > 32) & (blue < 124)
    center = (a+b+c)/3
    ray = center.copy()
    ray[:, 0] = 0.
    ray /= np.maximum(1e-8, np.linalg.norm(ray, axis=1)[:, None])
    up, front = (nx, -.5*nz-.86*ny) if turned else (nz, .5*nx-.86*ny)
    side = (gold[faces].all(axis=1) & (abs(up) < .79) & (front > .26) & (area > .024)
            & ((ray*n).sum(axis=1) > .32*area))
    for i in np.flatnonzero(side):
        if k.rng.random() > 9*area[i]:
            continue
        tip = center[i] + ray[i]*k.rng.uniform(.073, .177)
        j = len(cut.verts)
        cut.verts.append(tuple(tip))
        cut.colors.append(k.mix("dc6b0c", "ffdc66", k.rng.uniform(.15, 1.)))
        p, q, r = cut.faces[i]
        cut.faces[i] = (p, q, j)
        cut.faces.extend(((q, r, j), (r, p, j)))


def _panko(k, cut, surface):
    # 每片是有棱、有尖头的面包碎，根部嵌入上层炸衣。
    rng = k.rng
    shoulder = .73*max(z for _, _, z in cut.verts)
    sites = [(x, y) for (x, y, z), (_, g, b) in zip(cut.verts, cut.colors)
             if z > shoulder and b < 120 and g-b > 42 and surface(x, y)-z < .07]
    faces = [(j, (j+1) % 4, 5) for j in range(4)]
    faces += [((j+1) % 4, j, 4) for j in range(4)]
    for x, y in rng.sample(sites, min(len(sites), 74)):
        x += rng.uniform(-.083, .083)
        y += rng.uniform(-.083, .083)
        z = surface(x, y)
        if z < shoulder:
            continue
        length = rng.uniform(.12, .26)
        w = rng.uniform(.058, .121)
        h = rng.uniform(.087, .205)
        toast = rng.uniform(.04, .82)
        verts = [(-length, 0., .012), (0., -w, h*.21), (length*.84, 0., h*.74),
                 (length*.16, w, .012), (0., 0., -.048), (0., 0., h)]
        with k.place((x, y, z), rot=(0., 0., rng.random()*tau)):
            k.mesh("面包糠", verts, faces,
                   lambda a, b, c: k.mix("aa4306", "ffdf79", toast+.29*c/h), rough=.51)


def _sauce(k, surface, cx, width, end, second):
    # 猪排酱横淋两笔，进刀处断开。过高的单颗糠尖不把整道酱线顶起。
    def section(a, t):
        x = cx-.29 + width*(.45*t-.15*end)*(1-.39*abs(end))
        y = -2.13+.94*second+.083*x+.29*sin(1.13*x+.9*second)
        scale = (1-t*t)**.32
        spread = .44-.23*second+.084*cos(2.2*x+second)+.047*sin(7*x)
        y += spread*scale*cos(a)
        h = surface(x, y)
        z = h+.016 + .14*scale*sin(a)
        color = k.mix("380e04", "9d3912", .46+.20*cos(3*x+2*y)+.19*sin(a))
        return (x, y, z), color

    _loft(k, "猪排酱", 8, [i/5 for i in range(-5, 6)], section, .135)


def _cutlet(k):
    # 中间偏右的一片翻面，单独给它留出炸衣的厚度。其余略斜切、顺原形排回。
    cuts = ((-6.77, -2.17, 1.52, 4.18, 1.85, -1),
            (-4.87, -2.63, 1.96, 6.11, 2.17, 0),
            (-2.61, -1.81, 1.94, 7.19, 2.26, 0),
            (-.44, -2.08, 2.02, 7.62, 2.32, 0),
            (2.28, -2.35, 2.46, 7.42, 2.12, 0),
            (4.89, -2.01, 1.83, 6.31, 2.14, 0),
            (6.74, -1.45, 1.49, 4.18, 1.88, 1))
    for i, (x, y, width, length, height, end) in enumerate(cuts):
        turned = i == 4
        piece = _loin(k, width, length, height, end, turned)
        place = _transform((x, y, 0.), (0., -pi/2 if turned else 0., .024*sin(2*i)))
        piece.verts = [place(p) for p in piece.verts]
        floor = min(z for _, _, z in piece.verts)
        piece.verts = [(a, b, z-floor) for a, b, z in piece.verts]
        surface = _Surface()
        surface.add(piece)
        _panko(k, piece, surface)
        if not turned:
            _sauce(k, surface, x, width, end, False)
            if i in (1, 2, 3):
                _sauce(k, surface, x, width, end, True)


def _cabbage(k):
    # 压实的内层和散开的菜丝共用一个上蓬下扁的轮廓。
    def mound(x, y, z):
        return -2.03+4.04*x, 4.86+2.43*y, 1.32+(2.91 if z > 0 else 1.32)*z

    def core(u, v):
        a, b = tau*u, pi*(v-.5)
        return mound(cos(a)*cos(b), sin(a)*cos(b), sin(b))

    k.grid("菜丝底", 32, 14, core, lambda x, y, z: k.mix(
        "aece52", "fffedd", .72+.19*sin(8*x-5*y)+.22*cos(9*z+4*x)), rough=.56)

    rng = k.rng
    for i in range(125):
        # 菜丝沿菜堆绕弧，中心收进菜堆作锚，两头翘起；横截面薄而扁。
        a = rng.uniform(-pi, 0.) if i % 3 else rng.random()*tau
        b = rng.uniform(.05, 1.51)
        tilt = rng.uniform(-1.28, 1.28)
        normal = (cos(a)*cos(b), sin(a)*cos(b), sin(b))
        along = (-sin(a), cos(a), 0.)
        up = (-cos(a)*sin(b), -sin(a)*sin(b), cos(b))
        tangent = [u*cos(tilt)+v*sin(tilt) for u, v in zip(along, up)]
        across = [v*cos(tilt)-u*sin(tilt) for u, v in zip(along, up)]
        length, phase = rng.uniform(.68, 1.31), rng.random()*tau
        width, shade = rng.uniform(.082, .147), rng.uniform(.26, 1.)

        def shred(angle, t):
            n = [p*cos(length*t)+q*sin(length*t) for p, q in zip(normal, tangent)]
            rise = .93+min(1., 2*abs(t))*(.17+.072*sin(6*t+phase)+.049*t*t)
            bend = .064*sin(6*t+phase)+.022*cos(13*t-phase)
            # 在菜堆的经纬面上先切出薄带再展宽，长边与短边不会拧到对面。
            if abs(t) <= 1:
                bend += width*cos(angle)/3
                rise += .015*sin(angle)
            x, y, z = mound(*(u*rise+v*bend for u, v in zip(n, across)))
            color = k.mix("bada53", "ffffeb", shade+.15*cos(5*t+phase)+.12*sin(angle))
            return (x, y, max(.018, z)), color

        _loft(k, "包菜丝", 4, [-1.08, *(j/4 for j in range(-4, 5)), 1.08], shred, .46)


def _lemon(k):
    # 沿长轴取一瓣，亮黄外皮包住两侧的白瓤与浅黄色果肉。
    edge = (0., .07, .15, .27, .39, .55, .69, .78, .84, .9, .945, 1.)
    profile = [(r, -.64) for r in edge] + [(1., .16*i) for i in range(-3, 4)]
    profile += [(r, .64) for r in reversed(edge[1:])]

    def wedge(u, v):
        a = pi*(v-.5)
        r, arc = profile[round(len(profile)*u) % len(profile)]
        return 2.52*sin(a), 2.38*r*cos(a)*sin(arc), -2.38*r*cos(a)*cos(arc)

    def flesh(x, y, z):
        radius = hypot(y, z)/2.38
        layer = hypot(radius, x/2.52)
        fleck = .52+.26*sin(12*x-8*z)+.21*cos(14*y+10*x)
        if layer > .953:
            return k.mix("ef9906", "fff122", fleck)
        if layer > .82 or radius < .085:
            return k.mix("ffe98c", "ffffe1", fleck)
        return k.mix("ffc028", "fffcb2", fleck+.18*sin(25*x+9*z))

    with k.place((5.27, 4.03, 0.), rot=(-.18, 0., -.37)):
        part = k.grid("柠檬角", len(profile), 28, wedge, flesh, rough=.28)
    bottom = min(z for _, _, z in part.verts)
    part.verts = [(x, y, z-bottom) for x, y, z in part.verts]


def tonkatsu(k: Kitchen):
    k.plate(22.)
    plate = k.parts[0]
    plate.colors = [k.mix("192735", "54747a", .34+.18*cos(3.72*hypot(x, y))+.15*sin(2*x+y))
                    for x, y, _ in plate.verts]
    start = len(k.parts)
    _cutlet(k)
    _cabbage(k)
    _lemon(k)
    # 整份转向，露出刀口，让菜丝和柠檬分居猪排后侧。
    a = -.43
    for part in k.parts[start:]:
        part.verts = [(x*cos(a)-y*sin(a), y*cos(a)+x*sin(a), z) for x, y, z in part.verts]
