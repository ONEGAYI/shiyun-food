"""洋葱肥牛饭与广式腊味煲仔饭，厘米制。"""
from math import atan2, cos, hypot, pi, sin, sqrt, tau
from random import Random

from flower_sides import _choy
from kitchen import Kitchen
from noodler import _Surface
from rice_bowls import _Mound, _grain, _scallion
from wok_favorites import _land


class _Rice(_Mound):
    # 盖饭只在外侧露出成片的米，中心保留托住浇头的软团。
    sides, rings = 108, 27


def _rice(k, pot=False):
    rng = Random(702 if pot else 701)
    # 盛饭不高过碗沿；抬中央、收低靠壁的饭肩，底足仍接触器底。
    drop = .73 if pot else .53
    with k.place((0., 0., -drop)):
        bed = _Rice(k, rng, 7.08, 1.19 if pot else 1.37, .07, .101,
                    ("efdbbd", "fffdf0"), depth=4.6-drop/.8246)
    rice = k.parts[-1]

    def toast(x, y):
        a = atan2(y, x)
        return pot and hypot(x, y) > 6.53+.24*cos(4*a)+.19*sin(9*a)

    for i, (x, y, z) in enumerate(rice.verts):
        if toast(x, y):
            rice.colors[i] = k.mix("954611", "ffce65", .56+.4*sin(6*x+3*y))
        elif sin(x+2*y)+cos(2*x-y) > .9:
            rice.colors[i] = k.mix(rice.colors[i], "c67528", rng.uniform(.16, .59))

    top = _Surface()
    top.add(rice)
    for i in range(241):
        # 饭粒向煲边渐密，随勺痕卧倒；焦色断续，不做一整圈规整色带。
        t = sqrt(rng.uniform(.33, .981))
        a = i*2.4+rng.uniform(-.1, .1)
        p, _ = bed._site(t, a)
        x, y, _ = p
        axes = bed._grain_axes(t, a, hypot(x, y))
        spin = pi/2 if t > .945 else 1.5*sin(x-y)-axes[2]
        colors = ("9b4710", "fdb74c") if toast(x, y) else bed.colors
        with k.place((x, y, p[2]-drop), rot=axes), k.place(rot=(0, 0, spin+rng.uniform(-.51, .51))):
            _grain(k, rng, colors)
        if toast(x, y):
            k.parts[-1].name = "饭焦"
        top.add(k.parts[-1])
    return top


def _lay(k, top, give, slope, count=1):
    # 肉片能顺着下层斜靠。试几个受限的斜面，选重心最低而不穿透下层的一面。
    pieces = k.parts[-count:]
    points = [p for piece in pieces for p in piece.verts]
    cx, cy = (sum(p[i] for p in points)/len(points) for i in (0, 1))
    probes = [(x-cx, y-cy, top(x, y)-z) for x, y, z in points]
    poses = [(0., 0.)]+[(s*cos(i*pi/4), s*sin(i*pi/4))
                       for s in (.48*slope, slope) for i in range(8)]
    lift, a, b = min((max(h-a*x-b*y for x, y, h in probes), a, b) for a, b in poses)
    for piece in pieces:
        piece.verts = [(x, y, z+lift-give+a*(x-cx)+b*(y-cy)) for x, y, z in piece.verts]
        top.add(piece)


def _finish(k, top, spots):
    for x, y in spots:
        with k.place((x, y, 0.), (0, 0, k.rng.random()*tau), k.rng.uniform(.79, 1.19)):
            _scallion(k, k.rng)
        _land(k, -1, top, .045)


def _beef(k):
    # 顺着卷轴布置一条皱褶薄片。两层表皮反向绕过同一条开弧，端面只封肉厚。
    rng = k.rng
    phase = rng.uniform(0, tau)
    curl = rng.uniform(1.88, 2.59)
    length = rng.uniform(1.43, 2.02)
    width = rng.uniform(.83, 1.14)
    depth = rng.uniform(.28, .385)
    n, m = 12, 13
    points, faces, colors = [], [], {}

    def index(i, j):
        return i*2*(m+1)+j % (2*(m+1))

    for i in range(n+1):
        t = 2*i/n-1
        swell = sin(6*t+phase)
        crinkle = .107*swell+.08*sin(13*t+phase)
        for j in range(2*(m+1)):
            u = 2*min(j, 2*m+1-j)/m-1
            a = pi/2+u*(curl+.12*swell)+.27*sin(4*t+phase)
            r = 1.+crinkle+.124*sin(8*u-5*t+phase)+(.134 if j <= m else -.134)
            x = length*t+.032*sin(6*u+phase)+.023*t*sin(11*u)
            y = width*r*cos(a)+.19*sin(3*t+phase)
            z = depth*r*sin(a)+.139*swell+.056*cos(12*t-2*u)
            p = x, y, z
            shade = .51+.17*cos(phase)+.21*sin(12*t-9*u)+.17*sin(5*u+4*t+phase)
            lean = k.mix("581b08", "c56227", shade+.15*sin(18*t-15*u))
            # 浅脂贴着一侧宽边，另一条细筋在瘦肉中时隐时现。
            edge = abs(u-.19-.074*swell-.088*cos(phase))
            vein = abs(u+.34+.097*cos(5*t+phase))
            fat = k.mix("e68e5a", "fff4cf", .78+.37*sin(7*t+phase-3*u))
            colors[p] = k.mix(lean, fat, max(1.47-9.65*edge, 1.32-9.4*vein))
            points.append(p)
            if i:
                faces.append((index(i-1, j), index(i-1, j+1), index(i, j+1), index(i, j)))
    for j in range(m):
        rim = j, j+1, 2*m-j, 2*m+1-j
        faces.append(tuple(reversed(rim)))
        faces.append(tuple(index(n, s) for s in rim))
    k.mesh("肥牛卷", points, faces, lambda *p: colors[p], rough=.246)


