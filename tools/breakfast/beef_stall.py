"""凉菜摊的两盘牛肉。白瓷盘心为 z=0，前沿朝 -Y，单位厘米。"""
from heapq import heapify, heappop, heappush
from math import cos, exp, hypot, pi, sin, sqrt, tau

from bistro import _porcelain
from glazed_meats import _loft
from noodler import _Surface, _scallion
from wok_favorites import _land, _peanut


def _drape(top, points, triangles, slope):
    """切片保留自身的褶皱，越过下方的刀口后向盘底垂落，沿网格限制陡折。"""
    lift = [max(0., top(x, y))-z for x, y, z in points]
    links = [dict() for _ in points]
    for a, b, c in triangles:
        for i, j in ((a, b), (b, c), (c, a)):
            if j in links[i]:
                continue
            x, y, z = points[i]
            u, v, w = points[j]
            distance = hypot(x-u, y-v)
            links[i][j] = links[j][i] = slope*distance
            # 细棱能抵住圆角的一边，只有一个中点会漏掉这种支撑。
            for t in (1/3, .5, 2/3):
                level = top(x+t*(u-x), y+t*(v-y))
                if level > (1-t)*(z+lift[i])+t*(w+lift[j]):
                    # 只托起较低的那端，不能把高度差累加到已贴合的高端。
                    lift[i] = max(lift[i], level-z)
                    lift[j] = max(lift[j], level-w)

    queue = [(-h, i) for i, h in enumerate(lift)]
    heapify(queue)
    while queue:
        h, i = heappop(queue)
        if -h < lift[i]:
            continue
        for j, fall in links[i].items():
            if lift[j] < -h-fall:
                lift[j] = -h-fall
                heappush(queue, (-lift[j], j))
    for _ in range(2):
        lift = [max(h, .35*h+.65*sum(lift[j] for j in adj)/len(adj))
                for h, adj in zip(lift, links)]
    # 宽的底面三角形还可能跨过一条窄棱，只补足重心处的落差。
    for face in triangles:
        x, y, z = (sum(points[i][d] for i in face)/3 for d in range(3))
        gap = top(x, y)-z-sum(lift[i] for i in face)/3
        if gap > .005:
            for i in face:
                lift[i] += gap
    return [(x, y, z+h) for (x, y, z), h in zip(points, lift)]


def _serve(k, top, name, verts, faces, colors, rough):
    shades = dict(zip(verts, colors))
    part = k.mesh(name, verts, faces, lambda *p: shades[p], rough)
    top.add(part)


