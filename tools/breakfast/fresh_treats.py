"""早餐的牛奶、挂橙片的鲜榨果汁与港式杨枝甘露。厘米制，前两杯放在碟心。"""
from math import atan2, copysign, cos, exp, hypot, pi, sin, tau
from random import Random

from kitchen import Kitchen


def _glass(k, name, height, foot, lip, line):
    # TR01 是不透明表面。沿厚玻璃的底、侧和薄唇分别取折射色，水线与内壁共用一圈点。
    milk_glass = name == "牛奶"

    def contents(x, y, z):
        edge = (hypot(x, y)/lip)**6
        if milk_glass:
            return k.mix("e4e4d6", "fffef6", .81-.34*edge+.11*sin(.9*x+1.4*y))
        flecks = .078*sin(15*x-3*y)*cos(11*y+z)+.064*cos(5*x+6*y)
        return k.mix("ff7501", "ffe34a", .63+.21*edge+.09*sin(x+2*y)+flecks)

    def refraction(x, y, z):
        a = atan2(x, -y)-.11
        edge = sin(a)**8
        streak = .79*exp(-((a+.69)/.093)**2)+.61*exp(-((a-.95)/.057)**2)
        streak += .24*exp(-((a+.98)/.07)**2)+.22*exp(-((a-.76)/.122)**2)
        # 口沿内外明暗对调，杯底透出碟的青色。
        glint = .19*sin(9*a+.6*z)+.1*cos(14*a-z)+.1*cos(19*a)
        clear = k.mix("68939d", "f6ffff", .67+glint+.32*edge+streak+.19*sin(20*z))
        if z <= .62 or z > line+.07:
            return clear
        foot_light = exp(-((z-1.07)/.47)**2)
        if milk_glass:
            wash = .96+.10*sin(2*a+.7)+.05*z/height+.08*glint-.8*edge
            wash -= (.16+.16*cos(12*a))*foot_light
            body = k.mix("93bac3", "fffef5", wash)
        else:
            ripple = .04*cos(17*a+z)+.05*sin(9*a-2*z)
            wash = .56+.13*cos(3*a+1.2)+.22*z/height+.23*edge+ripple+.22*foot_light
            body = k.mix("ff7000", "ffdb28", wash)
        return k.mix(body, "f5ffff", streak*(.7+.25*cos(z*.62))+.38*edge)

    def radius(z):
        return foot+(lip-foot)*(z-.64)/(height-.64)

    base = [(0, .10), (foot-.51, .1), (foot-.31, 0), (foot-.12, 0),
            (foot-.052, .034), (foot-.008, .123), (foot, .27), (foot, .50), (foot, .62)]
    rings = [.68, .84, 1.08, 1.36, 1.82, 2.52, 3.6, 4.9, 6.21, 7.38,
             line-.38, line-.07, line+.045, line+.085, height-.22, height-.09]
    wall = [(radius(z), z) for z in rings]
    rim = [(lip-.025, height-.024), (lip-.08, height), (lip-.135, height-.012),
           (lip-.18, height-.06), (lip-.19, height-.195)]
    well = [(0, .73), (foot-.51, .73), (foot-.31, .77), (foot-.22, .91),
            (radius(line)-.19, line+.05)]
    profile = base+wall+rim+well[::-1]

    def glass(u, v):
        i = round(v*(len(profile)-1))
        r, z = profile[i]
        a = tau*u
        # 杯底切出渐隐的竖棱，玻璃口沿与挂液线保留正圆。
        if 5 <= i < len(base)+len(wall):
            flute = (.5+.5*cos(16*a))**2
            r += (.16 if milk_glass else .10)*flute*min(1., z*3)*max(0., 1.-(z/line)**.82)
        return r*cos(a), r*sin(a), z

    k.grid(name+" · 玻璃杯", 112, len(profile)-1, glass, refraction, rough=.09)
    width = well[-1][0]
    flat = [(width-.062, line+.014)] + [((width-.12)*(1-i/14), line) for i in range(15)]
    body = [(max(r-.01, 0.), z+.01) for r, z in well[:-1]]
    k.lathe(name+" · 液体", body+well[-1:]+flat, contents, seg=112, rough=.16)
    return width


