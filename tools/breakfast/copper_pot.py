"""重庆九宫格火锅。厘米制，局部零点为牛油红汤的水线。"""
from math import atan2, cos, hypot, pi, sin, sqrt, tau

from beef_wok import _sheet
from noodler import _Surface


_RADIUS = 8.95
_GAP = 2.55  # 中格半宽
_HALF = .096  # 钢板半厚


def _pan(k):
    # 矮圈座收在锅沿以内，锅底平贴座面；薄钢锅上部直壁，口沿向外折回。
    def base(x, y, z):
        t = .51+.25*sin(15*z)+.16*cos(.92*x)+.14*sin(11*atan2(y, x))
        return k.mix("211d22", "ffe2be", t)

    k.lathe("釉碗 · 圈座", [
        (7.14, -3.95), (8.72, -3.95), (8.96, -4.04), (9.28, -4.04),
        (9.52, -3.94), (9.61, -3.80), (9.59, -3.75), (9.5, -3.71),
        (9.34, -3.73), (9.28, -3.78), (8.65, -3.62), (8.46, -3.51),
        (8.32, -3.34), (7.14, -3.34), (7.14, -3.95),
    ], base, seg=80, rough=.16)

    def steel(x, y, z):
        a = atan2(y, x)
        # 竖向反射带在锅肚随曲面收窄，卷口上缘留亮，下缘压深。
        gleam = .16*sin(6*a+.3*z)+.27*cos(9*a-.32*z)+.15*sin(17*a+z)
        side = .49+.22*cos(2*z+3.5)+gleam
        rim = .76+.14*sin(3*a)+.51*gleam+.11*cos(9*hypot(x, y))
        return k.mix("282831", "fff4dc", rim if z > .56 else side)

    k.lathe("釉碗 · 钢锅", [
        (0, -3.34), (7.53, -3.34), (7.93, -3.29), (8.45, -3.04),
        (8.84, -2.55), (9.03, -1.96), (9.10, -1.27), (9.12, -.2),
        (9.13, .29), (9.23, .49), (9.78, .48), (9.92, .43), (9.99, .49),
        (9.98, .65), (9.88, .74), (9.75, .75), (9.21, .74), (9.04, .68),
        (_RADIUS, .46), (_RADIUS, 0), (_RADIUS, -1.42), (8.84, -2.06),
        (8.58, -2.55), (8.12, -2.94), (7.47, -3.09), (0, -3.09),
    ], steel, seg=88, rough=.14)


def _divider(k, offset, split):
    """横板贯通，纵板在交点处让出横板厚度。每格冲两个透汤孔。"""
    half = _HALF
    span = sqrt(_RADIUS**2-offset**2)
    cut = half if split else 0.
    ranges = [(-span, -_GAP-cut), (-_GAP+cut, _GAP-cut), (_GAP+cut, span)]
    vertices, faces = [], []

    def point(x, y, z):
        # 钢片两端顺圆锅内壁裁切，外侧不能穿出锅壁。
        y += offset
        if abs(x) == span:
            x *= sqrt(_RADIUS**2-y*y)/span
        vertices.append((x, y, z))
        return len(vertices)-1

    for start, stop in ranges:
        mid = (start+stop)*.5
        for left, right in ((start, mid), (mid, stop)):
            center = (left+right)*.5
            frame = ((right, .45), (right, .84), (center, .84), (left, .84),
                     (left, .45), (left, -.75), (center, -.75), (right, -.75))
            rings = []
            for y in (-half, half):
                outer = [point(x, y, z) for x, z in frame]
                hole = [point(center+.139*cos(i*pi/4), y, .45+.139*sin(i*pi/4))
                        for i in range(8)]
                rings.append(hole)
                for i in range(8):
                    edge = (outer[i-1], outer[i], hole[i], hole[i-1])
                    faces.append(edge if y < 0 else edge[::-1])
            front, back = rings
            for i in range(8):
                faces.append((front[i-1], front[i], back[i], back[i-1]))
            # 收窄顶面两侧的小倒角，让隔断在低视角保留一道亮边。
            ridge = [(-half, .84), (-half+.036, .915), (half-.036, .915), (half, .84)]
            for a, b in zip(ridge, ridge[1:]):
                faces.append((point(left, *a), point(right, *a),
                              point(right, *b), point(left, *b)))
            faces.append((point(left, half, -.75), point(right, half, -.75),
                          point(right, -half, -.75), point(left, -half, -.75)))

    def reflection(x, y, z):
        if z > .88:
            return "fff9e8"
        streak = .18*cos(2.41*x+y)+.07*sin(4.3*x)
        return k.mix("642c16", "f3ece6", .14+.64*z+streak)

    k.mesh("釉碗 · 井字隔板", vertices, faces, reflection, rough=.16, smooth=False)