def _slice(k, top, cx, cy, angle, length, width, phase, spicy):
    # 牛腱的相邻刀口沿用同一束肌肉。拌片另取不规则、末端卷曲的卤肉。
    nx, ny = (13, 9) if spicy else (21, 15)
    rand = k.rng.uniform
    thickness = rand(.31, .395) if spicy else rand(.275, .328)
    points, cuts, skins, heights = [], [], [], []
    for j in range(ny):
        v = 2*j/(ny-1)-1
        for i in range(nx):
            u = 2*i/(nx-1)-1
            rim = max(abs(u), abs(v))
            speck = rand(-1, 1)
            wobble = 1+.024*speck*max(0., 1-2*abs(u*v))
            x, y = u*sqrt(1-.46*v*v)*wobble, v*sqrt(1-.45*u*u)*wobble
            x += .037*sin(5*y+phase)+.017*sin(11*y)
            if spicy:
                x += .095*sin(4*y+phase)
            rib = .16*sin(3.7*x+phase)+.046*sin(8*x+.7*phase)
            y += rib*(1-.72*y*y)+.05*y*sin(7*x+phase)
            strand = .27*sin(16*u-9*v+phase)+.17*cos(38*v+3*x)+.29*speck
            if spicy:
                y += .097*cos(4*x+phase)
                h = .17*sin(4.4*u+phase-v)+.13*cos(5.8*v+phase+2*u)+.21*rim**4
                fat = max(0., 1.-4*abs(v+.27*u-.14), 1.2-5*abs(v+.8+.12*sin(7*u)))
                lean = k.mix("641006", "de5018", .46+.21*cos(phase)+strand)
                color = k.mix(lean, "ffb659", fat)
                skin = k.mix("511202", "c93908", .43+strand+.21*sin(3*phase))
            else:
                # 浅褐的主筋从肉束之间穿过，末端分叉；外围单独留深酱色薄皮。
                h = .038*sin(4*x+phase)+.025*cos(6*y-2*u)+.014*speck
                seam = v+.51+.19*u-.16*sin(2.6*u+2*phase)-.12*cos(4*phase)
                branch = u-.26-.35*cos(4*phase)+.19*sin(5*v+phase)+.38*v
                band = exp(-(seam/(.118+.028*cos(6*u+phase)))**2)
                band += .64*exp(-148*branch**2)*min(1., 1.3-v)
                band += .8*exp(-105*(u+.46-.24*sin(4*v))**2)*max(0., .48+v)
                shadow = exp(-115*(seam-.16)**2)+.68*exp(-86*(branch+.19)**2)
                flesh = k.mix("552a1d", "ca8768", .52+.13*sin(phase)+.76*strand)
                jelly = k.mix(flesh, "502314", .76*shadow)
                color = k.mix(jelly, "efc59e", band*(1.02+.12*cos(7*u+phase)))
                skin = k.mix("411607", "8f441c", .39+strand+.21*sin(5*v+phase))
            x, y = x*length/2, y*width/2
            points.append((cx+x*cos(angle)-y*sin(angle), cy+x*sin(angle)+y*cos(angle), h))
            heights.append(thickness*(1+.071*speck+.055*sin(4*v+phase)))
            cuts.append(k.mix(color, skin, (rim-.86)*6.1))
            skins.append(skin)

    tiles = []
    for j in range(ny-1):
        for i in range(nx-1):
            a = j*nx+i
            # 对角线向心收，避免把不规则切片的圆角反折。
            if (2*i+2-nx)*(2*j+2-ny) < 0:
                tiles.extend(((a, a+1, a+nx), (a+1, a+nx+1, a+nx)))
            else:
                tiles.extend(((a, a+1, a+nx+1), (a, a+nx+1, a+nx)))
    base = _drape(top, points, tiles, .69 if spicy else .62)
    n = len(base)
    verts = base+[(x, y, z+t) for (x, y, z), t in zip(base, heights)]
    colors = skins+cuts
    faces = [(c, b, a) for a, b, c in tiles]+[(a+n, b+n, c+n) for a, b, c in tiles]
    outline = [*range(nx), *range(2*nx-1, n, nx), *range(n-2, n-nx-1, -1),
               *range(n-2*nx, 0, -nx)]
    # 下沿沿支撑边竖起，不能越过已经落稳的底面。上沿往内收圆角。
    last = outline
    for t in (.18, .83, 1.):
        ring = []
        for i in outline:
            x, y, z = base[i]
            if t == 1.:
                ring.append(n+i)
                verts[n+i] = (x+.013*(cx-x), y+.013*(cy-y), z+heights[i])
            else:
                ring.append(len(verts))
                verts.append((x, y, z+heights[i]*t))
                colors.append(k.mix(skins[i], "df7e36", .21*t))
        faces.extend((last[i-1], last[i], ring[i], ring[i-1]) for i in range(len(ring)))
        last = ring
    _serve(k, top, "带筋卤片" if spicy else "牛腱片", verts, faces, colors, .19 if spicy else .31)