def _froth(k, name, line, width, rng):
    # 成簇的破泡，薄亮边下陷成低洼泡心，中央留出干净的液面。
    occupied = []
    dark = "bbcac0" if name == "牛奶" else "e17c14"
    for mid, spread, n in ((-1.06, .33, 65), (1.71, .28, 43), (2.93, .17, 26), (.19, .15, 15)):
        for _ in range(n):
            a = rng.gauss(mid, spread)
            d = width-rng.uniform(.21, .57)
            x, y = d*cos(a), d*sin(a)
            r = .042+.094*rng.random()**2
            if any(hypot(x-u, y-v) < r+s for u, v, s in occupied):
                continue
            occupied.append((x, y, r))

            def rim(x, y, z):
                return k.mix(dark, "fffdeb", .07+2.1*z+.35*(y-x))

            with k.place((x, y, line), scale=r):
                k.lathe(name+" · 细泡", [(1., -.06), (.89, .19), (.62, .39), (0, .09)],
                        rim, seg=9, rough=.145)


def milk(k: Kitchen):
    k.plate(16.5)
    width = _glass(k, "牛奶", 9.28, 3.29, 4.06, 8.49)
    _froth(k, "牛奶", 8.49, width, Random(210))


def _orange(k):
    # 切一刀到白芯，去掉向下的一小角，让两端一内一外骑在杯口。
    lo, hi = -.98, pi+.93
    profile = [(0, -.29), (2.42, -.29), (2.62, -.29), (2.74, -.295), (2.80, -.3),
               (2.92, -.31), (2.98, -.27), (3., -.15), (3., .15), (2.97, .27),
               (2.91, .31), (2.78, .30), (2.74, .292), (2.65, .292), (2.43, .292), (0, .292)]

    def point(a, r, z):
        r *= 1+.009*sin(5*a)+.007*cos(9*a)
        return r*cos(a), r*sin(a), z

    def rind(x, y, z):
        r = hypot(x, y)
        if r < 2.8:
            return k.mix("ffdc80", "fffad4", .84+.12*cos(12*x-4*y))
        freckle = .24*cos(32*x+18*y+11*z)+.15*sin(17*x-15*z)
        return k.mix("ee5500", "ffad05", .52+freckle+.16*sin(3*y))

    n, m = 72, len(profile)
    verts = [point(lo+(hi-lo)*i/n, r, z) for i in range(n+1) for r, z in profile]
    faces = []
    for i in range(n):
        for j in range(m-1):
            b = i*m+j
            faces.append((b, b+m, b+m+1, b+1))
    for i, a, direction in ((0, lo, 1), (n, hi, -1)):
        center = len(verts)
        verts.append(point(a, 1.65, 0))
        for j in range(m):
            faces.append((center, i*m+j, i*m+(j+1)%m)[::direction])
    k.mesh("鲜榨橙汁 · 橙皮", verts, faces, rind, rough=.36)

    # 露出的半透明果肉分成不等大的瓣，薄膜随半径收窄；果囊沿瓣心放射。
    cuts = [lo, -.29, .33, .96, 1.61, 2.29, 2.91, 3.55, hi]
    for i, (start, stop) in enumerate(zip(cuts, cuts[1:])):
        def wedge(u, v):
            t = sin(pi*u)**.42 * sin(pi*v)**.37
            a = start+.012+(stop-start-.024)*u
            r = .214+2.41*(1-v)-.096*(2*u-1)**6+.08*t*sin(18*u+3*i)
            bulge = t*(.058+.011*sin(25*u+v)+.007*cos(33*u-13*v))
            return point(a, r, .287+bulge)

        def juice(x, y, z):
            a, r = atan2(y, x), hypot(x, y)
            fibers = .17*sin(36*a+2*r)+.18*cos(63*a-3*r)+.12*sin(17*r-6*a)
            orange = k.mix("ff7500", "ffdf27", .61+fibers+.14*cos(3*r+i))
            return k.mix(orange, "fffac5", .84-21*(z-.29))

        k.grid("鲜榨橙汁 · 橙瓣", 16, 12, wedge, juice, wrap_u=False, rough=.18)


