"""果切的断面、叠放与牛奶燕麦粥的浸料深度，单位厘米。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _span(p):
    points = np.array(p.verts)
    axes = np.linalg.svd(points-points.mean(0), full_matrices=False)[2]
    return np.ptp(points @ axes.T, axis=0)


class FruitPlatter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k = dish(Recipe("fruit_oats", "fruit_platter", "水果拼盘"))

    def test_fruit_touches_the_plate_or_previous_slices(self):
        plate, = _parts(self.k, "青釉 · 果盘")
        top = _Surface()
        top.add(plate)
        radius = np.max(plate.verts, axis=0)[0]
        for p in self.k.parts:
            if p.name in ("西瓜", "猕猴桃", "橙片", "葡萄"):
                gap = min(z-top(x, y) for x, y, z in p.verts)
                self.assertTrue(-.08 < gap < .02, (p.name, gap))
                self.assertLess(np.linalg.norm(np.array(p.verts)[:, :2], axis=1).max(), radius-.5)
                top.add(p)
            elif p.name == "橙瓣":
                top.add(p)

    def test_fruit_stays_in_the_flat_well_during_serving(self):
        plate, = _parts(self.k, "青釉 · 果盘")
        x, y, z = np.array(plate.verts).T
        rings = np.hypot(x[z == 0], y[z == 0])
        # 取平底外圈弦心而不是外接圆，两轴最大滑移的合长覆盖任意端盘方向。
        sides = np.count_nonzero(np.isclose(rings, rings.max()))
        flat = rings.max()*np.cos(np.pi/sides)
        drift = np.ptp(x)*np.hypot(.014, .0105)
        for p in self.k.parts:
            if p is plate:
                continue
            with self.subTest(food=p.name):
                x, y, z = np.array(p.verts).T
                self.assertGreaterEqual(z.min(), -1e-7)
                self.assertLess(np.hypot(x, y).max()+drift, flat)

    def test_watermelon_flesh_fades_to_white_before_the_green_rind(self):
        melon = _parts(self.k, "西瓜")
        self.assertGreaterEqual(len(melon), 3)
        for p in melon:
            r, g, b = np.array(p.colors).T
            radius = np.linalg.norm(np.array(p.verts)[:, :2], axis=1)
            flesh = radius[(r > 205) & (g < 126)]
            pith = radius[(r > 192) & (g > 194) & (b > 136)]
            skin = radius[(g > r+28) & (g > b+25)]
            self.assertGreater(np.ptp(flesh), 4)
            self.assertTrue(flesh.max() < pith.mean() < skin.mean())
            self.assertGreater(np.ptp(p.verts, axis=0)[2], 1.4)

    def test_kiwi_seed_ring_orange_segments_and_bunched_grapes(self):
        kiwis = _parts(self.k, "猕猴桃")
        seeds = _parts(self.k, "猕猴桃籽")
        self.assertGreaterEqual(len(kiwis), 3)
        for p in kiwis:
            length, width, height = _span(p)
            self.assertTrue(3.4 < width < 5.3 and height < .85)
            r, g, b = np.array(p.colors).T
            self.assertTrue(np.any(g > r+28) and np.any((g > 210) & (b > 145)))
            center = np.mean(p.verts, axis=0)
            ring = [s for s in seeds if np.linalg.norm(np.mean(s.verts, axis=0)-center) < length*.36]
            self.assertGreater(len(ring), 12)
        slices = _parts(self.k, "橙片")
        self.assertGreaterEqual(len(slices), 2)
        wedges = _parts(self.k, "橙瓣")
        self.assertGreaterEqual(len(wedges), 4*len(slices))
        for p in wedges:
            self.assertGreater(_span(p)[0], 1.9)
            self.assertGreater(np.ptp(p.colors, axis=0)[1], 45)
        grapes = _parts(self.k, "葡萄")
        self.assertGreaterEqual(len(grapes), 9)
        self.assertGreater(np.ptp([np.mean(p.verts, axis=0)[2] for p in grapes]), 1.1)
        orange_edges = np.vstack([p.verts for p in slices])
        for p in grapes:
            self.assertTrue(1.35 < _span(p).min() <= _span(p).max() < 2.7)
            # 反查橙皮的棱角，防止其落在两颗采样点之间而插进葡萄。
            center = np.mean(p.verts, axis=0)
            radius = np.linalg.norm(p.verts-center, axis=1).min()
            self.assertGreater(np.linalg.norm(orange_edges-center, axis=1).min(), radius-.035)


class Oatmeal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.k = dish(Recipe("fruit_oats", "oatmeal", "燕麦碗"))
        cls.porridge, = _parts(cls.k, "米糜 · 牛奶燕麦粥")
        cls.level = _Surface()
        cls.level.add(cls.porridge)

    def test_cooked_flakes_partly_submerged_across_the_wide_bowl(self):
        bowl, = _parts(self.k, "釉碗 · 燕麦碗")
        diameter, _, height = np.ptp(bowl.verts, axis=0)
        self.assertGreater(diameter, 2.25*height)
        surface = np.array(self.porridge.verts)
        outer = surface[np.linalg.norm(surface[:, :2], axis=1).argmax()]
        self.assertLess(np.linalg.norm(np.array(bowl.verts)-outer, axis=1).min(), .03)
        self.assertTrue(.36 < np.max(bowl.verts, axis=0)[2]-outer[2] < 1.15)
        self.assertGreater(np.ptp(surface[:, 2]), .26)
        quadrants = [0]*4
        for p in _parts(self.k, "米糜 · 软燕麦片"):
            gap = [z-self.level(x, y) for x, y, z in p.verts]
            self.assertTrue(-.3 < min(gap) < 0 < max(gap) < .29)
            length, width, thick = _span(p)
            self.assertTrue(.5 < length < 1.35 and thick < .34 and width < length)
            x, y, _ = np.mean(p.verts, axis=0)
            quadrants[int(x > 0) + 2*int(y > 0)] += 1
        self.assertGreater(min(quadrants), 15)

    def test_red_skin_on_the_apple_fan_and_furrows_in_the_walnuts(self):
        apples = _parts(self.k, "苹果片")
        nuts = _parts(self.k, "核桃仁")
        self.assertGreaterEqual(len(apples), 3)
        self.assertGreaterEqual(len(nuts), 4)
        for p in apples+nuts:
            gap = [z-self.level(x, y) for x, y, z in p.verts]
            self.assertTrue(-.55 < min(gap) < 0 < .45 < max(gap))
            r, g, b = np.array(p.colors).T
            if p.name == "苹果片":
                length, width, height = _span(p)
                self.assertTrue(length > 5 and width > 1.9 and height < 1.1)
                self.assertTrue(np.any(r > g+89) and np.any((g > 213) & (b > 171)))
                # 朝前的浅色切面还须朝上见光，不能只从低机位看到暗面和红皮。
                cut = np.array(p.faces)[(g[np.array(p.faces)] > 210).all(axis=1)]
                a, b, c = np.array(p.verts)[cut].transpose(1, 0, 2)
                norm = np.cross(b-a, c-a)
                self.assertGreater(norm[norm[:, 1] < 0, 2].sum()/2, 2.)
            else:
                self.assertGreater(_span(p)[0], 1.28)
                self.assertGreater(np.ptp(g), 68)

    def test_middle_of_each_apple_cut_meets_the_thick_porridge(self):
        for p in _parts(self.k, "苹果片"):
            points = np.array(p.verts)
            centered = points-points.mean(0)
            axis = np.linalg.svd(centered, full_matrices=False)[2][0]
            middle = points[abs(centered @ axis) < .58]
            self.assertLess(min(z-self.level(x, y) for x, y, z in middle), .01)
