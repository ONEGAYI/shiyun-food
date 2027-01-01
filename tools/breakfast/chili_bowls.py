"""深碗麻辣烫和阔钵冒菜。水线 z = 0，尺寸为厘米。"""
from dataclasses import replace
from math import atan2, cos, exp, hypot, sin, sqrt, tau

from beef_wok import _chilli, _leaf as _cilantro, _sheet
from glazed_meats import _loft
from kitchen import Kitchen
from leafy_sides import _Bed
from noodler import _Surface, _bend, _scallion
from spice_wok import _lotus


def _bowl(k, milk):
    # 深碗的腹壁近直，阔钵有翻唇。釉下色线随器壁转折，和碗共用同一张网格。
    if milk:
        rim = 8.59
        profile = [(0, -6.18), (3.25, -6.18), (3.34, -6.62), (3.74, -6.62),
                   (3.88, -6.24), (4.65, -5.92), (6.12, -5.06), (7.47, -3.85),
                   (8.32, -2.59), (8.80, -1.34), (8.98, -.42), (9.08, .28),
                   (9.10, .39), (9.12, .53), (9.15, .63), (9.24, .76), (9.19, .91),
                   (9.05, .96), (8.88, .90), (8.77, .73), (8.66, .32), (rim, 0),
                   (8.14, -2.03), (6.86, -3.86), (4.52, -5.23), (0, -5.58)]
    else:
        rim = 9.83
        profile = [(0, -4.14), (4.86, -4.14), (5.04, -4.49), (5.36, -4.49),
                   (5.57, -4.17), (6.90, -3.82), (8.18, -3.24), (9.19, -2.37),
                   (9.80, -1.42), (10.14, -.61), (10.33, -.04), (10.47, .14),
                   (10.52, .21), (10.76, .32), (10.83, .47), (10.76, .60),
                   (10.61, .64), (10.34, .61), (10.28, .54), (10.18, .52),
                   (10.09, .44), (rim, 0), (9.04, -1.63), (7.10, -3.1), (0, -3.72)]

    def glaze(x, y, z):
        a = atan2(y, x)
        brush = .10*sin(21*a+z) + .11*cos(13*a-2*z) + .06*sin(3*x+y)
        if milk:
            if .38 < z < .54 or z > .93:
                return k.mix("a43919", "fd9c58", .42+brush)
            return k.mix("95c2be", "fffff2", .78+.15*cos(1.3*z)+.039*z+.31*brush)
        if .51 < z < .55 or .20 < z < .22:
            return k.mix("b4531a", "ffdf8f", .48+brush)
        if z > .59:
            return "291c1e"
        return k.mix("100f17", "76514a", .26+brush+.11*sin(3.4*z))

    k.lathe("釉碗 · 深碗" if milk else "釉碗 · 阔钵", profile, glaze, seg=80, rough=.23)

    def water(u, v):
        r = rim*(1-v)
        x, y = r*cos(tau*u), r*sin(tau*u)
        ripple = .013*sin(2.3*x+y)*cos(1.9*y-x)
        return x, y, ripple + .058*(1-v)**52

    def stock(x, y, z):
        edge = (hypot(x, y)/rim)**5
        wave = .18*sin(.68*x+1.3*y)+.14*cos(2*x-y)+.09*cos(3*y+4*x)
        if milk:
            cream = k.mix("e8944f", "fff1c3", .75+wave)
            return k.mix(cream, "ef6b0c", -.38+.72*edge+1.58*wave)
        oil = k.mix("6c0901", "f63003", .64+wave-.11*cos(.85*y))
        return k.mix(oil, "ff8a0a", -.27+.7*edge+.48*wave+2*z)

    k.grid("汤底 · 麻酱奶汤" if milk else "汤底 · 冒菜红油", 76, 22, water, stock, rough=.12)
    return rim


