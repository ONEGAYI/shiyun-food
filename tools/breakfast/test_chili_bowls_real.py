"""奶汤麻辣烫和红油冒菜的水线、承托及实物截面，单位为厘米。"""
from collections import Counter
from dataclasses import replace
from functools import cache
from math import cos, hypot, radians, sin
import unittest

import numpy as np

from leafy_sides import _Bed
from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


@cache
def _milk():
    return dish(Recipe("chili_bowls", "malatang", "麻辣烫"))


@cache
def _oil():
    return dish(Recipe("chili_bowls", "maocai", "冒菜"))


def _pieces(kitchen, name):
    return [part for part in kitchen.parts if part.name == name]


def _principal(part):
    points = np.array(part.verts)
    _, axes = np.linalg.eigh(np.cov(points.T))
    return (points - points.mean(axis=0)) @ axes


def _visible(kitchen, names):
    # 与手机入格机位同向，每 4 毫米取最靠近镜头的实面，排除藏在钵沿下的配料。
    angle = radians(26)
    layers = {name: _Surface() for name in (*names, "其余")}
    for part in kitchen.parts:
        points = []
        for x, y, z in part.verts:
            u, v = (x+.11*y)/hypot(1, .11), (y-.11*x)/hypot(1, .11)
            points.append((u, v*sin(angle)+z*cos(angle), 12+z*sin(angle)-v*cos(angle)))
        layers.get(part.name, layers["其余"]).add(replace(part, verts=points))
    seen = Counter()
    for i in range(-26, 27):
        for j in range(-15, 22):
            depth, name = max((layer(.4*i, .4*j), label) for label, layer in layers.items())
            if depth > 0:
                seen[name] += .16
    return seen