def _tripe(k, top, cx, cy, angle, phase):
    """蜂窝共用棱顶，格底向下收，边缘保留切断的波浪轮廓。"""
    nodes, points, cells, tiles, boundary = {}, [], [], [], set()
    rand = k.rng.uniform

    def vertex(i, j):
        if (i, j) not in nodes:
            u = (i-9.5)/10.5
            v = (j-7.5)/9.5
            x = 2.36*u+.13*sin(3*v+phase)+rand(-.035, .035)
            y = 1.11*v*(1-.24*u*u+.14*sin(6*u+phase))+.23*sin(4*u+phase)+rand(-.021, .021)
            z = .31*sin(4*u+phase)+.37*v*v+.17*sin(3*v+2*u)
            nodes[i, j] = len(points)
            points.append((cx+x*cos(angle)-y*sin(angle), cy+x*sin(angle)+y*cos(angle), z))
        return nodes[i, j]

    for j in range(6):
        for i in range(10):
            x, y = 2*i+j%2, 3*j
            center = vertex(x, y)
            ring = [vertex(x+a, y+b) for a, b in ((0, -2), (1, -1), (1, 1),
                                                   (0, 2), (-1, 1), (-1, -1))]
            cells.append((center, ring))
            for a, b in zip(ring, ring[1:]+ring[:1]):
                tiles.append((center, a, b))
                if (b, a) in boundary:
                    boundary.remove((b, a))
                else:
                    boundary.add((a, b))

    base = _drape(top, points, tiles, .76)
    verts, colors = list(base), ["963408"]*len(base)
    faces = [(c, b, a) for a, b, c in tiles]
    centers = {center for center, _ in cells}
    for i, (x, y, z) in enumerate(base):
        if i in centers:
            verts.append((x, y, z+.17))
            colors.append(k.mix("9d2705", "e37720", rand(.12, .92)))
        else:
            verts.append((x, y, z+rand(.295, .392)))
            colors.append(k.mix("ed872b", "ffe19b", rand(.14, .92)))
    n = len(base)
    for center, ring in cells:
        inside = []
        for i in ring:
            scale = rand(.59, .76)
            x, y, z = (s+scale*(t-s) for s, t in zip(base[center], base[i]))
            inside.append(len(verts))
            verts.append((x, y, z+.20))
            colors.append(k.mix("ad3006", "ed7714", rand(.19, .94)))
        for i in range(6):
            faces.append((n+center, inside[i-1], inside[i]))
            faces.append((inside[i], inside[i-1], n+ring[i-1], n+ring[i]))
    faces.extend((a, b, b+n, a+n) for a, b in sorted(boundary))
    _serve(k, top, "金钱肚", verts, faces, colors, .205)


def _oil(k):
    _porcelain(k, "青釉 · 肺片盘", [
        (0, -.52), (3.93, -.52), (4.08, -.95), (4.18, -1.04), (4.63, -1.04),
        (4.76, -.55), (6.61, -.39), (7.73, -.31), (8.08, -.17), (8.47, .25),
        (8.87, .97), (9.36, 1.32), (10.15, 1.48), (10.25, 1.57),
        (10.15, 1.69), (9.86, 1.71), (9.14, 1.59), (8.65, 1.40),
        (8.42, 1.15), (8.15, .61), (7.98, .29), (7.78, .068),
        (7.51, 0.), (6.0, 0.), (4., 0.), (2., 0.), (0., 0.)])

    def surface(u, v):
        r = 8.15*(1-v**1.32)
        x, y = r*cos(tau*u), r*sin(tau*u)
        return x, y, .55+.06*exp(9*(r-8.15))+.019*sin(2*x+3*y)*sin(4*y)

    def glaze(x, y, z):
        edge = (hypot(x, y)/8.15)**9
        swirl = .16*sin(x+2*y)+.14*cos(4*y-x)+k.rng.uniform(-.17, .17)
        red = k.mix("790900", "fa3804", .48+swirl+.38*edge)
        return k.mix(red, "ffa729", edge*(.58+swirl))

    return k.grid("酱汁底 · 红油", 88, 16, surface, glaze, rough=.12)


def _celery(k, length):
    # 西芹劈细、斜切；槽内浅黄绿，外侧纵棱留深色。
    section = ((-.23, .08), (-.22, -.047), (-.14, -.136), (0, -.157), (.137, -.12),
               (.229, -.047), (.24, .12), (.144, .11), (.064, .051), (-.10, .032))

    def stem(a, t):
        y, z = section[round(len(section)*a/tau)]
        scale = 0. if abs(t) > .5 else 1.
        x = length*t+.32*y*scale
        edge = .26*abs(t)+.24*abs(y*4)+.86*z
        color = k.mix("59a021", "e6ef91", .32+edge+.19*cos(23*y))
        return (x, y*scale, z*scale+.073*x*x), color

    _loft(k, "芹菜段", len(section), (-.506, -.5, 0., .5, .506), stem, .31)


