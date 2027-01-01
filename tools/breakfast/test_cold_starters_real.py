"""凉菜的实际断面、弯曲薄片和落盘接触，单位为厘米。"""
from collections import Counter
from functools import cache
from math import hypot
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from test_leafy_sides_real import _gap
from test_wok_favorites_real import _has_fold, _pierced
from tray_mesh import RIGID


CUCUMBER = Recipe("cold_starters", "smashed_cucumber", "拍黄瓜")
WOOD_EAR = Recipe("cold_starters", "wood_ear_salad", "凉拌木耳")


@cache
def _plate(recipe):
    return dish(recipe)


def _parts(recipe, name):
    return [p for p in _plate(recipe).parts if p.name == name]


def _span(p):
    angles = np.linspace(0, np.pi, 60, endpoint=False)
    spans = np.ptp(np.asarray(p.verts)[:, :2] @ [np.cos(angles), np.sin(angles)], axis=0)
    return spans.max(), spans.min()


def _thickness(p):
    # 体积除以单面面积，卷起的薄耳不能按包围盒的高度来量厚度。
    a, b, c = np.asarray(p.verts)[p.faces].transpose(1, 0, 2)
    n = np.cross(b-a, c-a)
    return 2*np.sum(a*n)/(3*np.linalg.norm(n, axis=1).sum())


