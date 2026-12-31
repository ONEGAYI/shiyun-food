"""玻璃杯挂液、鲜橙的切口与碗装甜品的浸入深度，单位厘米。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _radius(points):
    return np.linalg.norm(points[:, :2], axis=1)


class FreshTreats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.milk = dish(Recipe("fresh_treats", "milk", "牛奶"))
        cls.juice = dish(Recipe("fresh_treats", "orange_juice", "鲜榨橙汁"))
        cls.dessert = dish(Recipe("fresh_treats", "mango_pomelo", "杨枝甘露"))

    def test_glasses_rest_on_their_saucers_and_follow_the_fill_line(self):
        heights = []
        for k, name in ((self.milk, "牛奶"), (self.juice, "鲜榨橙汁")):
            plate, = _parts(k, "青釉 · 碟")
            glass, = _parts(k, name+" · 玻璃杯")
            liquid, = _parts(k, name+" · 液体")
            saucer, cup, drink = (np.array(p.verts) for p in (plate, glass, liquid))
            foot = cup[cup[:, 2] == cup[:, 2].min()]
            self.assertAlmostEqual(foot[0, 2], saucer[_radius(saucer) <= _radius(foot).max(), 2].max())
            self.assertGreater(drink[:, 2].min()-foot[0, 2], .4)
            rim, line = cup[:, 2].max(), drink[:, 2].max()
            self.assertTrue(.38 < rim-line < 1.1)
            self.assertAlmostEqual(_radius(cup[cup[:, 2] == line]).min(), _radius(drink).max())
            self.assertLess(glass.rough, .2)
            heights.append(rim)
        self.assertGreater(heights[1]-heights[0], 1.4)

    def test_milk_has_a_clean_center_and_fine_bubbles_at_the_edge(self):
        milk, = _parts(self.milk, "牛奶 · 液体")
        self.assertGreater(np.min(np.mean(milk.colors, axis=0)), 216)
        bubbles = _parts(self.milk, "牛奶 · 细泡")
        self.assertGreater(len(bubbles), 20)
        level = np.median(np.array(milk.verts)[:, 2])
        radius = _radius(np.array(milk.verts)).max()
        for p in bubbles:
            pts = np.array(p.verts)
            self.assertTrue(pts[:, 2].min() <= level < pts[:, 2].max())
            self.assertTrue(.67*radius < _radius(pts).min() < _radius(pts).max() < radius)
            self.assertLess(np.ptp(pts[:, 0]), .30)

    def test_orange_peel_is_seated_on_rim_and_pulp_breaks_the_surface(self):
        juice, = _parts(self.juice, "鲜榨橙汁 · 液体")
        glass, = _parts(self.juice, "鲜榨橙汁 · 玻璃杯")
        peel, = _parts(self.juice, "鲜榨橙汁 · 橙皮")
        rind = np.array(peel.verts)
        rim = np.max(glass.verts, axis=0)[2]
        self.assertTrue(rind[:, 2].min() < rim < rind[:, 2].max()-1.8)
        support = _Surface()
        support.add(glass)
        gaps = [z-support(x, y) for x, y, z in rind]
        self.assertTrue(-.23 < min(gaps) < .01)
        self.assertGreater(np.ptp(rind[:, 0]), 4.5)
        red, green, blue = np.mean(juice.colors, axis=0)
        self.assertTrue(red > 230 and red-green > 32 and green-blue > 76)
        wedges = _parts(self.juice, "鲜榨橙汁 · 橙瓣")
        self.assertGreaterEqual(len(wedges), 5)
        for p in wedges:
            self.assertGreater(np.ptp(p.verts, axis=0).max(), 1.35)
            self.assertGreater(np.ptp(p.colors, axis=0)[1], 40)
        pulp = _parts(self.juice, "橙肉")
        self.assertGreater(len(pulp), 14)
        level = np.median(np.array(juice.verts)[:, 2])
        for p in pulp:
            pts = np.array(p.verts)
            self.assertTrue(pts[:, 2].min() < level < pts[:, 2].max())
            self.assertLess(_radius(pts).max()+.35, _radius(np.array(juice.verts)).max())

    def test_mango_cut_faces_pomelo_sacs_and_small_sago_in_a_shallow_bowl(self):
        bowl, = _parts(self.dessert, "杨枝甘露 · 瓷碗")
        cream, = _parts(self.dessert, "杨枝甘露 · 芒果椰浆")
        radius = _radius(np.array(cream.verts)).max()
        self.assertGreater(2*radius, 2.1*np.ptp(bowl.verts, axis=0)[2])
        level = np.median(np.array(cream.verts)[:, 2])
        self.assertTrue(.4 < np.max(bowl.verts, axis=0)[2]-level < 1.25)
        clusters = _parts(self.dessert, "西柚瓣")
        self.assertGreaterEqual(len(clusters), 3)
        support = _Surface()
        for p in clusters:
            support.add(p)
            xyz = np.array(p.verts)
            self.assertTrue(xyz[:, 2].min() < level < xyz[:, 2].max())
            self.assertGreater(np.ptp(xyz[:, :2], axis=0).max(), 1.6)
        for name, count in (("芒果丁", 7), ("西柚囊粒", 32), ("小西米", 55)):
            parts = _parts(self.dessert, name)
            self.assertGreaterEqual(len(parts), count)
            for p in parts:
                xyz = np.array(p.verts)
                self.assertLess(_radius(xyz).max()+.34, radius)
                if name == "西柚囊粒":
                    self.assertGreater(xyz[:, 2].max(), level)
                    self.assertLess(min(z-support(x, y) for x, y, z in xyz), 0.)
                else:
                    self.assertTrue(xyz[:, 2].min() < level < xyz[:, 2].max())
                spans = np.ptp(xyz, axis=0)
                r, g, b = np.mean(p.colors, axis=0)
                if name == "芒果丁":
                    self.assertGreater(min(spans), .98)
                    self.assertTrue(r > g+30 and g > b+80)
                elif name == "西柚囊粒":
                    # 斜卧的囊粒沿自身长轴取长宽比，而非用世界轴外接框。
                    basis = np.linalg.svd(xyz-xyz.mean(0), full_matrices=False)[2]
                    length, _, width = np.ptp(xyz @ basis.T, axis=0)
                    self.assertGreater(length, width*1.5)
                    self.assertTrue(r > g+40 and b > 75)
                else:
                    self.assertTrue(.18 < spans.min() <= spans.max() < .49)
                    self.assertGreater(g, 178)