def _broth(k):
    def film(u, v):
        s, t = 2*u-1, 2*v-1
        x, y = _RADIUS*s*sqrt(1-t*t/2), _RADIUS*t*sqrt(1-s*s/2)
        # 中格翻滚，向外逐渐平缓，沿锅边留一圈挂油的水线。
        r = hypot(x, y)/_RADIUS
        wave = sin(3.7*x+2*y)+.72*cos(3*y-2.3*x)+.6*sin(5.25*x+4.8*y)
        boil = max(0., sin(4.3*x-cos(3*y))*cos(3.5*y+sin(4*x)))
        z = .064*r**24+(.037+.05*(1-r)**3)*wave+(.16-.095*r)*boil**2
        return x, y, z

    def oil(x, y, z):
        swirl = .27*cos(2*x-sin(y))+.22*sin(1.5*y-x)+.19*cos(5*x-3*y)
        hot = max(0., 1.-.045*(x*x+y*y))
        tint = k.mix("630204", "ee3205", .42+swirl+.42*hot+3.3*z)
        return k.mix(tint, "ffac12", 2.9*(swirl+.17*hot+.9*z-.31))

    return k.grid("汤底 · 牛油红汤", 58, 58, film, oil, wrap_u=False, rough=.12)


def _tripe(k):
    # 毛肚在水线下折回去。短刺的根随上表面的褶皱走，不沿水平面排点。
    rows = [i/9 for i in range(-9, 10)]
    across = [j/7 for j in range(-7, 8)]

    def cut(t, q, h):
        x = 1.73*t
        y = 1.34*q*(.97-.31*t**4+.065*sin(4*t+q))+.09*sin(5*t)
        arch = cos(5.6*q+1.52*t+.22*sin(5*t))
        z = -.19+.14*q+(1-t**4)*(.66+.55*arch+.12*sin(8*t+3*q))+.079*h
        tint = .38+.25*arch+.17*cos(12*t+4*q)+.11*h+.26*q**6
        return x, y, z, k.mix("2c1914", "a38666", tint)

    _sheet(k, "鲜毛肚", rows, across, cut, .22)
    rng = k.rng
    for a in rows[1:-1]:
        for b in across[1:-1]:
            t, q = a+rng.uniform(-.03, .03), b+rng.uniform(-.036, .036)
            x, y, z, _ = cut(t, q, 1-.43*q**6-.16*t**8)
            if z < .04:
                continue
            w = rng.uniform(.049, .084)
            k.ell("毛肚刺", (x, y, z+.041), (w, w, .11),
                  lambda u, v, h: k.mix("3b2318", "d3aa7b", 5.9*(h-z)),
                  seg=5, rings=3, rough=.21)


def _slice(k, length, width, leaf):
    """菜叶收梗、叶面沿中脉皱起；牛肉片受热起波，边缘夹一点浅色油脂。"""
    phase = k.rng.random()*tau
    rows = [i/9 for i in range(-9, 10)]
    across = (-1., -.84, -.53, -.18, 0., .18, .53, .84, 1.)

    def cut(t, q, h):
        x = length*.5*t
        ripple = sin(6*t+phase+1.2*q)
        pinch = .1*sin(11*t+phase)+.06*cos(16*t-3*q)
        if leaf:
            rib = (1.-abs(q))**8
            y = width*.5*q*(.84+.37*t-(.2 if t < 0 else .65)*t**6+pinch)
            z = (.22+.17*ripple+.19*q*q+.13*rib+.16*q*cos(13*t)
                 +(.047+.055*rib)*h-.56*t**4)
            color = k.mix("115412", "79b925", .45+.29*ripple+.18*h-.15*q*q)
            color = k.mix(color, "eaf493", .81*rib-.84*t-.08)
        else:
            y = width*.5*q*(1.-.42*t**6+pinch)
            fibre = sin(11*t-5*q+phase)*cos(8*q+4*t)
            z = .23+.27*ripple+.17*fibre+.21*q*q+.12*h-.74*t**4
            color = k.mix("8f331e", "e69967", .56+.31*fibre+.23*ripple+.15*h)
            color = k.mix(color, "ffe6b4", .78*q**8+.69*max(0, fibre)**4)
        return x, y, z, k.mix(color, "d23e0b", .29-1.45*z)

    _sheet(k, "青菜" if leaf else "涮牛肉", rows, across, cut, .225)