class _Toppings(_Surface):
    """用真实三角面承托每一片食材。托面零点放到汤下 1.5 厘米，允许配料没入汤中。"""
    def __init__(self, kitchen):
        super().__init__()
        self.kitchen = kitchen
        self.bed = _Bed()

    @staticmethod
    def raised(piece):
        return [(x, y, z+1.5) for x, y, z in piece.verts]

    def add(self, piece):
        super().add(piece)
        self.bed.add(replace(piece, verts=self.raised(piece)))

    def support(self, piece, flex=0.):
        lower = ((a, c, b) for a, b, c in piece.faces)
        return self.bed.support(self.raised(piece), lower, flex)

    def settle(self, piece, draft, flex=0., *, clearance=None):
        sink = -draft-min(z for _, _, z in piece.verts)
        lift = self.support(piece, flex)
        if flex:
            # _sheet 的正反面逐点对应。薄肉片顺下层食材垂落，保留原有片厚与褶皱。
            half = len(lift)//2
            lift = [max(a, b) for a, b in zip(lift[:half], lift[half:])]*2
        piece.verts = [(x, y, z+max(sink, h)) for (x, y, z), h in zip(piece.verts, lift)]
        if clearance:
            # 只靠薄边挂住的葱蒜会滚掉。重心下没有承托时不在这里撒料。
            x, y, z = (sum(axis)/len(piece.verts) for axis in zip(*piece.verts))
            if z-max(0., self(x, y)) > clearance:
                self.kitchen.parts.pop()
                return
        self.add(piece)


def _oils(k, top, rim, milk):
    # 大油珠集中在奶汤边缘，红锅里只留小而亮的油星。它们随汤面而不随配料滑动。
    rng = k.rng
    spots = []
    for _ in range(315 if milk else 126):
        d, a = (rim-.40)*sqrt(rng.random()), rng.random()*tau
        x, y = d*cos(a), d*sin(a)
        r = .062 + (.32 if milk else .14)*rng.random()**3
        if top(x, y) > -.04 or any(hypot(x-u, y-v) < r+s for u, v, s in spots):
            continue
        spots.append((x, y, r))
        tone = k.mix("bc2502", "ff9810", rng.uniform(.07, .89)) if milk else "ff8411"
        height = .04 if r < .14 else .053
        k.ell("红油花", (x, y, .002), (r, r*rng.uniform(.79, 1), height),
              lambda a, b, z: k.mix(tone, "ffdb5f", .43*z/height),
              seg=8 if r > .15 else 6, rings=3, rough=.1)


def _season(k, top, red):
    rng = k.rng
    # 葱花与蒜粒集中在浇油处，少数椒籽散落到汤中。
    for i in range(85 if red else 41):
        x, y = rng.gauss(.5, 2.1), rng.gauss(.57, 1.55)
        if i > 25 and rng.random() < .32:
            r, a = sqrt(rng.random())*(8.8 if red else 7.6), rng.random()*tau
            x, y = r*cos(a), r*sin(a)
        if hypot(x, y) > (8.7 if red else 7.5):
            continue
        if i < 18:
            piece = _scallion(k, rng, x, y, 0, rng.uniform(.19, .32), rng.uniform(.08, 1.2))
        else:
            size = rng.uniform(.076, .158)
            tone = rng.choice(("ffda92", "ffefb0", "ffbd52", "761305", "bf1c02"))
            piece = k.ell("蒜粒椒末", (x, y, 0), (1.3*size, size, .71*size), tone,
                          rot=(.2, rng.uniform(-.45, .54), rng.random()*tau),
                          seg=6, rings=3, power=.61, rough=.26)
        top.settle(piece, .038, clearance=.62 if i < 18 else .37)