def orange_juice(k: Kitchen):
    k.plate(19.4)
    line, height, lip = 10.69, 11.34, 3.68
    width = _glass(k, "鲜榨橙汁", height, 2.74, lip, line)
    rng = Random(161)
    _froth(k, "鲜榨橙汁", line, width, rng)
    for _ in range(43):
        angle, d = rng.uniform(0, tau), 2.93*rng.random()**.5
        size = rng.uniform(.08, .205)
        k.ell("橙肉", (d*cos(angle), d*sin(angle), line-.011), (size, .053, .054),
              rng.choice(("ffd557", "ffcf32", "ffa30a", "ffea8d")),
              seg=8, rings=4, rot=(0, .15, rng.uniform(0, tau)), rough=.19)
    yaw = .22
    with k.place(((lip-.08)*cos(yaw), (lip-.08)*sin(yaw), height+.119), (1.03, 0, yaw)):
        _orange(k)


def _porcelain(k):
    def glaze(x, y, z):
        shadow = .084*sin(.87*x-.33*y)+.041*cos(19*atan2(y, x))
        if .58 < z < .69 and hypot(x, y) > 7.1:
            return "d2a065"
        return k.mix("85b9b8", "fffef8", 1.03+.095*z+shadow)

    wall = [(0, -4.27), (2.37, -4.27), (2.56, -4.51), (2.91, -4.51),
            (3., -4.39), (3.04, -4.17), (3.83, -3.99), (4.54, -3.7),
            (5.23, -3.31), (5.90, -2.83), (6.40, -2.23), (6.78, -1.53),
            (7.03, -.75), (7.23, -.06), (7.31, .54), (7.32, .59), (7.33, .68),
            (7.33, .71), (7.26, .79), (7.15, .83), (7.02, .80), (6.94, .71), (6.91, .54)]
    well = [(0, -3.98), (2.29, -3.96), (3.61, -3.63), (4.46, -3.26), (5.52, -2.5),
            (6.18, -1.67), (6.64, -.68), (6.82, .066)]
    k.lathe("杨枝甘露 · 瓷碗", wall+well[::-1], glaze, seg=88, rough=.21)

    def cream(x, y, z):
        r, a = hypot(x, y), atan2(y, x)
        swirl = .16*sin(3*a+2*r)+.058*sin(5*a-4*r)+.038*cos(13*y+3*x)
        base = k.mix("ffaf1d", "fff3af", .42+swirl+.12*sin(2*x+y))
        return k.mix(base, "fff8d4", .31+.3*sin(4*a-2*r)+.12*sin(.8*r-2*a))

    body = [(max(0, r-.018), z+.013) for r, z in well[:-1]]
    surface = [(6.73, .021)] + [(6.6*(1-i/22), 0.) for i in range(23)]
    k.lathe("杨枝甘露 · 芒果椰浆", body+well[-1:]+surface, cream, seg=88, rough=.21)


def _mango(k, phase):
    # 顺果弧划出的肉块：一边薄，一边带圆肩，切面边缘有湿润的细棱。
    profile = [(0, -.89), (.87, -.89), (.97, -.75), (1., .27), (.99, .85),
               (.92, .96), (.79, 1.), (.51, .995), (0, .982)]

    def cube(u, v):
        r, h = profile[round(8*v)]
        a = tau*u
        x, y = (r*copysign(abs(s)**.32, s) for s in (cos(a), sin(a)))
        h += .06*x*y+.072*y*sin(phase)+.023*sin(3*x+4*y+phase)
        return x+.14*y*h, y*(.94+.095*x)+.096*h, h-.21*y*y

    def flesh(x, y, z):
        fiber = .08*sin(17*x-4*y+phase)+.03*sin(35*y+4*x)
        sugar = .38+.14*sin(phase)+.19*z+.13*cos(3*y-x+phase)+fiber
        return k.mix("ff6200", "ffdd13", sugar)

    k.grid("芒果丁", 24, 8, cube, flesh, rough=.24)


