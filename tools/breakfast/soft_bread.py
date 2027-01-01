"""木盘上的山形吐司、青花碟里的港式菠萝包。单位厘米。"""
from math import atan2, ceil, cos, exp, hypot, pi, sin, sqrt, tau
from random import Random

from kitchen import Kitchen


class _Bread:
    """表皮、露出的面瓤和孔底共边，不在切口上另贴一层。"""

    def __init__(self, seed):
        self.rng = Random(seed)
        self.points, self.faces, self.colors = [], [], {}

    def put(self, p, tint):
        self.colors[p] = tint
        self.points.append(p)
        return len(self.points)-1

    def join(self, a, b, closed=True):
        for i in range(0 if closed else 1, len(a)):
            self.faces.append((a[i-1], a[i], b[i], b[i-1]))

    def finish(self, k, name, rough):
        k.mesh(name, self.points, self.faces, lambda *p: self.colors[p], rough=rough)

    def crumb(self, loop, inward, chance):
        """在面筋之间挖出大小不等的气室，亮边向里收进暖色孔底。"""
        rng = self.rng
        if rng.random() >= chance:
            self.faces.append(loop)
            return
        center = tuple(sum(axis)*.25 for axis in zip(*(self.points[i] for i in loop)))
        size = rng.uniform(.36, .87)
        depth = rng.uniform(.07, .16)*size + .037
        rim = []
        for i in loop:
            scale = size*rng.uniform(.7, 1.05)
            point = tuple(c + (v-c)*scale for c, v in zip(center, self.points[i]))
            rim.append(self.put(point, "fff4ce"))
        self.join(loop, rim)
        tip = self.put(tuple(c + depth*d for c, d in zip(center, inward)),
                       Kitchen.mix("d2a56c", "8a481d", 5*depth-.26))
        self.join(rim, [tip]*4)


def _board(k):
    # 宽木碟收圆四角，浅槽里留足切片错开和端盘时移动的余量。
    profile = [(0., -.58), (.65, -.58), (.68, -.75), (.72, -.75), (.74, -.55),
               (.94, -.46), (.99, -.31), (1., -.12), (1., .17), (.99, .26),
               (.974, .29), (.96, .27), (.944, .19), (.936, .07), (.92, 0.),
               (.77, 0.), (.56, 0.), (.33, 0.), (0., 0.)]

    def point(u, v):
        r, z = profile[round(v*(len(profile)-1))]
        c, s = cos(u*tau), sin(u*tau)
        r /= (c**8+s**8)**.125
        return 10.85*c*r, 7.15*s*r, z

    def grain(x, y, z):
        t = 3.7*y + .43*sin(x*.61 + y) + .56*cos(.34*x)
        light = .36 + .12*sin(t) + .083*cos(1.74*t) + .25*z
        wood = k.mix("522c20", "ad6b41", light)
        return k.mix(wood, "ffc98c", 6*(z-.21))

    k.grid("长碟 · 胡桃木", 72, len(profile)-1, point, grain, rough=.46)


