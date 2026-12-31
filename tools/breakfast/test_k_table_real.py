"""石锅拌饭和韩式炒年糕：锅壁、承托、配菜分区和年糕切口。单位为厘米。"""
from dataclasses import replace
from math import hypot
import unittest

import numpy as np

from leafy_sides import _Bed
from noodler import _Surface
from recipes import Recipe, dish
from test_chili_bowls_real import _pieces, _principal, _visible
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID, from_kitchen, refine_tops


class KoreanTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rice = dish(Recipe("k_table", "bibimbap", "石锅拌饭"))
        cls.cakes = dish(Recipe("k_table", "tteokbokki", "韩式炒年糕"))

    def test_food_clears_inner_wall_at_full_slide(self):
        for k in self.rice, self.cakes:
            bowl = k.parts[0]
            profile = [(x, z) for x, y, z in reversed(bowl.verts) if x >= 0 and y == 0]
            r, h = np.array(profile[:1+np.argmax([z for x, z in profile])]).T
            food = np.vstack([p.verts for p in k.parts if p.name.split(" · ")[0] not in RIGID])
            slide = hypot(.014, .0105)*np.ptp(np.vstack([p.verts for p in k.parts]), axis=0).max()
            d = (np.hypot(*food.T[:2])+slide)/np.cos(np.pi/64)
            self.assertLess(d.max(), r.max())
            self.assertGreaterEqual(min(food[:, 2]-np.interp(d, r, h)), -1e-5)
            if k is self.rice:
                self.assertAlmostEqual(food[:, 2].min(), h[0], places=4)
            _, faces = refine_tops(*from_kitchen(k))
            self.assertLessEqual(len(faces), 50000)

    def test_ingredients_rest_on_food_or_dip_into_sauce(self):
        for k in self.rice, self.cakes:
            bed = _Bed()
            for part in k.parts:
                if part.name.split(" · ")[0] in RIGID:
                    continue
                xyz = [(x, y, z+2) for x, y, z in part.verts]
                if part.name not in ("饭心", "米粒"):
                    lo = ((a, c, b) for a, b, c in part.faces)
                    gap = -bed.support(xyz, lo)[0]-.01
                    self.assertGreater(gap, -.05, part.name)
                    if k is self.cakes:
                        gap = min(gap, min(z for x, y, z in part.verts))
                    self.assertLess(gap, .025, part.name)
                bed.add(replace(part, verts=xyz))

    def test_stone_lip_and_separate_fans_of_toppings(self):
        pot, = _pieces(self.rice, "釉碗 · 黑石锅")
        x, y, z = np.asarray(pot.verts).T
        self.assertGreater(np.ptp(z), 5)
        self.assertGreater(np.ptp(np.hypot(x, y)[z > z.max()-.25]), .75)
        self.assertLess(np.median(pot.colors), 68)
        self.assertGreater(np.std(pot.colors), 9)
        positions = []
        for name in ("胡萝卜丝", "菠菜", "黄豆芽", "烤牛肉"):
            portions = _pieces(self.rice, name)
            self.assertGreaterEqual(len(portions), 8)
            center = np.mean(np.vstack([p.verts for p in portions]), axis=0)[:2]
            self.assertGreater(hypot(*center), 3.6, name)
            for other in positions:
                self.assertGreater(np.linalg.norm(other-center), 3.9, name)
            positions.append(center)
        for carrot in _pieces(self.rice, "胡萝卜丝"):
            h, w, length = np.ptp(_principal(carrot), axis=0)
            self.assertGreater(length, 4*w)
        for sprout in _pieces(self.rice, "黄豆芽"):
            r, g, b = np.array(sprout.colors).T
            self.assertTrue(np.any(b > 165) and np.any((g > 142) & (b < 93)))

    def test_sunny_egg_has_puffed_yolk_crisp_edge_and_red_paste(self):
        white, = _pieces(self.rice, "煎蛋白")
        yolk, = _pieces(self.rice, "太阳蛋黄")
        sauce, = _pieces(self.rice, "韩式辣酱")
        for p in white, sauce:
            self.assertFalse(_pierced(p), p.name)
        self.assertGreater(np.ptp(white.verts, axis=0)[0], 7.)
        self.assertGreater(np.ptp(np.array(white.colors)[:, 1]), 98)
        x, y, h = np.ptp(yolk.verts, axis=0)
        self.assertTrue(3.1 < x < 4.6 and abs(x-y) < .55 and h > .95)
        self.assertLess(hypot(*np.mean(yolk.verts, axis=0)[:2]), 1.2)
        red, green, blue = np.median(sauce.colors, axis=0)
        self.assertTrue(red > 140 and red > 4*green and blue < 42)

    def test_thick_rice_cylinders_have_pale_cut_ends_and_red_glaze(self):
        logs = _pieces(self.cakes, "辣炒年糕")
        self.assertGreaterEqual(len(logs), 12)
        for log in logs:
            principal = _principal(log)
            cross, width, length = np.ptp(principal, axis=0)
            self.assertTrue(1.28 < cross < 1.92 and width < 1.35*cross)
            self.assertTrue(2.2*width < length < 4.25*width)
            axis = principal[:, 2]
            red, green, blue = np.asarray(log.colors).T
            white = (red > 222) & (green > 173) & (blue > 126)
            for end in (axis.min(), axis.max()):
                self.assertGreater(sum(white & (abs(axis-end) < .23)), 5)
            self.assertGreater(np.mean((red > 146) & (red > 2*green) & (blue < 52)), .44)
        gravy, = _pieces(self.cakes, "酱汁底 · 炒年糕")
        r, g, b = np.median(gravy.colors, axis=0)
        self.assertTrue(r > 145 and r > 3.6*g and b < 32)
        self.assertLess(gravy.rough, .2)
        edge = [hypot(x, y) for x, y, z in self.cakes.parts[0].verts if z == 0]
        self.assertAlmostEqual(min(edge), max(np.hypot(*np.asarray(gravy.verts).T[:2])), delta=.04)

    def test_both_ends_of_each_soft_cake_have_nearby_support(self):
        # 避免长年糕只在一端搭住，另一端平悬在酱面上。每端各看约四分之一段。
        top = _Surface()
        for p in self.cakes.parts:
            if p.name.split(" · ")[0] in RIGID:
                continue
            if p.name == "辣炒年糕":
                axis = _principal(p)[:, 2]
                gap = np.array([z-max(0., top(x, y)) for x, y, z in p.verts])
                for end in (axis.min(), axis.max()):
                    self.assertLess(gap[abs(axis-end) < .23*np.ptp(axis)].min(), .62)
                # 前沿没有其他食物遮挡；最外排要半浸在酱里。
                if np.mean(p.verts, axis=0)[1] < -6.4:
                    self.assertLess(min(z for x, y, z in p.verts), -.2)
            top.add(p)

    def test_curled_fish_sheets_and_two_cut_egg_faces(self):
        fish = _pieces(self.cakes, "鱼饼片")
        self.assertGreaterEqual(len(fish), 4)
        for p in fish:
            h, w, length = np.ptp(_principal(p), axis=0)
            self.assertTrue(.36 < h < .64*w and w > 1.65 and length > 2.68)
        eggs = _pieces(self.cakes, "白煮半蛋")
        self.assertEqual(len(eggs), 2)
        for egg in eggs:
            z = np.array(egg.verts)[:, 2]
            r, g, b = np.array(egg.colors).T
            yolk = (r > 197) & (g > 142) & (b < 106)
            self.assertGreater(np.mean(yolk), .16)
            self.assertGreater(np.mean(b > 184), .11)
            self.assertGreater(z[yolk].mean(), (z.min()+z.max())/2)

    def test_signature_ingredients_clear_the_near_rim_in_the_small_view(self):
        for k, minimum in (
            (self.rice, {"胡萝卜丝": 5, "菠菜": 4, "黄豆芽": 3, "烤牛肉": 5,
                         "煎蛋白": 10, "太阳蛋黄": 5, "韩式辣酱": 2.4}),
            (self.cakes, {"辣炒年糕": 36, "白煮半蛋": 9, "鱼饼片": 8, "酱汁底 · 炒年糕": 12}),
        ):
            areas = _visible(k, minimum)
            for name, area in minimum.items():
                self.assertGreater(areas[name], area, name)


if __name__ == "__main__":
    unittest.main()