def _noodle(k, top, knots, width):
    # 粉带受热扭转，截面中央厚、两边薄。两端沉入汤中，中段跨过先落下的粉。
    path = _bend(knots, .29)
    phase = k.rng.random()*tau
    rows, heights = [], []
    for j, (x, y) in enumerate(path):
        t = j/(len(path)-1)
        a, b = path[max(0, j-1)]
        c, d = path[min(len(path)-1, j+1)]
        theta = atan2(d-b, c-a)
        # 两端顺着下沉方向稍稍收拢，避开邻近的粉带。
        ends = (2*t-1)**6
        tilt = (.61*cos(8*t+phase)+.18*sin(18*t))*(1-.84*ends)
        row = []
        for i in range(10):
            u = i*tau/10
            w = width*(1+.053*cos(20*t+phase)-.27*ends)*cos(u)
            h = .114*sin(u)+.118*w*w
            side = w*cos(tilt)-h*sin(tilt)
            row.append((x-side*sin(theta), y+side*cos(theta), w*sin(tilt)+h*cos(tilt)))
        rows.append(row)
        wave = .23+.22*sin(12*t+phase)-1.12*ends
        heights.append(max(wave, max(top(a, b)-z-.035 for a, b, z in row)))
    for direction in (1, -1):
        indices = range(1, len(path)) if direction == 1 else range(len(path)-2, -1, -1)
        for j in indices:
            heights[j] = max(heights[j], heights[j-direction]-.21)
    for _ in range(2):
        heights[1:-1] = [max(b, .30*a+.40*b+.30*c)
                         for a, b, c in zip(heights, heights[1:], heights[2:])]
    points = [(x, y, z+h) for row, h in zip(rows, heights) for x, y, z in row]
    faces = []
    for j in range(0, len(points)-10, 10):
        for i in range(10):
            a, b = j+i, j+(i+1)%10
            faces.append((a, b, b+10, a+10))
    faces.extend((range(9, -1, -1), range(len(points)-10, len(points))))

    def gloss(x, y, z):
        return k.mix("b75b13", "fff4bf", .33+.39*z+.09*sin(2*x-y+phase)+.11*cos(4*y+x))

    strip = k.mesh("红薯宽粉", points, faces, "a95115", rough=.14)
    # 交叉处，上一条宽粉的薄边可能从这一条的采样点之间穿过，整截面一起让位。
    lift = top.support(strip, flex=.74)
    raised = [max(0., *lift[i:i+10]) for i in range(0, len(lift), 10)]
    strip.verts = [(x, y, z+raised[i//10]) for i, (x, y, z) in enumerate(strip.verts)]
    strip.colors = [gloss(*p) for p in strip.verts]
    top.add(strip)


def _leaf(k):
    phase = k.rng.random()*tau

    def section(a, t):
        leaf = min(1, max(0, (t-.29)*3.3))
        spread = min(1, 16*t, 4.8*(1-t))**.55
        width = spread*(.77+.61*leaf+.12*sin(12*t+phase))
        w = width*cos(a)
        rib = exp(-12*w*w)
        x = 6.5*t + .12*w*sin(8*t+phase)
        y = w*(1+.09*leaf*sin(32*t+phase))+.29*sin(5*t)
        z = (.45-.35*leaf+.122*rib)*spread*sin(a)
        z += .19*w*w+.24*leaf*w*sin(23*t+phase)+.25*sin(8*t)
        stalk = k.mix("56a517", "efffa6", .61+.24*cos(9*w)+.14*cos(13*t))
        green = k.mix("043817", "87cb29", .27+.55*rib+.17*cos(21*t-5*abs(w)+phase))
        return (x, y, z), k.mix(stalk, green, leaf)

    return _loft(k, "烫青菜", 18, [i/24 for i in range(25)], section, .21)


def _roll(k):
    # 皱边肉片沿长轴微扭。截面是一条逐渐松开的螺线；两端只封肉厚，保留卷心。
    phase = k.rng.random()*tau
    rows, steps = 13, 22
    points, faces, colors = [], [], {}
    stride = 2*(steps+1)
    for i in range(rows+1):
        t = 2*i/rows-1
        ripple = .105*sin(8*t+phase)+.055*cos(15*t)
        for j in range(stride):
            s = min(j, stride-1-j)/steps
            a = -.78+tau*1.09*s+.22*sin(3*t+phase)
            r = .60+.53*s + (.084 if j <= steps else -.084)
            r *= 1 + ripple + .11*sin(3*a+phase+2*t) + .056*cos(9*a-3*t)
            x = 1.94*t+(.095*sin(4*a+phase)+.05*t*sin(9*a))*(1-.68*t**6)
            y = r*cos(a)+.061*cos(4*t+phase)
            z = .82*r*sin(a)+.075*sin(5*t+phase)
            p = x, y, z
            grain = .15*sin(12*t-5*a)+.18*cos(6*a+4*t+phase)
            muscle = k.mix("743b25", "da9e79", .56+grain+.19*sin(phase+2*t))
            fat = max(.98-13*abs(s-.35-.035*sin(4*t+phase)),
                      1.15-12*abs(s-.82-.05*cos(5*t)), 14*(s-.926))
            meat = k.mix(muscle, "fff1c5", fat+.05*cos(16*t))
            colors[p] = meat if j <= steps else k.mix(meat, "491d11", .43)
            points.append(p)
            if i:
                u, v = (i-1)*stride+j, (i-1)*stride+(j+1)%stride
                faces.append((u, v, v+stride, u+stride))
    for j in range(steps):
        edge = j, j+1, stride-2-j, stride-1-j
        faces.append(edge[::-1])
        faces.append(tuple(i+rows*stride for i in edge))
    return k.mesh("肥牛卷", points, faces, lambda *p: colors[p], rough=.25)


def _balls(k, top):
    for x, y, r, color in ((5.19, 3.15, 1.34, "fff1bd"), (3.5, 5.42, 1.17, "f6bd61"),
                           (5.90, .55, 1.28, "ffecbf")):
        def fish(a, b, c):
            fleck = .14*sin(7*a+9*b)+.12*cos(11*b-9*c)
            return k.mix("b96220", color, .82+.19*c+fleck)

        ball = k.ell("鱼丸", (x, y, 0), (r, .94*r, .97*r), fish, seg=18, rings=10, rough=.22)
        top.settle(ball, .87)


def malatang(k: Kitchen):
    rim = _bowl(k, milk=True)
    top = _Toppings(k)
    for width, knots in (
        (.79, [(-6.9, -1.0), (-5.31, -5.37), (-.3, -7.21), (4.46, -5.48), (6.42, -3.07)]),
        (.89, [(-5.03, -.85), (-4.55, -5.02), (-.8, -5.43), (2.1, -3.55), (5.28, -1.46)]),
        (.75, [(-3.39, -.17), (-2.71, -2.8), (-.1, -3.21), (2.3, -2.1), (3.6, .12)]),
        (.82, [(7.33, -1.72), (5.55, -4.2), (1.06, -5.93), (-.28, -2.56), (-.21, .04)]),
    ):
        _noodle(k, top, knots, width)
    for x, y, turn, size in ((-5.66, -1.45, 1.64, .92), (-4.18, -.68, 1.24, 1.02),
                              (-4.02, -.76, 1.89, .96)):
        with k.place((x, y, 0), (.13, -.068, turn), size):
            top.settle(_leaf(k), .55)
    _balls(k, top)
    for x, y, turn, tilt, scale in ((.47, 5.38, -.23, .12, .90), (1.65, 1.84, 1.18, .23, .97),
                                     (-1.69, .95, 1.38, .10, .96), (3.7, -1.32, 2.14, .31, .92),
                                     (-.07, .21, -.49, .13, .93)):
        with k.place((x, y, 0), (.31, tilt, turn), scale):
            top.settle(_roll(k), .51)
    _season(k, top, red=False)
    _oils(k, top, rim, milk=True)


def _beef(k):
    # 冒过的薄牛肉摊开成片，短边皱缩，湿润的肌束之间夹有斜向的浅筋。
    phase = k.rng.random()*tau

    def cut(t, q, h):
        fold = sin(5*t+2.1*q+phase)
        grain = cos(13*q-6*t+phase+.66*fold)
        width = 1.34-.56*t**4+.14*sin(8*t+phase)+.11*q*cos(13*t)
        x = 2.36*t+.17*q
        y = q*width+.22*cos(3*t+phase)
        z = .32*fold+.12*sin(11*t-4*q)+.31*q*q-.27*t**4+.18*h
        lean = k.mix("762008", "e49055", .48+.21*fold+.23*grain+.10*h)
        fat = max(0., .86*grain**8+.67*q**8-.18)
        return x, y, z, k.mix(lean, "ffce89", fat)

    return _sheet(k, "滑牛肉", [i/7 for i in range(-7, 8)], [j/5 for j in range(-5, 6)], cut, .20)


def _tripe(k):
    # 毛肚纵向成褶，薄边翻卷。短刺长在褶面上，和底层共用顶点。
    phase = k.rng.random()*tau

    def cut(t, q, h):
        ruffle = sin(5*t+phase)
        arch = cos(8.7*q+1.6*t+.57*ruffle+phase)
        tips = k.rng.random()**3 if h > 0 else 0.
        x = 2.62*t+.23*q
        y = 1.65*q*(1-.31*t**4+.087*ruffle)+.19*cos(4*t+phase)
        z = .405*arch+.13*ruffle+.31*q*q-.38*t**4+.091*h+.235*tips
        skin = k.mix("28120f", "8c461b", .41+.20*arch+.12*ruffle+.17*h)
        edge = .81*q**8+.45*t**8
        return x, y, z, k.mix(skin, "ffcd76", .96*tips+edge)

    return _sheet(k, "毛肚", [i/18 for i in range(-18, 19)], [j/11 for j in range(-11, 12)], cut, .21)


def _sesame(k, top):
    # 现浇红油将芝麻和椒末冲向钵边，聚成几片深浅不同的小涡。
    rng = k.rng
    for x, y, count in ((-6.97, -2.77, 18), (1.9, -6.88, 33), (7.26, 1.95, 28),
                        (-2.69, 5.22, 13), (.5, -.24, 22)):
        for _ in range(count):
            u, v = rng.gauss(x, 1.20), rng.gauss(y, 1.)
            if hypot(u, v) > 9.:
                continue
            seed = rng.random() < .62
            color = rng.choice(("ffdc8c", "fff1ac") if seed else ("770902", "a51503"))
            size = rng.uniform(.094, .176)
            piece = k.ell("熟芝麻" if seed else "蒜粒椒末", (u, v, 0),
                          (size, .56*size if seed else size, .047 if seed else .088),
                          color, rot=(.1, .1, rng.random()*tau), seg=6, rings=3,
                          power=.91 if seed else .62, rough=.21)
            top.settle(piece, .029, clearance=.22)


def maocai(k: Kitchen):
    rim = _bowl(k, milk=False)
    top = _Toppings(k)
    # 与干锅共用九孔切法。冒菜用大藕薄片，前低后高，低处挂一层红油。
    for x, y, turn, tilt, size in ((-5.73, 1.0, .86, .35, 1.29),
                                    (-4.34, -2.34, .34, .47, 1.37),
                                    (-1.10, -5.41, -.18, .42, 1.31)):
        with k.place((x, y, 0), (tilt, .13, turn), (size, size, .84)):
            _lotus(k)
            root = k.parts[-1]
            top.settle(root, .52)
            root.colors = [k.mix(tint, "c53102", .52-.83*z)
                           for tint, (_, _, z) in zip(root.colors, root.verts)]

    for x, y, turn, size in ((-2.98, 4.68, .59, 1.), (4.45, 4.25, -.77, .94),
                              (5.02, -2.66, .87, 1.09), (-.25, 2.28, .19, .87),
                              (.65, 5.91, -.17, .93), (6.05, .93, 1.3, .98),
                              (2.94, -4.11, -.13, 1.01)):
        with k.place((x, y, 0), (0, 0, turn), size):
            top.settle(_beef(k), .47, flex=.52)
    for x, y, turn, size in ((-2.21, 1.38, 1.09, .92), (2.37, 1.91, -.94, .99),
                              (.38, -1.23, .24, .99)):
        with k.place((x, y, 0), (0, 0, turn), size):
            top.settle(_tripe(k), .50, flex=.39)

    for x, y in ((-6.27, -3.52), (-4.04, 2.51), (-2.88, -1.24), (-2.21, -1.65),
                 (.72, -2.27), (3.77, -1.09), (4.51, -.74), (5.68, 3.11), (2., 4.57)):
        with k.place((x, y, 0), (0, 0, k.rng.random()*tau), .88):
            top.settle(_chilli(k, k.rng), .27, clearance=.82)
    _season(k, top, red=True)
    for x, y, turn in ((.8, 1.69, .92), (-1.46, .54, 2.7), (-.74, 1.28, 1.94),
                       (1.47, .51, -.12), (-.86, -.44, 3.96), (.52, -.42, -1.24)):
        with k.place((x, y, 0), (.21, -.17, turn), 1.07):
            top.settle(_cilantro(k, k.rng), .045, flex=.55)
    _sesame(k, top)
    _oils(k, top, rim, milk=False)