def _pomelo(k, rng):
    # 剥去外膜，留下数小团半连着的果肉。以每瓣椭球的顶面作支承，沿果脉错落排开囊粒。
    occupied = []
    clusters = [(2.13, .33, -.84), (3.69, -.60, .68), (2.58, -1.24, -.42),
                (3.39, -2.27, .70), (1.35, -2.38, -.79), (2.19, -3.28, .49)]
    for cx, cy, angle in clusters:
        length, width, height = rng.uniform(1.11, 1.37), rng.uniform(.71, .87), rng.uniform(.35, .68)
        with k.place((cx, cy, 0.), (0, 0, angle)):
            def membrane(x, y, z):
                tone = .24*sin(11*x-5*y)+.16*cos(17*y+3*x)+.18*z
                return k.mix("ff535c", "ffbeac", .56+tone)

            k.ell("西柚瓣", (0, 0, 0), (length, width, height), membrane, seg=16, rings=10, rough=.24)
            sites = []
            for _ in range(115):
                x, y = rng.uniform(-.92, .92), rng.uniform(-.91, .91)
                r = x*x+y*y
                if r > .88 or any(hypot((x-a)*.83, y-b) < .215 for a, b in sites):
                    continue
                sites.append((x, y))
                occupied.append((cx+x*length*cos(angle)-y*width*sin(angle),
                                 cy+x*length*sin(angle)+y*width*cos(angle)))
                size, w = rng.uniform(.252, .346), rng.uniform(.098, .134)
                blush = rng.uniform(.24, .7)

                def sac(u, v):
                    a = tau*u
                    radius = w*sin(pi*v)**.53*(.73+.54*v)
                    return size*(2*v-1), radius*cos(a)+.068*v*v, radius*sin(a)+.018*v

                def pink(x, y, z):
                    return k.mix("ff434b", "ffdcbd", blush+.92*z-.29*x)

                top = height*(1-r)**.5
                with k.place((x*length, y*width, top-.044), (0, .39*x, -.27*y+rng.uniform(-.43, .43))):
                    k.grid("西柚囊粒", 7, 5, sac, pink, rough=.17)
    return occupied


def mango_pomelo(k: Kitchen):
    _porcelain(k)
    rng = Random(529)
    # 芒果丁错开铺向左后方，深浅不一地浸进果浆。
    fruit = [(-1.03, 3.89, .18, .91, -.43), (1.14, 3.63, .06, .86, .08),
             (3.36, 2.76, .05, .81, .25), (-3.52, 2.22, .12, .97, .31),
             (-1.31, 1.49, .72, 1.03, -.12), (.76, 1.64, .26, .81, .39),
             (-4.12, -.07, .06, .86, -.37), (-2.16, -.56, .68, .93, -.16),
             (-.29, -.68, .47, .91, .31), (-3.03, -2.26, -.12, .81, -.38),
             (-.74, -2.99, .09, .89, .37)]
    for x, y, z, size, a in fruit:
        with k.place((x, y, z), (rng.uniform(-.41, .38), rng.uniform(-.31, .37), a), scale=size):
            _mango(k, rng.uniform(0, tau))
    pomelo = _pomelo(k, rng)

    # 让芒果泥的颜色透过西米底部，顶部留近透明的白亮小点。
    pearls = []
    for _ in range(850):
        cx, cy = rng.choice(((.93, -4.6), (-3.21, -4.), (4.94, .78), (-4.98, 1.7), (2., 4.7)))
        x, y = rng.gauss(cx, 1.29), rng.gauss(cy, .89)
        if hypot(x, y) > 6.22:
            continue
        size = rng.uniform(.133, .224)
        if (any(hypot(x-u, y-v) < 1.16*s+size for u, v, _, s, _ in fruit)
                or any(hypot(x-u, y-v) < size+.31 for u, v in pomelo)
                or any(hypot(x-u, y-v) < size+s+.03 for u, v, s in pearls)):
            continue
        pearls.append((x, y, size))

        def gleam(x, y, z):
            return k.mix("edb153", "fffdea", .56+.67*z+.11*(y-x))

        with k.place((x, y, rng.uniform(-.117, .017)), scale=size):
            k.ell("小西米", (0, 0, 0), (1., 1., 1.), gleam, seg=8, rings=5, rough=.14)
        if len(pearls) == 116:
            break