def _onion(k):
    phase = k.rng.uniform(0., tau)
    length = k.rng.uniform(1.48, 1.96)
    curve = k.rng.uniform(.34, .75)

    def shape(u, v):
        a, t = tau*u, 2*v-1
        r = (1-t*t)**.43
        y = .427*r*cos(a)
        return length*t, y+curve*(t*t-.4), .144*r*sin(a)+.16*y+.121*sin(4*t+phase)

    def color(x, y, z):
        t = x/length
        ridge = y-curve*(t*t-.4)
        return k.mix("8b400f", "ffde87", .74+.35*cos(15*ridge)+.35*ridge-.19*t*t)

    k.grid("洋葱瓣", 10, 12, shape, color, rough=.19)


def beef_rice(k: Kitchen):
    k.bowl(17.4, 4.6)
    # 碗外深靛釉留白，沿着碗足向上挑出短笔。
    bowl = k.parts[0]
    for i, (x, y, z) in enumerate(bowl.verts):
        if z >= .56:
            break
        stroke = cos(16*atan2(y, x)+.15*z)
        blue = k.mix("102741", "35718c", .49+.29*stroke+.12*z)
        bowl.colors[i] = k.mix(blue, "fff2d8", max(.31*z+.62*stroke, 4*(z-.26)))
    top = _rice(k)
    rng = k.rng
    # 外圈顺勺铺开；中央几卷换向，露出卷口，也给洋葱留出缝隙。
    slices = [(-4.53, -1.19, 1.28), (-2.53, -3.45, .29), (.51, -3.88, -.38),
              (3.8, -2.12, 1.03), (4.45, .35, 1.47), (3.41, 3.17, -.87),
              (.42, 4.16, .19), (-2.88, 3.53, .79), (-4.21, 1.44, 1.17),
              (-2.05, -.7, 1.22), (.38, -1.32, 1.62), (2.17, .32, 1.11),
              (-1.48, 1.64, -.2), (.29, 1.35, .28), (1.58, -2.37, -.26),
              (-.81, -4.84, .45), (2.31, -4.12, -.31), (-4.23, -3.05, .77),
              (-2.71, .16, 1.55), (2.77, 1.87, -.66), (.13, -.07, -.08)]
    # 隔一片先放底层，避免沿同一方向越垫越高。
    for i in (0, 2, 4, 6, 8, 9, 11, 1, 3, 5, 7, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20):
        if i == 1:
            for x, y, turn in ((4.19, 2.01, 1.62), (-2.71, 2.84, -.59), (.57, 3.74, -.62)):
                with k.place((x, y, 0.), (.23, .05, turn)):
                    _onion(k)
                _lay(k, top, .119, .48)
        x, y, turn = slices[i]
        with k.place((x, y, 0), (rng.uniform(-.31, .34), rng.uniform(-.1, .1), turn)):
            _beef(k)
        _lay(k, top, .219, .46)

    for x, y, turn in ((-3.2, -2.24, .79), (-.98, -3.86, -.03), (2.98, -2.62, 1.14),
                       (-4.94, .78, -1.34), (-1.15, .57, -.85), (1.77, .04, 1.21)):
        with k.place((x, y, 0.), (rng.uniform(-.3, .27), .034, turn)):
            _onion(k)
        _lay(k, top, .124, .54)
    _finish(k, top, [(-.88, -.34), (-.41, .68), (.23, -.93), (.14, .12), (.58, .57),
                     (1.11, .38), (.73, -.41), (-1.54, 1.01), (1.48, -1.67), (-2.07, -1.62)])


