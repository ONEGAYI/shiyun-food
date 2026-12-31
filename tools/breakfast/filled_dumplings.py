"""煮水饺和南京月牙形牛肉锅贴。沿面点的长轴 X 捏合，单位为厘米。"""
from math import cos, exp, pi, sin, tau

from kitchen import Kitchen


def _plate(k, long=False):
    # 水饺用深色圆盘衬出白边。月牙锅贴错落摆放，换成浅釉、低唇的圆角长碟。
    glaze, line = ("e9eee0", "376071") if long else ("295064", "80aaae")
    profile = (
        (0, -.51, glaze), (.51, -.51, glaze), (.54, -.91, glaze),
        (.57, -.94, line), (.60, -.92, glaze), (.62, -.48, glaze),
        (.85, -.34, glaze), (.94, -.07, glaze), (.993, .43, glaze),
        (1., .55, "bc8e4c"), (.993, .60, "e4b76e"), (.98, .59, glaze),
        (.968, .535, glaze), (.949, .365, line), (.943, .328, line),
        (.926, .203, glaze), (.89, .04, glaze), (.84, 0, glaze),
        (.64, 0, glaze), (.38, 0, glaze), (0, 0, glaze),
    )
    bands = {z: color for _, z, color in profile}

    def rim(u, v):
        r, z, _ = profile[round(v*(len(profile)-1))]
        c, s = cos(tau*u), sin(tau*u)
        if long:
            t = r/(c**6+s**6)**(1/6)
            return 7.35*t*c, 9.4*t*s, z
        return 9.5*r*c, 9.5*r*s, z

    def porcelain(x, y, z):
        ripple = .45 + .25*cos(.55*x+.8*y) + .28*sin(5*(x*x+y*y)**.5)
        return k.mix(bands[z], line, .16*ripple if not long else .045*ripple)

    k.grid("青釉 · 长碟" if long else "青釉 · 海水碟",
           72, len(profile)-1, rim, porcelain, rough=.26)


def _loft(k, name, rows, rough):
    # 每一圈附带自己的颜色。极点由 Kitchen 焊接，切开的面皮、内壁、肉馅共用边。
    n = len(rows[0])
    tones = {p: color for row in rows for p, color in row}

    def point(u, v):
        return rows[round(v*(len(rows)-1))][round(u*n)][0]

    return k.grid(name, n, len(rows)-1, point, lambda *p: tones[p], rough=rough)


def _mouth(k, edge, center, seed, side, beef=False):
    # 从外唇卷入馅心。捏合处有两层皮，开口向上收窄，肉馅不伸进封边。
    x0, y0, z0 = center
    for r, relief in ((.96, .045), (.89, .048), (.83, .018), (.79, -.072),
                      (.76, -.125), (.72, -.095), (.68, -.031), (.61, -.01),
                      (.56, .006), (.51, .016), (.46, .036), (.41, .068),
                      (.36, .063), (.31, .06), (.26, .055), (.20, .08),
                      (.13, .085), (.07, .077), (0, .077)):
        row = []
        for (x, y, z), _ in edge:
            s = r*(1 - min(.34, max(0, z-z0-.70)*.39)*min(1, (1-r)*4))
            y, z = y0+s*(y-y0), z0+s*(z-z0)
            chop = sin(11.3*y+3.2*z+seed)*cos(14*z-3.1*y) + .53*sin(19*y-17*z+seed)
            if r > .76:
                tone = k.mix("dbb37c", "fff4d6", .82+.13*chop if r > .80 else .1)
                bump = .013*chop
            else:
                meat = ("6d311e", "cd8550") if beef else ("9b502c", "ffd29c")
                tone = k.mix(*meat, .47+.34*chop)
                fleck = sin(8.1*y+2*z+seed)*cos(5.8*z-2.6*y) + .29*chop
                if fleck > (.88 if beef else .45):
                    tone = k.mix("59762b", "d0de7a", .46+.46*chop)
                elif not beef and fleck < -.64:
                    tone = k.mix("d2af65", "f7e5aa", .58+.29*chop)
                if r == .76:
                    tone = k.mix(tone, "491c0c", .49)
                bump = .083*chop
            row.append(((x0 + s*(x-x0) + side*(relief+bump), y, z), tone))
        yield row