class ColdStarters(unittest.TestCase):
    def test_smashed_wedges_have_skin_and_indented_torn_flesh(self):
        pieces = _parts(CUCUMBER, "拍裂瓜块")
        self.assertGreaterEqual(len(pieces), 18)
        lengths, widths = np.array([_span(p) for p in pieces]).T
        self.assertTrue(3 < np.median(lengths) < 5 and 1.6 < np.median(widths) < 3.2)
        self.assertGreater(np.ptp(widths), .75)
        for p in pieces:
            self.assertGreater(_thickness(p), .43)
            r, g, b = np.asarray(p.colors).T
            self.assertGreater(np.mean((r < 65) & (g > r+25)), .16)
            self.assertGreater(np.mean((r > 152) & (g > 176) & (g > b+50)), .16)
            # 裂口的两壁相向。沿外法线看，必须有明显凹向瓜心的面，不是圆柱斜切片。
            a, b, c = np.asarray(p.verts)[p.faces].transpose(1, 0, 2)
            n = np.cross(b-a, c-a)
            hollow = np.sum((np.mean(p.verts, axis=0)-a)*n, axis=1)
            self.assertGreater(np.sum(hollow > .05*np.linalg.norm(n, axis=1)), 3)
            self.assertLess(p.rough, .26)

    def test_seeds_are_pale_slivers_seated_on_exposed_cores(self):
        seeds = _parts(CUCUMBER, "瓜籽")
        self.assertGreaterEqual(len(seeds), 16)
        flesh = _Surface()
        for p in _parts(CUCUMBER, "拍裂瓜块"):
            flesh.add(p)
        for p in seeds:
            length, width = _span(p)
            self.assertTrue(.26 < length < .66 and length > 1.65*width)
            r, g, b = np.median(p.colors, axis=0)
            self.assertTrue(r > 170 and g > 181 and 64 < b < g)
            self.assertLess(min(abs(z-flesh(x, y)) for x, y, z in p.verts), .045)

    def test_ears_are_thin_folded_and_have_lighter_ruffled_edges(self):
        ears = _parts(WOOD_EAR, "卷边木耳")
        self.assertGreaterEqual(len(ears), 17)
        self.assertTrue(2.6 < np.median([_span(p)[0] for p in ears]) < 4.9)
        self.assertGreaterEqual(sum(_has_fold(p) for p in ears), len(ears)//2)
        turned = 0
        for p in ears:
            self.assertTrue(.04 < _thickness(p) < .18)
            self.assertLess(p.rough, .24)
            r, g, b = np.asarray(p.colors).T
            self.assertGreater(np.mean((r < 65) & (g < 47) & (b < 44)), .36)
            edge = (r > 100) & (r > 1.3*g)
            self.assertGreater(edge.sum(), 10)
            z = np.asarray(p.verts)[:, 2]
            self.assertGreater(np.ptp(z[edge]), .55)
            # 除了开口朝上的耳兜，也有翻扣着的耳片，薄边低于深色厚根。
            turned += np.median(z[r < 65]) > np.median(z[edge])+.1
        self.assertGreaterEqual(turned, 3)

    def test_purple_onion_arcs_and_green_sprigs_break_up_the_dark_ears(self):
        onions = _parts(WOOD_EAR, "紫洋葱弧")
        self.assertGreaterEqual(len(onions), 8)
        for p in onions:
            length, width = _span(p)
            self.assertGreater(length, 2.5)
            self.assertTrue(.62 < width < length*.66)
            self.assertLess(_thickness(p), .31)
            r, g, b = np.asarray(p.colors).T
            self.assertGreater(np.mean((r > g+50) & (b > g+25)), .18)
            self.assertGreater(np.mean((r > 195) & (g > 170) & (b > 130)), .2)
        for name in ("香菜梗", "香菜叶"):
            herbs = _parts(WOOD_EAR, name)
            self.assertGreaterEqual(len(herbs), 5)
            r, g, b = np.median(np.vstack([p.colors for p in herbs]), axis=0)
            self.assertGreater(g-max(r, b), 29)

    def test_chopped_garlic_chilli_rings_and_a_shallow_pool_of_dressing(self):
        for recipe in (CUCUMBER, WOOD_EAR):
            with self.subTest(dish=recipe.name):
                pool, = [p for p in _plate(recipe).parts if p.name.startswith("酱汁底 · ")]
                self.assertIn(pool.name.split(" · ")[0], RIGID)
                self.assertAlmostEqual(min(z for x, y, z in pool.verts), 0.)
                self.assertTrue(.03 < max(z for x, y, z in pool.verts) < .1)
                self.assertLess(pool.rough, .2)
                garlic = _parts(recipe, "蒜蓉")
                self.assertGreaterEqual(len(garlic), 35 if recipe == CUCUMBER else 12)
                self.assertTrue(.21 < np.median([_span(p)[0] for p in garlic]) < .6)
                peppers = _parts(recipe, "小米辣圈")
                self.assertGreaterEqual(len(peppers), 6)
                for p in peppers:
                    self.assertEqual(2*len(p.verts), len(p.faces))
                    r, g, _ = np.median(p.colors, axis=0)
                    self.assertGreater(r-g, 100)

    def test_each_solid_rests_on_plate_or_food_and_can_slide_clear_of_rim(self):
        for recipe in (CUCUMBER, WOOD_EAR):
            with self.subTest(dish=recipe.name):
                k = _plate(recipe)
                plate, = _parts(recipe, "青釉 · 碟")
                flat = max(hypot(x, y) for x, y, z in plate.verts if z == 0)*np.cos(np.pi/64)
                travel = np.ptp(plate.verts, axis=0)[0]*hypot(.014, .0105)
                surface, bed = _Surface(), []
                for i, p in enumerate(k.parts):
                    reach = max(hypot(x, y) for x, y, z in p.verts)
                    if p.name.startswith("酱汁底"):
                        self.assertLess(reach, flat)
                    if p.name.split(" · ")[0] in RIGID:
                        continue
                    self.assertLess(reach+travel, flat, (i, p.name))
                    edges = Counter((a, b) for f in p.faces for a, b in zip(f, f[1:]+f[:1]))
                    self.assertTrue(all(n == edges[b, a] == 1 for (a, b), n in edges.items()), (i, p.name))
                    self.assertFalse(_pierced(p), (i, p.name))
                    gap = _gap(p, surface, bed)
                    self.assertTrue(-.02 <= gap <= .02, (i, p.name, gap))
                    surface.add(p)
                    bed.extend(p.verts)
                self.assertGreater(np.ptp(bed, axis=0)[:2].min(), 12.)
                self.assertTrue(2.5 < np.max(bed, axis=0)[2] < 6.8)


if __name__ == "__main__":
    unittest.main()