def _on_ribs(part, top, drift=0.):
    # 花生能沿着坡面滚到较低处。把底面中心也算作支点，避免蜂窝的高棱穿过配料。
    samples = list(part.verts)
    for face in part.faces:
        samples.append(tuple(sum(part.verts[i][d] for i in face)/3 for d in range(3)))
    steps = [(0., 0.)]
    if drift:
        steps += [(drift, 0.), (-drift, 0.), (0., drift), (0., -drift)]
    h, dx, dy = min((max(top(x+a, y+b)-z for x, y, z in samples), a, b) for a, b in steps)
    part.verts = [(x+dx, y+dy, z+h-.012) for x, y, z in part.verts]
    top.add(part)


def fuqi_feipian(k):
    oil = _oil(k)
    top = _Surface()
    rand = k.rng.uniform
    # 先垫浸油的薄片，逐层往中心收。最外层让几片金钱肚沿肉堆向前搭。
    for x, y, angle in (
            (-2.22, 3.08, .38), (2.31, 2.81, -.65), (-3.47, .15, 1.50),
            (3.60, -.17, 1.67), (-2.39, -2.63, -.78), (2.22, -2.82, .46),
            (.07, .28, -.65), (.15, -1.13, .23), (-.66, 1.21, 1.12),
            (2.88, 1.12, -.42), (-2.76, .26, .34), (-.14, -3.33, 1.30),
            (-.37, 2.76, .21), (1.29, -.30, .89), (-1.96, -.27, 1.79),
            (3.18, -1.09, .29), (-3.46, -1.67, .86), (.12, .31, -.41),
            (-1.47, -3.91, .39)):
        _slice(k, top, x, y, angle, rand(4.85, 5.94), rand(3.21, 4.22), rand(0, tau), True)
    for group in ((3.02, 1.72, -.43, .27), (-3.87, -2.08, -.69, .8),
                  (2.61, -3.26, 1.11, -1.33)):
        _tripe(k, top, *group)
    _slice(k, top, -.32, -.97, 1.18, 5.94, 3.41, .28, True)
    top.add(oil)
    for x, y, a in ((-2.2, .26, .84), (-1.16, 1.22, -.43), (1.06, .67, .38),
                    (.21, 1.32, .58), (-.72, -.34, .32), (.69, -.94, -.65),
                    (2.11, .05, 1.96), (-4.15, 1.04, -.82), (3.50, -1.34, .62),
                    (-1.25, -2.75, 1.18), (.66, 2.87, -.33)):
        with k.place((x, y, 0), (rand(-.56, .56), rand(-.26, .26), a)):
            _celery(k, rand(1.35, 2.12))
        _on_ribs(k.parts[-1], top)
    for i in range(17):
        a, r = rand(0, tau), rand(.31, 2.55) if i < 12 else rand(2.73, 4.41)
        with k.place((r*cos(a), .42+r*sin(a), 0.), (rand(-.68, .68), .18, rand(0, tau)),
                     (rand(.58, .94), rand(.52, .79), .58)):
            _peanut(k)
        _on_ribs(k.parts[-1], top, .37)
    for i in range(183):
        a, r = rand(0, tau), 7.7*sqrt(k.rng.random())
        x, y = r*cos(a), r*sin(a)
        sesame = i % 3 == 0
        color = "ffe598" if sesame else k.rng.choice(("7f1304", "bb2703", "521105", "f37d0f"))
        size = rand(.11, .163) if sesame else rand(.067, .139)
        at_oil = top(x, y) < .63
        name = "红油花 · 辣子芝麻" if at_oil else "芝麻" if sesame else "油辣子"
        k.ell(name, (x, y, 0.), (size, .59*size, .37*size), color, 5, 3,
              rot=(0, .16, rand(0, tau)), rough=.22, power=1. if sesame else .47)
        _land(k, -1, top, .022)


