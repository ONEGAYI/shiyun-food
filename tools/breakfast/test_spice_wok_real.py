"""量麻辣香锅的镂空刀口、承托、端盘余量和低机位下仍能看到的主料。"""
from collections import Counter
from dataclasses import replace
from math import cos, hypot, radians, sin
import unittest

import numpy as np

import recipes
from leafy_sides import _Bed
from noodler import _Surface
from tray_mesh import RIGID


def _portions(k):
    attached = {"虾眼", "额剑", "短虾须", "虾脚", "尾扇", "分枝", "花蕾"}
    groups = []
    for part in k.parts:
        if part.name.split("·")[0].strip() in RIGID:
            continue
        if part.name not in attached:
            groups.append([])
        groups[-1].append(part)
    return groups


class SpiceWok(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pan = recipes.dish(recipes.Recipe("spice_wok", "mala_pot", "麻辣香锅"))

    def test_shallow_dry_pan_has_two_fixed_open_handles_and_room_to_slide(self):
        fixed = [p for p in self.pan.parts if p.name.split("·")[0].strip() in RIGID]
        self.assertCountEqual([p.name for p in fixed], ["青釉 · 双耳干锅", "青釉 · 锅耳", "青釉 · 锅耳"])
        body, left, right = fixed
        rim = max(hypot(x, y) for x, y, _ in body.verts)
        floor = max(hypot(x, y) for x, y, z in body.verts if z == 0.)
        self.assertLess(max(z for x, y, z in body.verts), .3*rim)
        for sign, ear in ((-1, left), (1, right)):
            self.assertGreater(min(sign*x for x, y, z in ear.verts if abs(y) < 1.3), rim+1.)
            for edge in (-1, 1):
                self.assertLess(min(hypot(x, y) for x, y, z in ear.verts if y*edge > 1.5), rim)
        width = max(x for x, _, _ in right.verts)-min(x for x, _, _ in left.verts)
        food = [p for portion in _portions(self.pan) for p in portion]
        reach = max(hypot(x, y) for p in food for x, y, z in p.verts)
        self.assertLess(reach+width*hypot(.014, .0105), .998*floor)
        # 不允许把整片汤面改个活动部件名藏在菜下面。
        self.assertLess(max(np.ptp(p.verts, axis=0).max() for p in food), .86*rim)

    def test_food_rests_on_floor_or_previous_portions(self):
        bed, surface = _Bed(), _Surface()
        for portion in _portions(self.pan):
            lift = max(bed.support(p.verts, ((a, c, b) for a, b, c in p.faces))[0]
                       for p in portion)
            self.assertTrue(-.022 < lift < .04, (portion[0].name, lift))
            # 只沿一条边擦过下层的细枝会把一整段辣椒架空，必须还有邻近的实面。
            nearby = min(z-max(0., surface(x, y)) for p in portion for x, y, z in p.verts)
            self.assertLess(nearby, .48, (portion[0].name, nearby))
            # 小料不可只靠边尖挂在虾须上；重心下方也要有菜托着。
            item = portion[0]
            if item.name in ("白芝麻", "花椒", "蒜瓣"):
                x, y, z = np.mean(item.verts, axis=0)
                self.assertLess(z-max(0., surface(x, y)), .70 if item.name == "蒜瓣" else .24,
                                (item.name, x, y, z))
            for p in portion:
                bed.add(p)
                surface.add(p)
        heights = [surface(x/3, y/3) for x in range(-23, 24)
                   for y in range(-23, 24) if hypot(x, y) < 23]
        self.assertGreater(np.mean(np.array(heights) > 0), .8)
        self.assertGreater(np.median(heights), 2.)
        self.assertLess(self.pan.summary()["max"][2], 7.5)

    def test_lotus_slices_have_thin_cut_faces_and_real_open_channels(self):
        slices = [p for p in self.pan.parts if p.name == "藕片"]
        self.assertGreaterEqual(len(slices), 3)
        for p in slices:
            edges = Counter((a, b) for f in p.faces for a, b in zip(f, f[1:]+f[:1]))
            self.assertTrue(all(n == edges[b, a] == 1 for (a, b), n in edges.items()))
            # 以闭合网格的欧拉示性数计穿孔，不能用褐色圆点替代。
            chi = len(p.verts)-len(edges)//2+len(p.faces)
            self.assertIn(1-chi/2, (7, 9))
            _, axes = np.linalg.eigh(np.cov(np.array(p.verts).T))
            thickness, minor, major = np.ptp(p.verts @ axes, axis=0)
            self.assertTrue(.25 < thickness < .23*major and 3.2 < minor <= 5.8)
            self.assertGreater(np.ptp(p.colors, axis=0)[1], 72.)

    def test_ingredients_stay_visible_in_the_low_view(self):
        # 按手机低机位投影，逐格比较最前面的实面；被遮住的主料不能算在内。
        angle = radians(26)
        limits = {"带头对虾": 12., "藕片": 8., "花蕾": 4., "干辣椒段": 3.}
        layers = {name: _Surface() for name in (*limits, "余料与锅")}
        for p in self.pan.parts:
            points = []
            for x, y, z in p.verts:
                u, v = (x+.11*y)/hypot(1., .11), (y-.11*x)/hypot(1., .11)
                points.append((u, v*sin(angle)+z*cos(angle), 12+z*sin(angle)-v*cos(angle)))
            layers.get(p.name, layers["余料与锅"]).add(replace(p, verts=points))
        visible = Counter()
        for x in range(-34, 35):
            for y in range(-19, 39):
                depth, name = max((layer(x/4, y/4), name) for name, layer in layers.items())
                if depth > 0:
                    visible[name] += 1/16
        for name, area in limits.items():
            self.assertGreater(visible[name], area, name)
            self.assertTrue(all(p.rough < .28 for p in self.pan.parts if p.name == name))


if __name__ == "__main__":
    unittest.main()
