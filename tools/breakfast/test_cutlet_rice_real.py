"""从实模量鸡排断面、酱汁与落座，长度单位厘米。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


class CutletRice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.curry = dish(Recipe("cutlet_rice", "curry_cutlet_rice", "咖喱鸡排饭"))
        cls.glazed = dish(Recipe("cutlet_rice", "teriyaki_rice", "照烧鸡腿饭"))

    def test_soft_rice_and_rim_clearance_at_maximum_drift(self):
        for k, china in ((self.curry, "青釉 · 碟"), (self.glazed, "青釉 · 碗")):
            with self.subTest(china=china):
                vessel, = _parts(k, china)
                bed, = _parts(k, "饭心")
                surface = _Surface()
                surface.add(bed)
                grains = _parts(k, "米粒")
                peaks = [max(z - surface(x, y) for x, y, z in p.verts) for p in grains]
                self.assertGreater(len(peaks), 100)
                self.assertTrue(.014 < np.median(peaks) < .064)
                self.assertLess(np.quantile(peaks, .9), .10)

                meridian = [(x, z) for x, y, z in reversed(vessel.verts) if x >= 0 and y == 0]
                radius, level = np.array(meridian[:np.argmax([z for _, z in meridian])+1]).T
                food = np.vstack([p.verts for p in k.parts if p.name.split("·")[0].strip() not in RIGID])
                x, y, z = food.T
                drift = np.ptp(np.asarray(vessel.verts)[:, 0])*np.hypot(.014, .0105)
                reach = (np.hypot(x, y)+drift)/np.cos(np.pi/64)
                self.assertLess(max(reach), max(radius))
                self.assertGreaterEqual(min(z-np.interp(reach, radius, level)), -1e-6)
                self.assertLess(abs(min(z)-level[0]), .02)

    def test_curry_holds_partly_submerged_vegetables(self):
        sauce, = _parts(self.curry, "酱汁底 · 咖喱")
        self.assertGreater(np.ptp(sauce.verts, axis=0)[0], 14)
        self.assertLess(sauce.rough, .3)
        top = _Surface()
        top.add(sauce)
        for name in ("土豆块", "胡萝卜块"):
            pieces = _parts(self.curry, name)
            self.assertGreaterEqual(len(pieces), 3)
            for p in pieces:
                gap = [z-top(x, y) for x, y, z in p.verts]
                self.assertLess(min(gap), -.2)
                self.assertGreater(max(gap), .15)

    def test_cutlets_show_a_thick_white_core_inside_crisp_shells(self):
        cuts = _parts(self.curry, "炸鸡排")
        self.assertGreaterEqual(len(cuts), 5)
        self.assertGreater(np.ptp([np.ptp(p.verts, axis=0)[:2].max() for p in cuts]), 1.6)
        for p in cuts:
            v = np.asarray(p.verts)
            r, g, b = np.asarray(p.colors).T
            pale = (g > 170) & (b > 124)
            gold = (r-g > 42) & (g-b > 37)
            self.assertGreater(pale.mean(), .15)
            self.assertGreater(gold.mean(), .32)
            self.assertGreater(np.ptp(v[pale, 2]), .85)
            self.assertGreater(max(v[gold, 2]), max(v[pale, 2]))
            self.assertGreater(np.ptp(g[gold]), 70)
            self.assertGreater(p.rough, .32)

    def test_glazed_thigh_has_seared_skin_over_sliced_meat(self):
        cuts = _parts(self.glazed, "照烧腿肉")
        self.assertGreaterEqual(len(cuts), 4)
        self.assertGreaterEqual(len(_parts(self.glazed, "菜心")), 1)
        self.assertGreaterEqual(len(_parts(self.glazed, "白芝麻")), 12)
        for p in cuts:
            v = np.asarray(p.verts)
            r, g, b = np.asarray(p.colors).T
            meat = (g > 126) & (b > 85)
            skin = (r-g > 48) & (b < 58) & (v[:, 2] > np.mean(v[:, 2]))
            self.assertGreater(meat.mean(), .12)
            self.assertGreater(skin.mean(), .18)
            self.assertGreater(np.mean(v[skin, 2])-np.mean(v[meat, 2]), .34)
            self.assertGreater(np.ptp(r[skin]), 85)
            self.assertLess(p.rough, .23)

    def test_bok_choy_stalks_rest_on_rice(self):
        rice = _Surface()
        for p in self.glazed.parts:
            if p.name in ("饭心", "米粒"):
                rice.add(p)
        leaves = _parts(self.glazed, "外叶")
        self.assertGreaterEqual(len(leaves), 2)
        for p in leaves:
            # 菜根附近的厚叶帮不能靠另一头的叶尖架在鸡腿上。
            x0, y0, _ = p.verts[0]
            gap = min(z-rice(x, y) for x, y, z in p.verts if np.hypot(x-x0, y-y0) < 1.2)
            self.assertTrue(-.18 < gap < .2, gap)

    def test_chicken_and_crumbs_rest_on_food_not_air(self):
        for k in (self.curry, self.glazed):
            top = _Surface()
            for p in k.parts:
                if p.name in ("炸鸡排", "照烧腿肉", "白芝麻", "酥糠", "福神渍"):
                    gap = min(z-top(x, y) for x, y, z in p.verts)
                    self.assertTrue(-.27 < gap <= .001, (p.name, gap))
                if p.name.split("·")[0].strip() not in RIGID or p.name == "酱汁底 · 咖喱":
                    top.add(p)


if __name__ == "__main__":
    unittest.main()