def _toast_piece(k, depth, seed, loaf=False):
    # 按切面建模：X 是横向，Y 是从平底到弧顶的高度，+Z 指向刀口。
    bread = _Bread(seed)
    rng = bread.rng
    nx, ny = 36, 38
    edge = ([(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] +
            [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)])
    phase = rng.uniform(0., tau)

    def outline(i, j, d):
        a, v = 2*i/nx-1, j/ny
        u = a*(1.24-.24*a*a)
        # 模具以上的一圈先略收腰再涨开，面团中段比刀口高。
        w = 3.54 - .19*(1-v)**40 + .05*cos(6*v+phase)
        w += .12*exp(-230*(v-.97)**2) - .084*exp(-310*(v-.867)**2)
        puff = sin(pi*d) * (.34 if loaf else .042)
        x = u*(w+.08*puff+.023*cos(19*v + 6*d + phase))
        top = 6.28 + 2.4*sqrt(1-.98*u*u) + .072*sin(5*u+phase)
        top += puff*(1+.28*sin(3*u+phase)) + .048*sin(14*u + 7*d)
        return x, v*6.5 + v**3*(top-6.5)

    def ring(d, scale, z, crust=True):
        row = []
        for i, j in edge:
            x, h = outline(i, j, d)
            wave = .046*cos(3.2*x-2.1*h+z) + .041*sin(1.9*z+1.6*h+x) + rng.uniform(-.115, .115)
            heat = .37 + wave
            if j == ny:
                heat = .49 + .42*(1-(x/3.9)**2) + wave
            elif j == 0:
                heat = .59 + wave
            else:
                heat += .13*cos(1.3*h+phase) - .36*exp(-12*(h-5.75)**2)
            tint = k.mix("ffd88c", "933406", heat) if crust else "ffe6b5"
            row.append(bread.put((scale*x, 4.2 + (h-4.2)*scale, z), tint))
        return row

    # 切片底面是第二道刀口；留段的背面仍有烤壳。
    last = ring(0., .93, 0., loaf)
    tip = bread.put((0., 4.2, 0.), "bf6825" if loaf else "fff1d4")
    bread.join([tip]*len(last), last)
    steps = 17 if loaf else 5
    profile = [(0., .974, 0.)]
    profile += [(i/steps, 1., .049 + i/steps*(depth-.098)) for i in range(steps+1)]
    profile.append((1., .974, depth))
    for d, scale, z in profile:
        row = ring(d, scale, z)
        bread.join(last, row)
        last = row

    # 白芯的纤维从底部往上拉，近肩处随圆顶略偏；几处较大的气孔打断细纹。
    rim = ring(1., .941, depth, False)
    bread.join(last, rim)
    ids = dict(zip(edge, rim))
    for j in range(1, ny):
        for i in range(1, nx):
            u = i + rng.uniform(-.2, .2) + .23*sin(j*.33+i*.21)
            v = j + rng.uniform(-.2, .2) + .2*sin(i*.19+j*.38)
            x, h = outline(u, v, 1.)
            strand = sin(16*x + 1.5*cos(1.42*h)+.27*h)
            fleck = rng.random()
            tint = k.mix("fff7e2", "e6c78e", .25 + .15*strand + .38*fleck**3)
            p = (.941*x, 4.2 + .941*(h-4.2), depth-.032*fleck**2)
            ids[i, j] = bread.put(p, tint)
    for j in range(ny):
        for i in range(nx):
            loop = [ids[i, j], ids[i+1, j], ids[i+1, j+1], ids[i, j+1]]
            bread.crumb(loop, (0., 0., -1.), .15)
    bread.finish(k, "山形吐司 · 留段" if loaf else "山形吐司 · 切片", .59)


def toast(k):
    _board(k)
    # 窗光从左后方进来，直立的刀口朝左前；切片再向前错开一指。
    with k.place((6.35, 3.24, 0.), (pi/2, 0., -.64)):
        _toast_piece(k, 5.7, 325, loaf=True)
    for x, y, z, angle, thickness, seed in (
            (-4.19, .68, 0., .095, 1.33, 839), (-4.9, -.94, 1.33, -.23, 1.46, 416)):
        with k.place((x, y, z), (0., 0., angle)), k.place((0., -4.35, 0.)):
            _toast_piece(k, thickness, seed)