class ChiliBowls(unittest.TestCase):
    def test_bowls_differ_in_profile_and_broth(self):
        deep, = _pieces(_milk(), "釉碗 · 深碗")
        wide, = _pieces(_oil(), "釉碗 · 阔钵")
        ratios = [np.ptp(p.verts, axis=0)[2] / np.ptp(p.verts, axis=0)[0] for p in (deep, wide)]
        self.assertGreater(ratios[0] - ratios[1], .09)
        milk, = _pieces(_milk(), "汤底 · 麻酱奶汤")
        oil, = _pieces(_oil(), "汤底 · 冒菜红油")
        red, green, blue = np.median(milk.colors, axis=0)
        self.assertTrue(red > green > blue > 110 and green > 168)
        red, green, blue = np.median(oil.colors, axis=0)
        self.assertTrue(red > 145 and red > 3.5*green and blue < 38)
        self.assertGreater(len(_pieces(_milk(), "红油花")), 30)
        for bowl, soup in ((deep, milk), (wide, oil)):
            self.assertLess(soup.rough, .2)
            waterline = max(np.hypot(*np.asarray(soup.verts).T[:2]))
            wall = [np.hypot(x, y) for x, y, z in bowl.verts if abs(z) < .01]
            self.assertAlmostEqual(min(wall), waterline, delta=.04)

    def test_food_meets_soup_or_previous_ingredients_without_hitting_the_bowl(self):
        for make in (_milk, _oil):
            kitchen = make()
            soup, = [p for p in kitchen.parts if p.name.startswith("汤底 · ")]
            rim = max(np.hypot(*np.asarray(soup.verts).T[:2]))
            top, bed = _Surface(), _Bed()
            for part in kitchen.parts:
                if part.name.split("·")[0].strip() in RIGID:
                    continue
                x, y, z = np.array(part.verts).T
                self.assertLess(max(np.hypot(x, y)) + .40, rim, part.name)
                # 薄边可托住三角面内部，顶点也可能漏掉交叉的边。裁切重叠面，
                # 扣回 _Bed 预留的 0.01 cm 压合量，测真实空隙和穿入深度。
                raised = [(a, b, c+1.5) for a, b, c in part.verts]
                lower = ((a, c, b) for a, b, c in part.faces)
                gap = -bed.support(raised, lower)[0]-.01
                self.assertLessEqual(min(z.min(), gap), .01, part.name)
                self.assertGreater(gap, -.05, part.name)
                self.assertGreater(min(c-top(a, b) for a, b, c in part.verts), -.14, part.name)
                bed.add(replace(part, verts=raised))
                top.add(part)

    def test_main_ingredients_and_broth_show_over_the_rim_at_26_degrees(self):
        for make, areas in (
                (_milk, {"汤底 · 麻酱奶汤": 15, "红薯宽粉": 10, "肥牛卷": 9, "烫青菜": 6}),
                (_oil, {"汤底 · 冒菜红油": 28, "藕片": 14, "滑牛肉": 9, "毛肚": 8})):
            visible = _visible(make(), areas)
            for label, area in areas.items():
                self.assertGreater(visible[label], area, label)

    def test_garnishes_do_not_balance_on_remote_edges(self):
        limits = {"蒜粒椒末": .40, "葱花": .65, "小米辣圈": .85, "熟芝麻": .24}
        for make in (_milk, _oil):
            top = _Surface()
            for part in make().parts:
                if part.name.split("·")[0].strip() in RIGID:
                    continue
                if part.name in limits:
                    x, y, z = np.mean(part.verts, axis=0)
                    self.assertLess(z-max(0., top(x, y)), limits[part.name], part.name)
                top.add(part)

    def test_maocai_is_not_a_tower_balanced_on_one_slice(self):
        slices = _pieces(_oil(), "滑牛肉")
        self.assertGreaterEqual(sum(min(z for _, _, z in part.verts) < 0 for part in slices), 3)
        seeds = _pieces(_oil(), "熟芝麻")
        self.assertGreaterEqual(sum(min(z for _, _, z in part.verts) < 0 for part in seeds), 18)
        # 食材露出红汤的高度不超过钵深。
        bounds = _oil().summary()
        self.assertLess(bounds["max"][2], -bounds["min"][2])

    def test_wide_noodles_leaves_and_open_beef_rolls(self):
        noodles = _pieces(_milk(), "红薯宽粉")
        self.assertGreaterEqual(len(noodles), 3)
        for strip in noodles:
            points = np.array(strip.verts)
            self.assertGreater(np.ptp(_principal(strip)[:, 2]), 5)
            # 两处切口的整圈都应沉入汤中，不能只藏起一边。
            self.assertLess(max(points[:10, 2].max(), points[-10:, 2].max()), 0)
            # 宽粉应有展平的宽面，而非用一根粗圆面冒充。
            narrow, wide, _ = np.ptp(_principal(strip), axis=0)
            self.assertGreater(wide, 1.5)
            self.assertLess(narrow, .72*wide)
        greens = _pieces(_milk(), "烫青菜")
        self.assertGreaterEqual(len(greens), 2)
        for leaf in greens:
            self.assertGreater(np.ptp(_principal(leaf)[:, 2]), 5.)
            self.assertGreater(np.ptp(np.array(leaf.colors)[:, 1]), 90)
        rolls = _pieces(_milk(), "肥牛卷")
        self.assertGreaterEqual(len(rolls), 3)
        # 烫过的肉卷多数半浸在汤里，交错露出卷口和侧面的脂边。
        self.assertGreaterEqual(sum(min(z for _, _, z in part.verts) < 0 for part in rolls), 3)
        axes = [np.linalg.eigh(np.cov(np.array(p.verts).T))[1][:, -1] for p in rolls]
        self.assertLess(min(abs(a @ b) for a in axes for b in axes), .33)
        for roll in rolls:
            u, v, t = _principal(roll).T
            self.assertGreater(np.ptp(t), 3)
            # 沿长轴看两头，卷心留空；肉片本身有厚度和浅脂边。
            for end in (t, -t):
                ring = end > end.max() - .23
                radius = np.hypot(u[ring] - u[ring].mean(), v[ring] - v[ring].mean())
                self.assertGreater(radius.min(), .22)
            self.assertGreater(np.ptp(np.array(roll.colors)[:, 1]), 85)

    def test_lotus_slices_have_real_through_holes_beside_beef_and_tripe(self):
        lotus = _pieces(_oil(), "藕片")
        self.assertGreaterEqual(len(lotus), 2)
        for root in lotus:
            thick, short, long = np.ptp(_principal(root), axis=0)
            self.assertTrue(.20 < thick < .65 and 4.6 < short < 6.8 and long < 7.2)
            # 闭合薄片的欧拉示性数为 2−2g。贴黑点、盲孔或缺壁都不能通过。
            edges = Counter(tuple(sorted((i, j))) for f in root.faces
                            for i, j in zip(f, f[1:] + f[:1]))
            self.assertEqual(set(edges.values()), {2})
            chi = len(root.verts) - len(edges) + len(root.faces)
            self.assertTrue(7 <= (2-chi)/2 <= 10)
        for name, count in (("毛肚", 2), ("滑牛肉", 4)):
            pieces = _pieces(_oil(), name)
            self.assertGreaterEqual(len(pieces), count)
            for piece in pieces:
                thick, width, length = np.ptp(_principal(piece), axis=0)
                self.assertTrue(.25 < thick < .55*length and length > 3. and width > 1.2)
                self.assertGreater(np.ptp(np.array(piece.colors)[:, 1]), 55)


if __name__ == "__main__":
    unittest.main()