def _dip(k):
    k.lathe("釉碗 · 蘸碟", [
        (0., .13), (1.43, .13), (1.51, 0.), (1.68, 0.), (1.77, .17), (2.09, .49),
        (2.38, 1.21), (2.526, 1.77), (2.535, 1.8), (2.565, 1.92), (2.58, 1.97),
        (2.55, 2.07), (2.45, 2.1), (2.37, 2.03), (2.32, 1.69), (2.03, .84),
        (1.65, .47), (1.29, .38), (0., .38)],
        lambda x, y, z: "234971" if 1.79 < z < 1.93 else "faf9f1", 56, rough=.23)
    k.lathe("豉油 · 蒜醋汁", [(2.32, 1.69), (2.19, 1.64), (1.74, 1.63), (0., 1.63)],
            lambda x, y, z: k.mix("2e0c06", "ae4619", (hypot(x, y)/2.32)**6), 56, rough=.145)
    for x, y, size, red in ((.33, .41, .4, True), (-.56, -.3, .35, True),
                            (-1.02, .68, .26, False), (.73, -.49, .24, False)):
        part = _scallion(k, k.rng, x, y, 1.64, size, .25, red)
        part.name = "豉油 · 椒圈" if red else "豉油 · 葱花"
    for _ in range(14):
        a, r = k.rng.uniform(0, tau), k.rng.uniform(1.36, 1.87)
        k.ell("豉油 · 蒜末", (r*cos(a), r*sin(a), 1.64), (.14, .107, .075),
              "eabf70", 6, 3, rot=(.31, 0, a), power=.54)


def _coriander(k, top):
    # 小叶从收口处同一点铺开，叶中脉比两侧浅。
    cx, cy = -.31, -1.75
    for a, length, width in ((.43, 2.21, .77), (1.57, 2.73, .92),
                             (2.75, 2.23, .76), (3.97, 1.72, .60)):
        def leaf(u, v):
            edge = 2*u-1
            lobe = .90-.29*sin(6*pi*v)+.14*sin(13*pi*v)
            stem = length*v
            cross = min(.59*stem, width*lobe*sin(pi*v)**.67)*edge
            x = cx+stem*cos(a)+cross*sin(a)
            y = cy+stem*sin(a)-cross*cos(a)
            return x, y, .18*abs(cross)+.13*sin(pi*v)+.05*v*sin(4*v+a)

        part = k.grid("香菜叶", 6, 20, leaf, lambda x, y, z: k.mix(
            "1f6120", "a0d53b", .32+.39*exp(-49*((x-cx)*sin(a)-(y-cy)*cos(a))**2)
            +.19*cos(9*x+4*y)+.19*sin(8*y-x)), wrap_u=False, rough=.37)
        part.verts = _drape(top, part.verts, part.faces, .22)
        top.add(part)


def spiced_beef(k):
    # 靛青线是瓷釉的一部分，落在同一圈盘沿上。
    def glaze(x, y, z):
        r = hypot(x, y)
        if z > .60 and 10.55 < r < 10.75:
            return "204374"
        if z > .60 and 10.36 < r < 10.44:
            return "6b91ac"
        return k.mix("c7d4de", "fffef8", .73+.12*cos(2.6*r)+.12*sin(.91*x+.58*y))

    k.lathe("青釉 · 牛肉盘", [
        (0, -.56), (4.73, -.56), (4.86, -1.08), (5.02, -1.13), (5.46, -1.13),
        (5.65, -.56), (7.3, -.43), (9.45, -.31), (10.11, -.05), (10.76, .43),
        (10.98, .70), (10.97, .81), (10.88, .87), (10.77, .86), (10.72, .85),
        (10.59, .771), (10.53, .731), (10.46, .68), (10.42, .653), (10.38, .627),
        (10.31, .58), (9.89, .19), (9.47, 0.), (8., 0.), (6., 0.), (4., 0.),
        (2., 0.), (0., 0.)], glaze, 88, rough=.22)
    with k.place((5.66, 3.57, 0.)):
        _dip(k)
    top = _Surface()
    rand = k.rng.uniform
    for i, a in enumerate((1.61, 1.86, 2.18, 2.51, 2.70, 3.01, 3.37, 3.61,
                           3.95, 4.18, 4.50, 4.80, 5.04, 5.30, 5.62, 5.84)):
        tilt = .17*sin(1.17*i)+rand(-.096, .12)
        r = 4.80+.21*sin(1.4*i)+rand(-.205, .205)
        _slice(k, top, r*cos(a), r*sin(a), a+tilt,
               7.34+.42*sin(.68*i), 4.92+.34*cos(.72*i), .36+.12*i, False)
    _coriander(k, top)