def _scales(rng, half):
    """面坯膨起时，酥皮在相邻鼓点之间裂开。用垂直平分线裁出各块。"""
    edge = [(cos(i*tau/72), sin(i*tau/72)) for i in range(37 if half else 72)]
    seeds = []
    while len(seeds) < (30 if half else 56):
        x = rng.uniform(-1., 1.)
        y = rng.uniform(0. if half else -1., 1.)
        if hypot(x, y) < .98 and all(hypot(x-u, y-v) > .109 for u, v in seeds):
            seeds.append((x, y))
    # 裁切会在两条裂纹之间留下极短的边。先把相邻交点焊到同一位置，
    # 避免向内翻酥边时相穿，也给手机量化后的顶点留足距离。
    joints = [(-1., 0.), (1., 0.)]
    for x, y in seeds:
        cell = edge
        for u, v in seeds:
            if (x, y) == (u, v):
                continue
            mid = (u*u + v*v - x*x - y*y)*.5
            sides = [a*(u-x) + b*(v-y) - mid for a, b in cell]
            clipped = []
            for i, d in enumerate(sides):
                if (d > 0) != (sides[i-1] > 0):
                    t = sides[i-1]/(sides[i-1]-d)
                    clipped.append(tuple(a + t*(b-a) for a, b in zip(cell[i-1], cell[i])))
                if d <= 0:
                    clipped.append(cell[i])
            cell = clipped
        corners = []
        for a, b in cell:
            for u, v in joints:
                if hypot(a-u, b-v) < .012:
                    corners.append((u, v))
                    break
            else:
                joints.append((a, b))
                corners.append((a, b))
        yield list(dict.fromkeys(corners))


def _crackle(bread, half):
    """把分叉的裂纹包上弧顶。相邻两块只共享沟底，各自向上翻出酥边。"""
    rng = bread.rng
    seams, boundary = {}, set()

    def dome(u, v, lift):
        # 切线和外缘不偏移，内侧裂纹有自然的弯折。
        w = min(1., 6*(1-hypot(u, v)), 9*v if half else 1.)
        x = u+.012*w*sin(21*v+9*u)
        y = v+.011*w*cos(18*x-8*v)
        a = hypot(x, y)*1.37
        theta = atan2(y, x)
        radius = (4.38+lift)*sin(a)/sin(1.37)
        rim = .12*cos(5*theta)+.11*sin(11*theta)+.054*sin(25*theta)
        z = 1.5 + 3.61*(cos(a)-cos(1.37)) + lift*cos(a)
        z += rim*(a/1.37)**5 + .04*sin(8*x+6*y)
        return radius*cos(theta), radius*sin(theta), z

    def butter(heat):
        egg = Kitchen.mix("ffe89b", "ffb22a", heat*1.32)
        return Kitchen.mix(egg, "aa3d09", (heat-.49)*1.23)

    def bridge(x, y):
        # 有些细缝只裂到一半，金黄酥皮仍跨过沟底；其他地方露出浅色断边。
        return max(0., min(1., sin(7*x+5*y)+.8*cos(13*x-6*y)-.35))

    for cell in _scales(rng, half):
        cx, cy = (sum(axis)/len(cell) for axis in zip(*cell))
        edge, last = [], []
        for i, (x, y) in enumerate(cell):
            u, v = cell[i-1]
            count = ceil(hypot(x-u, y-v)*18)
            for j in range(count):
                p = (round(u + (x-u)*j/count, 7), round(v + (y-v)*j/count, 7))
                if p not in seams:
                    join = bridge(*p)
                    lift = .115 if half and p[1] == 0 and j else .175*join
                    tint = butter(rng.uniform(.04, .27) + .51*join)
                    seams[p] = bread.put(dome(*p, lift), tint)
                edge.append(p)
                last.append(seams[p])
        for a, b in zip(last[-1:]+last[:-1], last):
            if (b, a) in boundary:
                boundary.remove((b, a))
            else:
                boundary.add((a, b))

        # 从浅色糖酥断边往里走，鼓起的蛋液表皮烤成琥珀色。
        puff = rng.uniform(.20, .37)
        brown = rng.uniform(.57, .99) + .086*cos(7*cx+cy)
        for scale, rise, heat in ((.09, .48, .23), (.21, .86, .6), (.46, 1., .91), (.74, 1.07, 1.)):
            row = []
            for x, y in edge:
                t = scale*(1+.053*sin(23*x-16*y))
                u, v = x+t*(cx-x), y+t*(cy-y)
                join = bridge(u, v)
                lift = puff*rise*(1+.14*cos(41*u+35*v)) + .175*join*(1-rise)
                color = heat*brown + .5*join*(1-heat) + rng.uniform(-.19, .19)
                row.append(bread.put(dome(u, v, lift), butter(color)))
            bread.join(last, row)
            last = row
        tip = bread.put(dome(cx, cy, puff*1.08), butter(brown))
        bread.join(last, [tip]*len(last))

    # 外圈接面包腰；半包还要保留沿直径切断的那条边。
    outer = {a for a, b in boundary}
    arc, cut = [], []
    for (x, y), idx in seams.items():
        if idx not in outer:
            continue
        if half and y == 0.:
            cut.append((-x, idx))
            if abs(x) < 1.:
                continue
        arc.append((atan2(abs(y) if half else y, x), idx))
    return [i for t, i in sorted(arc)], [i for x, i in sorted(cut)]