# 横截面从后腹绕过薄封口再回到前腹。第三项是捏褶传到这一层的强度。
_BOILED = (
    (0, 0, 0), (.77, 0, 0), (1.08, .06, 0), (1.35, .27, 0),
    (1.51, .68, 0), (1.54, 1.11, 0), (1.42, 1.54, 0),
    (1.19, 1.88, .06), (.91, 2.12, .22), (.66, 2.30, .47),
    (.54, 2.44, .74), (.50, 2.72, .83), (.49, 2.95, .97),
    (.42, 3.07, 1.), (.30, 3.10, 1.), (.20, 3.01, 1.),
    (.20, 2.84, 1.), (.21, 2.58, .88), (.13, 2.47, .76),
    (-.08, 2.40, .59), (-.45, 2.31, .46), (-.90, 2.11, .23),
    (-1.25, 1.85, .1), (-1.49, 1.45, .02), (-1.58, 1., 0),
    (-1.52, .55, 0), (-1.34, .23, 0), (-1.06, .05, 0), (-.74, 0, 0),
)


def _dumpling(k, seed, half=False):
    def section(t):
        x = 2.65*t
        center = -.31 + 1.15*t*t + .09*sin(5*t+seed)
        lift = max(0, (abs(t)-.56)/.44)**2
        # 馅向两头收圆，末梢只剩朝上翘的面皮。
        depth = (1-t*t)**.82
        height = (1-t**4)**.56*(1-.24*t*t)
        row = []
        for d, h, grip in _BOILED:
            phase = x*(5.1+.6*cos(seed)) + .48*sin(3*x+seed) + seed - 1.75*d + 1.55*h + .95*x*d
            crease = sin(phase) + .35*sin(2*phase+.46)
            wrinkle = sin(4*x+1.8*d+seed)*cos(3*h-.5*x) + .38*sin(8*x+6*h)
            pull = grip*(.23*crease+.105*sin(2*x-seed))*(1-t*t)
            y = center + depth*(d + .041*h*wrinkle + .47*(h/3.1)**5*sin(seed+2.6*t)) - pull
            z = lift + height*h*(.972+.021*wrinkle+.018*cos(seed+x)) + .21*pull
            # 斜切露馅；下沿靠近镜头，上沿退后。
            tip = max(0, 1+t*2)**2 if half else 0
            along = x + tip*(.40-.29*z+.065*sin(6*d+2*h+seed))
            skin = k.mix("e9d5ac", "fffff6", .62+.17*h+.12*wrinkle-.14*abs(t))
            speck = cos(5*x+3*h+seed)*sin(4.1*d-5*h)
            filling = k.mix("959050", "cc8755", .5+.45*sin(1.8*x+seed))
            tint = (.29+.13*speck+.06*wrinkle)*depth*exp(-((h-1.33)/.83)**2)
            tone = k.mix(skin, filling, tint)
            row.append(((along, y, z), tone))
        return row

    count = 31 if half else 62
    rows = [section(sin((i/62-.5)*pi)) for i in range(count+1)]
    if half:
        rows.extend(_mouth(k, rows[-1], (.08, -.34, 1.15), seed, 1))
    return _loft(k, "水饺 · 剖开" if half else "水饺", rows, .24)


def pork_cabbage_dumplings(k: Kitchen):
    _plate(k)
    for x, y, turn, scale, seed in (
        (-.05, .18, -.29, 1.085, 1.2), (-.13, 5.24, .09, 1.03, .32),
        (-4.69, 2.86, -2.11, .95, 4.55), (4.73, 2.71, 2.03, 1., 5.31),
        (-4.89, -2.67, 1.93, 1., 2.7), (4.85, -2.58, -2.15, .99, 3.68),
    ):
        with k.place(offset=(x, y, 0), rot=(0, 0, turn), scale=scale):
            _dumpling(k, seed)
    for x, y, turn, seed in ((-1.57, -5.89, -2.02, .7), (2.16, -5.26, -1.14, 2.8)):
        with k.place(offset=(x, y, 0), rot=(0, 0, turn), scale=1.045):
            _dumpling(k, seed, half=True)