def _clay(k):
    # 宽厚卷口下收一道盖槽，煲腹弧度比饭碗直；短耳铸进肩部。
    profile = [(0., -4.21), (4.75, -4.21), (4.87, -4.6), (5.24, -4.6),
               (5.45, -4.24), (6.35, -4.03), (7.31, -3.62), (8.2, -2.73),
               (8.62, -1.66), (8.73, -.64), (8.66, -.22), (8.94, -.03),
               (9.02, .26), (8.99, .51), (8.84, .66), (8.45, .66), (8.34, .56),
               (8.31, .22), (8.11, .14), (8.01, -.79), (7.62, -2.32),
               (6.61, -3.42), (5.41, -3.79316), (0., -3.79316)]

    def glaze(x, y, z):
        mottling = .22*cos(2*x+y)+.15*sin(2*y-x)+.14*sin(9*z)
        tone = k.mix("201c20", "574339", .42+mottling+.08*z)
        return k.mix(tone, "aa6a35", .55*max(0., -z-3.73)+.29*max(0., z))

    k.lathe("釉碗 · 砂煲", profile, glaze, seg=72, rough=.237)
    for sign in (-1, 1):
        k.ell("釉碗 · 短耳", (sign*9.13, 0., -.52), (1.39, 1.81, .49), glaze,
              rot=(0., -.29*sign, 0.), seg=16, rings=8, power=.62, rough=.25)


def _sausage(k):
    # 刀面斜穿肠衣，前后两个切口错开。脂丁嵌在浅凹的红色切面中。
    rng = k.rng
    phase = rng.uniform(0., tau)
    colors = {}
    profile = [(0., -.21), (.92, -.21), (1., -.156), (1., .162), (.95, .217),
               (.86, .21), (.7, .206), (.53, .209), (.37, .204), (.19, .2), (0., .21)]

    def shape(u, v):
        a = tau*u
        i = round(v*(len(profile)-1))
        r, h = profile[i]
        ripple = .031*cos(5*a+phase)+.027*sin(3*a-phase)
        d = r*(1+ripple)
        p = 1.66*d*cos(a)+.63*h, .97*d*sin(a), h+r*ripple
        if i < 5:
            tone = k.mix("5e120a", "bb3a19", .41+.3*cos(7*a+phase)+.65*h)
        elif rng.random() < .218:
            tone = k.mix("f8ab6c", "ffebc2", rng.random())
        else:
            tone = k.mix("911416", "f26032", .49+.43*cos(8*a+19*r+phase)+.17*sin(7*r))
        colors[p] = tone
        return p

    k.grid("斜切腊肠", 21, len(profile)-1, shape, lambda *p: colors[p], rough=.196)


def _pork(k):
    # 腊肉沿皮下分层，白脂带比肥牛厚，皮煲透后泛红棕。
    phase = k.rng.uniform(0, tau)
    colors = {}

    def shape(u, v):
        a, t = tau*u, 2*v-1
        r = (1-t**16)**.22
        y = r*cos(a)
        offset = .105*sin(6*t+phase)
        p = 1.74*t+.19*y, .883*y+offset, .24*r*sin(a)+.119*t*t+.041*cos(7*t+phase)
        grain = .19*cos(12*t-4*y+phase)+.15*sin(7*y+phase)
        fat = k.mix("d96d28", "ffe4ab", .75+grain)
        lean = k.mix("591309", "c3481f", .51+grain)
        band = max(1.69-5.85*abs(y+.54+offset), 1.31-6.*abs(y-.22-offset))
        colors[p] = k.mix(k.mix(lean, fat, band), "82310a", -5.4*(y+.81))
        return p

    k.grid("广式腊肉", 20, 12, shape, lambda *p: colors[p], rough=.211)


def claypot_rice(k: Kitchen):
    _clay(k)
    top = _rice(k, pot=True)
    rng = k.rng
    # 两棵菜心先靠煲沿铺好，腊味搭着菜梗，不把整棵菜架在腊肠上。
    for x, y, turn in ((-5.02, 1.14, 1.086), (-2.62, 1.03, 1.19)):
        with k.place((x, y, 0.), (0., .041, turn), (.906, .91, .86)):
            for side in (0, -1, 1):
                _choy(k, side)
        _lay(k, top, .116, .22, count=3)

    for i in range(5):
        x, y = 4.38-.76*i, 1.88+.66*i
        with k.place((x, y, 0.), (-.34, .11, .81+.047*i), rng.uniform(.93, 1.07)):
            _pork(k)
        _lay(k, top, .121, .23)

    # 外层沿饭肩铺成扇面，内排压住外圈的窄边，留下零星沾汁的饭粒。
    front = [(-4.95, -1.25, .52), (-4.23, -2.37, .76), (-3.37, -3.32, .94),
             (-2.11, -3.86, 1.), (-.82, -4.15, 1.18), (.65, -4.3, 1.39),
             (2.08, -3.91, 1.77), (3.24, -3.24, 1.92), (4.34, -2.04, 2.15)]
    back = [(-3.45, -.19, .95), (-2.02, -.65, .97), (-.76, -.93, 1.04),
            (.56, -1.14, 1.15), (1.76, -.87, 1.25), (3.29, -.63, 1.42)]
    for x, y, turn in front+back:
        with k.place((x, y, 0.), (.23, -.047, turn+rng.uniform(-.12, .12)), rng.uniform(.92, 1.06)):
            _sausage(k)
        _lay(k, top, .125, .36)

    _finish(k, top, [(-.64, -.21), (0., .38), (.72, .11), (1.51, .87), (-1.41, .95),
                     (.54, 1.28), (2.72, -2.59), (-.98, -2.42), (-3.41, -.68), (3.69, 2.17)])