def _chilli(k, length):
    phase = k.rng.random()*tau

    def pod(u, v):
        a, t = tau*u, 2*v-1
        folds = .14*sin(3*a+5*t+phase)+.12*cos(8*t-2*a)
        r = .283*(1-t*t)**.42*(1-.37*t+folds)
        x = t*length/2
        y = r*cos(a)+.25*t*t-.08
        z = .047+.82*r*sin(a)+.094*cos(3*t+phase)
        return x, y, z

    def skin(x, y, z):
        red = .47+.26*sin(7*x+phase-2*y)+1.52*z
        return k.mix("7e0706", "ff3011", red)

    k.grid("干辣椒", 9, 11, pod, skin, rough=.155)


def _spices(k, broth, ingredients):
    # 按实际食材投影给小粒让位。花椒和油泡聚成斑块，不跨过钢片。
    surface = _Surface()
    surface.add(broth)
    rng = k.rng
    occupied = {(round(5*x), round(5*y)) for p in ingredients for x, y, _ in p.verts}
    grains = []
    for i in range(58):
        a, d = rng.random()*tau, rng.uniform(1.45, 8.45)
        x0, y0 = d*cos(a), d*sin(a)
        for _ in range(22):
            x, y = x0+rng.uniform(-.97, .97), y0+rng.uniform(-.59, .59)
            pepper = i%3 == 0
            w = rng.uniform(.098, .154) if pepper else rng.uniform(.054, .146)
            gap = .37+w if pepper else .04+w
            if hypot(x, y) > _RADIUS-gap or min(abs(abs(t)-_GAP) for t in (x, y)) < _HALF+gap:
                continue
            u, v = round(5*x), round(5*y)
            if any((u+dx, v+dy) in occupied for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                continue
            if any((x-p)**2+(y-q)**2 < (w+r)**2 for p, q, r in grains):
                continue
            grains.append((x, y, w))
            z = surface(x, y)
            if pepper:
                # 半粒没入油下，落桌滑过波峰时仍能接触汤面。
                k.ell("花椒", (x, y, z-.012), (w, w, 1.06*w),
                      rng.choice(("512112", "371411", "783c11")), seg=7, rings=3, rough=.22)
            else:
                k.ell("浮沫 · 油泡", (x, y, z), (w, .93*w, .72*w),
                      rng.choice(("ff9c19", "ffe186", "f86e07")), seg=6, rings=3, rough=.115)


def nine_grid_hotpot(k):
    with k.place((0, 0, 1.12)):
        _pan(k)
        for split in (False, True):
            with k.place(rot=(0, 0, pi/2 if split else 0)):
                for offset in (-_GAP, _GAP):
                    _divider(k, offset, split)
        broth = _broth(k)
        start = len(k.parts)
        with k.place((.02, .09, 0), rot=(0, 0, .24)):
            _tripe(k)
        for x, y, angle, length, width, leaf in (
            (-5.52, -.67, -.21, 3.8, 1.43, False), (-5.1, .94, -.09, 3.43, 1.21, False),
            (.19, -5.87, .37, 3.58, 1.51, False), (4.94, 4.65, -.92, 3.11, 1.25, False),
            (5.41, -.83, 3.27, 3.91, 1.65, True), (5.16, .85, .12, 3.58, 1.48, True),
            (-4.93, 4.58, 2.58, 3.47, 1.78, True),
        ):
            with k.place((x, y, 0), rot=(0, 0, angle)):
                _slice(k, length, width, leaf)
        for x, y, angle, length in (
            (-5.99, -4.25, 2.28, 2.33), (-4.06, -5.81, -.7, 2.16),
            (-4.77, -4.01, 1.98, 1.83), (-3.85, -3.67, -.57, 1.63),
            (5.33, -4.78, -2.29, 3.17), (5.62, -3.4, .09, 2.17),
            (3.94, -5.44, 1.72, 2.45), (3.79, -3.89, -.55, 1.58),
            (-.47, -3.97, -.46, 2.87), (.68, -7.43, .25, 2.18),
            (1.39, -3.83, 1.81, 1.4), (.15, 4.87, -2.65, 3.29),
            (-.39, 6.49, 2.66, 3.21), (-1.06, 3.53, -.23, 1.39),
            (1.07, 7.38, .81, 2.04), (1.6, 6.11, -1.21, 1.43),
            (-3.78, 6., 1.9, 2.17), (4.33, 6.57, -.32, 2.39),
            (7.94, -.01, 1.47, 2.61), (-7.74, .61, -1.38, 2.4),
            (.79, -1.55, .21, 2.15),
        ):
            with k.place((x, y, 0), rot=(0, 0, angle)):
                _chilli(k, length)
    _spices(k, broth, k.parts[start:])