# 南京锅贴：从贴锅的扁底绕过肉馅，到双层封边再折回前腹。
# 每点为横距、高度、捏褶强度。煎底多留几道窄带，刻出油泡与断续的焦斑。
_FRIED = (
    (-1.04, .10, 0), (-.97, .03, 0), (-.83, 0, 0), (-.67, 0, 0),
    (-.50, 0, 0), (-.36, 0, 0), (-.18, 0, 0), (0, 0, 0), (.17, 0, 0),
    (.33, 0, 0), (.48, 0, 0), (.65, 0, 0), (.82, 0, 0), (.95, .025, 0),
    (1.06, .076, 0), (1.15, .18, 0), (1.25, .42, 0), (1.27, .74, 0),
    (1.19, 1.09, .07), (.98, 1.43, .20), (.75, 1.66, .40),
    (.58, 1.84, .72), (.53, 2.08, .83), (.55, 2.31, .91),
    (.52, 2.47, 1.), (.46, 2.53, 1.), (.35, 2.51, 1.), (.29, 2.42, 1.),
    (.29, 2.21, .94), (.25, 2.02, .84), (.09, 1.91, .75), (-.22, 1.84, .57),
    (-.56, 1.73, .35), (-.87, 1.53, .16), (-1.12, 1.25, .04),
    (-1.27, .88, 0), (-1.31, .56, 0), (-1.25, .30, 0), (-1.17, .19, 0),
)


def _potsticker(k, seed, roll):
    c, s = cos(roll), sin(roll)
    # 锅贴侧卧时，弯月顺着碟面摊开；用截面最靠下的捏边确定承重点。
    seat = min(d*s+h*c for d, h, _ in _FRIED)
    def section(t):
        x = 4.56*t
        # 包好时两端都收成一个尖，沿着同一条弧线翘起。
        y0 = (1.98+.18*sin(seed))*t*t+.79*t**4 + .08*sin(5*t+seed)
        lift = (.61+.10*cos(seed))*t**6 + (.26*t*t if roll else 0)
        width = (1-t*t)**.62
        height = (1-t*t)**.49
        row = []
        for d, h, grip in _FRIED:
            # 斜捏在薄边上的一道道褶，根部略合，顶端向外张开。肚皮只留浅印。
            phase = (12*pi*t + .98*sin(8*t+seed) + .54*sin(13*t+2*seed)
                     - 2.1*d + 2.55*h + seed)
            fold = (sin(phase) + .32*sin(2*phase+.6))*(.80+.28*sin(8*t+seed))
            ripple = sin(3*x+2.63*d+seed)*cos(3.22*h-.52*x) + .42*cos(8*x+5*h)
            pinch = grip*(.18*fold+.19*sin(1.9*x+seed))
            y = width*(d + .053*d*ripple - pinch + .137*grip*sin(3*t+seed))
            z = height*(h*(.977+.027*ripple+.031*sin(2*x+seed)) + .25*pinch)
            if h < .12:
                blister = (sin(9.2*x+13*d+seed+.83*sin(8*x+3*d))
                           * cos(11.3*x-7.55*d-.71*cos(2.3*x+seed)))
                heat = (.39+.21*sin(2.6*x+seed+2*d)+.16*cos(4.2*x-5*d)
                        +.38*blister + .15*d*d + .14*ripple + .17*sin(14.8*x+17.1*d))
                tone = k.mix("ffda70", "b9530d", heat)
                z += height*.06*max(0, blister)**2
            else:
                gold = .41+.22*h+.12*ripple+.13*grip*fold
                skin = k.mix("f8b742", "fff0aa", gold)
                # 浅金薄皮在馅厚处略暗。焦色止于底边，封住的两头不会露出牛肉。
                tint = (.22+.08*sin(3*x+seed+2*h)+.08*ripple)*exp(-((h-.95)/.56)**2)
                tone = k.mix(skin, "cd852d", tint*width)
            across = y0 + c*y - s*(z-1.13*height)
            up = s*y + c*z - seat*height
            # 侧翻后薄褶在碟面压平，不让低处只悬在单个褶尖上。
            z = max(0, lift+up-(.105*height if roll else 0))
            row.append(((x, across, z), tone))
        return row

    rows = [section(t*(1+.19*(1-t*t))) for t in (i/44 for i in range(-44, 45))]
    return _loft(k, "锅贴", rows, .29)


def beef_potstickers(k: Kitchen):
    with k.place(rot=(0, 0, -.43)):
        with k.place(scale=(.945, 1.065, 1)):
            _plate(k, long=True)
        for x, y, turn, length, seed, roll in (
            (.18, 5.12, .121, .96, .5, 0),
            (.34, 2.26, .068, 1., 3.4, -2.27),
            (.045, -.68, -.025, 1.04, 4.76, 0),
            (-.28, -3.59, -.135, .97, 2.1, 0),
            (-.37, -6.50, -.195, 1.02, 5.72, -2.39),
        ):
            with k.place(offset=(x, y, 0), rot=(0, 0, turn), scale=(length, 1, 1)):
                _potsticker(k, seed, roll)
