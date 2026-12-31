"""实物厘米坐标：杯底、漂冰、吸管孔径、粉圆透影及柠檬的切口。"""
import unittest
from itertools import combinations

import numpy as np

from recipes import Recipe, dish
from tray_mesh import from_kitchen


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _radius(xyz):
    return np.linalg.norm(xyz[:, :2], axis=1)


class TeaShop(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.milk = dish(Recipe("tea_shop", "pearl_milk_tea", "珍珠奶茶"))
        cls.lemon = dish(Recipe("tea_shop", "lemon_tea", "柠檬茶"))

    def test_glass_on_saucer_and_ice_across_tea_surface(self):
        for k, name in ((self.milk, "珍珠奶茶"), (self.lemon, "柠檬茶")):
            with self.subTest(name=name):
                cup, = _parts(k, name+" · 玻璃杯")
                liquid, = _parts(k, name+" · 茶汤")
                plate, = _parts(k, "青釉 · 碟")
                glass, tea, base = (np.array(p.verts) for p in (cup, liquid, plate))
                foot = glass[glass[:, 2] == glass[:, 2].min()]
                self.assertAlmostEqual(foot[0, 2], base[_radius(base) <= _radius(foot).max(), 2].max())
                self.assertGreater(np.ptp(glass[:, 2]), 1.15*np.ptp(glass[:, 0]))
                line = np.median(tea[:, 2])
                self.assertTrue(.35 < glass[:, 2].max()-line < 1.)
                wet = glass[glass[:, 2] == tea[:, 2].max()]
                self.assertAlmostEqual(_radius(tea).max(), _radius(wet).min())
                ice = _parts(k, "茶冰")
                self.assertTrue(3 <= len(ice) <= 6)
                for p in ice:
                    xyz = np.array(p.verts)
                    depth = (line-xyz[:, 2].min())/np.ptp(xyz[:, 2])
                    self.assertTrue(.52 < depth < .9)
                    self.assertGreater(np.ptp(xyz[:, 0]), 1.45)
                    # 两轴惯性偏移时，冰角不能穿过杯壁。
                    self.assertGreater(_radius(tea).max()-_radius(xyz).max(), .0175*np.ptp(base[:, 0]))
                    self.assertGreater(np.ptp(np.array(p.colors)[xyz[:, 2] > line, 2]), 60)

    def test_ice_and_lemon_travel_together_without_hitting_the_straw(self):
        angles = np.deg2rad(np.arange(0, 360, 2))
        axes = np.array([np.cos(angles), np.sin(angles)])
        for k, name in ((self.milk, "珍珠奶茶"), (self.lemon, "柠檬茶")):
            plate, = _parts(k, "青釉 · 碟")
            margin = .0175*np.ptp(plate.verts, axis=0)[0]
            pieces = _parts(k, "茶冰")+_parts(k, "浮柠檬")
            vertices, _ = from_kitchen(k)
            moving = np.repeat([p in pieces for p in k.parts], [len(p.verts) for p in k.parts])
            np.testing.assert_array_equal(vertices[:, 11], moving)
            spans = [np.array(p.verts)[:, :2] @ axes for p in pieces]
            for a, b in combinations(spans, 2):
                self.assertGreater((a.min(0)-b.max(0)).max(), .015)
            straw, = _parts(k, name+" · 吸管")
            tube = np.array(straw.verts)[:, :2] @ axes
            for a in spans:
                self.assertGreater((a.min(0)-tube.max(0)).max(), margin)

    def test_dark_pearls_in_staggered_layers_tucked_against_the_glass(self):
        cup, = _parts(self.milk, "珍珠奶茶 · 玻璃杯")
        glass = np.array(cup.verts)
        side = np.array(cup.colors)[(glass[:, 2] > 5) & (glass[:, 2] < 9)]
        red, green, blue = np.median(side, axis=0)
        self.assertTrue(red > green+22 and green > blue+20 and green > 140)
        front = []
        for p in _parts(self.milk, "珍珠奶茶 · 粉圆"):
            xyz = np.array(p.verts)
            if xyz[:, 1].mean() < -1.5:
                front.append(xyz.mean(0))
            self.assertTrue(.65 < xyz[:, 2].min() < xyz[:, 2].max() < 5.)
            self.assertTrue(.8 < np.ptp(xyz[:, 2]) < 1.4)
            self.assertLess(np.median(p.colors, axis=0)[1], 70)
            self.assertGreater(np.ptp(p.colors, axis=0)[0], 55)
            self.assertLess(_radius(xyz).max(), _radius(glass).max())
        self.assertGreaterEqual(len(front), 13)
        self.assertGreater(np.ptp(front, axis=0)[2], 2.)
        self.assertGreater(len(set(np.round(np.array(front)[:, 2], 1))), 7)

    def test_open_straw_reaches_into_tea_and_boba_fits(self):
        for k, name in ((self.milk, "珍珠奶茶"), (self.lemon, "柠檬茶")):
            straw, = _parts(k, name+" · 吸管")
            tea, = _parts(k, name+" · 茶汤")
            xyz = np.array(straw.verts)
            line = np.median(np.array(tea.verts)[:, 2])
            self.assertLess(xyz[:, 2].min(), line)
            self.assertTrue(2.8 < xyz[:, 2].max()-line < 5.)
            # 细管和粗管都要有内壁；把顶端斜口投回管的法平面。
            axis = np.linalg.svd(xyz-xyz.mean(0), full_matrices=False)[2][0]
            self.assertTrue(.82 < abs(axis[2]) < .99)
            radius = np.linalg.norm(np.cross(xyz-xyz.mean(0), axis), axis=1)
            self.assertGreater(radius.max()-radius.min(), .035)
            if k is self.milk:
                largest = max(np.ptp(p.verts, axis=0)[2] for p in _parts(k, "珍珠奶茶 · 粉圆"))
                self.assertTrue(largest < 2*radius.min() < 1.5)
            else:
                self.assertTrue(.3 < 2*radius.min() < .7)

    def test_amber_tea_has_a_slit_wheel_on_the_rim_and_a_floating_slice(self):
        cup, = _parts(self.lemon, "柠檬茶 · 玻璃杯")
        glass = np.array(cup.verts)
        side = np.array(cup.colors)[(glass[:, 2] > 3) & (glass[:, 2] < 9)]
        red, green, blue = np.median(side, axis=0)
        self.assertTrue(red > 150 and red > green+65 and green > blue+38)
        wheel, = _parts(self.lemon, "柠檬茶 · 卡沿柠檬")
        floating, = _parts(self.lemon, "浮柠檬")
        lip = glass[:, 2].max()
        xyz = np.array(wheel.verts)
        self.assertLess(xyz[:, 2].min(), lip-.35)
        self.assertGreater(xyz[:, 2].max(), lip+2.5)
        hidden = xyz[xyz[:, 2] < lip-.1]
        self.assertTrue(np.any(_radius(hidden) < 3.8) and np.any(_radius(hidden) > 4.3))
        tea, = _parts(self.lemon, "柠檬茶 · 茶汤")
        line = np.median(np.array(tea.verts)[:, 2])
        z = np.array(floating.verts)[:, 2]
        self.assertTrue(z.min() < line < z.max())
        for p in (wheel, floating):
            xyz = np.array(p.verts)
            axis = np.linalg.svd(xyz-xyz.mean(0), full_matrices=False)[2]
            width, height, thickness = np.ptp(xyz @ axis.T, axis=0)
            self.assertTrue(3.4 < min(width, height) < 5.8 and .2 < thickness < .65)
            r, g, b = np.array(p.colors).T
            self.assertGreater(np.mean((r > 215) & (g > 155) & (b < 70)), .06)
            self.assertGreater(np.mean((r > 230) & (g > 217) & (b > 145)), .06)