def _open_bun(bread, loop):
    """切口从外向内：薄酥层、松软的白芯，底边只留一道烤色。"""
    rng = bread.rng
    last = loop
    for depth in [.051, .106, *(.15+.056*j for j in range(15))]:
        row = []
        for i in loop:
            x, _, z = bread.points[i]
            t = depth + rng.uniform(-.011, .011)
            tint = Kitchen.mix("fff9e7", "e8c88f", rng.random()**2*.83)
            if depth < .12 and z > 1.1:
                tint = Kitchen.mix("ffe8a9", "f7aa41", rng.uniform(.12, .65))
            dent = rng.uniform(0., .033)
            row.append(bread.put((x*(1-t), dent, z+(1.8-z)*t), tint))
        for i in range(len(loop)):
            chance = .18 if .12 < depth < .74 else 0.
            bread.crumb([last[i-1], last[i], row[i], row[i-1]], (0., 1., 0.), chance)
        last = row
    tip = bread.put((0., .008, 1.8), "fff3d2")
    bread.join(last, [tip]*len(loop))


def _bun(k, half):
    bread = _Bread(781 if half else 379)
    arc, cut = _crackle(bread, half)
    rows = []
    for scale, height, color in ((.745, 0., "b65a19"), (.836, .02, "cc7022"),
                                 (.904, .081, "f0aa52"), (.96, .226, "fdd187"),
                                 (.992, .46, "ffe7b5"), (1., .73, "ffdda2"),
                                 (.994, .89, "efae59"), (.998, .962, "db8426")):
        row = []
        for idx in arc:
            x, y, z = bread.points[idx]
            warm = .17*sin(2.3*x+4.6*y) + bread.rng.uniform(-.07, .13)
            p = (scale*x, scale*y, height*z)
            row.append(bread.put(p, k.mix(color, "d6882a", warm)))
        rows.append(row)
    rows.append(arc)
    for a, b in zip(rows, rows[1:]):
        bread.join(a, b, closed=not half)

    bottom = rows[0]
    if half:
        ends = [bread.points[i][0] for i in (bottom[-1], bottom[0])]
        base = [bread.put((ends[0]+(ends[1]-ends[0])*i/32, 0., 0.), "c16c2a")
                for i in range(1, 32)]
        loop = base + [r[0] for r in rows] + cut[1:-1] + [r[-1] for r in reversed(rows)]
        _open_bun(bread, loop)
        bottom = bottom + base
    center = bread.put((0., 1.3 if half else 0., 0.), "b85d20")
    bread.join([center]*len(bottom), bottom)
    bread.finish(k, "菠萝包 · 半包" if half else "菠萝包 · 整包", .43)


def pineapple_bun(k):
    k.plate(23.2)
    with k.place((-4.45, 1., 0.)):
        _bun(k, False)
    with k.place((4.18, -2.4, 0.), (0., 0., -.585)):
        _bun(k, True)
