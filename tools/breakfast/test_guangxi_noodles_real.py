"""广西两碗圆米粉：汤面、卤菜粉、切片朝向和实模承托。长度为厘米。"""
from dataclasses import replace
import unittest

import numpy as np

from compact import _round_positions
from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID, from_kitchen, refine_tops


def pieces(k, name):
    return [p for p in k.parts if p.name == name]


def span(p):
    angles = np.linspace(0, np.pi, 48, endpoint=False)
    extent = np.ptp(np.asarray(p.verts)[:, :2] @ [np.cos(angles), np.sin(angles)], axis=0)
    return extent.max(), extent.min()


class GuangxiNoodles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.luo = dish(Recipe("guangxi_noodles", "luosifen", "螺蛳粉"))
        cls.gui = dish(Recipe("guangxi_noodles", "guilin_noodles", "桂林米粉"))

    def test_both_servings_fit_bowls_even_with_inertia(self):
        for k in (self.luo, self.gui):
            v, f = refine_tops(*from_kitchen(k))
            self.assertLess(len(f), 50000)
            self.assertTrue((np.ptp(v[f, 11], axis=1) == 0).all())
            bowl, = pieces(k, "青釉 · 碗")
            radius = np.ptp(bowl.verts, axis=0)[0]/2
            depth = -np.min(bowl.verts, axis=0)[2]
            top = _Surface()
            for p in k.parts[4:]:
                x, y, z = np.asarray(p.verts).T
                if p.name.split("·")[0].strip() not in RIGID:
                    lip = np.interp(z/depth, [-.74, -.573, -.34, 0], [.53, .719, .858, .922])
                    self.assertTrue((np.hypot(x, y)+.035*radius < lip*radius*np.cos(np.pi/64)).all(), p.name)
                    if p.name != "圆米粉":
                        gap = min(c-top(a, b) for a, b, c in p.verts)
                        self.assertTrue(-.15 < gap < .01, (p.name, gap))
                top.add(p)

    def test_slices_do_not_form_a_staircase_above_the_bowl(self):
        for k, limit in ((self.luo, 3.), (self.gui, 4.5)):
            self.assertLess(k.summary()["max"][2], limit)
            top = _Surface()
            for p in k.parts[4:]:
                if p.name in ("锅烧", "卤牛肉", "炸腐竹", "青菜叶"):
                    feet = [(x, y) for x, y, z in p.verts if z-top(x, y) < .14]
                    self.assertGreater(np.linalg.norm(np.ptp(feet, axis=0)), .96, p.name)
                top.add(p)

    def test_thin_folds_do_not_cut_through_themselves_at_l3(self):
        v, f = refine_tops(*from_kitchen(self.luo))
        xyz = v[:, :3].astype("<f4").astype(float)
        _round_positions(xyz, f, 8192)
        xyz *= np.ptp(self.luo.parts[0].verts, axis=0)[0]
        offset = 0
        for p in self.luo.parts:
            end = offset+len(p.verts)
            if p.name in ("木耳丝", "炸腐竹", "青菜叶"):
                a, b, c = np.asarray(p.verts)[p.faces].transpose(1, 0, 2)
                self.assertGreater((a*np.cross(b-a, c-a)).sum(), 0, p.name)
                self.assertFalse(_pierced(p), p.name)
                self.assertFalse(_pierced(replace(p, verts=xyz[offset:end])), p.name)
            offset = end

    def test_round_noodles_emerge_from_broth_or_pile_up_dry(self):
        for k in (self.luo, self.gui):
            strands = pieces(k, "圆米粉")
            self.assertGreaterEqual(len(strands), 20)
            peaks = []
            for p in strands:
                rings = np.asarray(p.verts).reshape(-1, 6, 3)
                center = rings.mean(axis=1)
                r = np.linalg.norm(rings-center[:, None], axis=2)
                self.assertTrue(.11 < r.min() <= r.max() < .24)
                self.assertGreater(np.linalg.norm(np.diff(center, axis=0), axis=1).sum(), 6.)
                peaks.append(center[:, 2].max())
                if k is self.luo:
                    self.assertLess(center[[0, -1], 2].max(), -.18)
            self.assertGreater(np.median(peaks), .14 if k is self.luo else .8)
        self.assertFalse(any(p.name.startswith("汤底") for p in self.gui.parts))

    def test_red_oil_bamboo_shoots_wood_ear_and_crinkled_yuba(self):
        soup, = pieces(self.luo, "汤底 · 螺蛳粉")
        self.assertIn("汤底", RIGID)
        self.assertIn("红油花", RIGID)
        self.assertLess(soup.rough, .2)
        self.assertAlmostEqual(np.ptp(soup.verts, axis=0)[0] /
                               np.ptp(self.luo.parts[0].verts, axis=0)[0], .922, delta=.005)
        r, g, b = np.median(soup.colors, axis=0)
        self.assertTrue(r > g+95 and b < 48)
        self.assertGreater(len(pieces(self.luo, "红油花")), 12)
        shoots = pieces(self.luo, "酸笋丝")
        self.assertGreaterEqual(len(shoots), 7)
        self.assertGreater(np.median([a/b for a, b in map(span, shoots)]), 4)
        self.assertGreater(np.median(np.vstack([p.colors for p in shoots])[:, 1]), 155)
        fungus = pieces(self.luo, "木耳丝")
        self.assertGreaterEqual(len(fungus), 5)
        self.assertLess(np.median(np.vstack([p.colors for p in fungus])), 70)
        yuba = pieces(self.luo, "炸腐竹")
        self.assertGreaterEqual(len(yuba), 3)
        for p in yuba:
            self.assertGreater(span(p)[1], 1.5)
            self.assertGreater(np.ptp(p.verts, axis=0)[2], .7)
            self.assertGreater(np.ptp(p.colors, axis=0)[1], 80)

    def test_guoshao_shows_golden_rind_fat_and_lean_on_camera_side(self):
        slices = pieces(self.gui, "锅烧")
        self.assertGreaterEqual(len(slices), 4)
        for p in slices:
            self.assertGreater(span(p)[0], 3.)
            a, b, c = np.asarray(p.verts)[p.faces].transpose(1, 0, 2)
            n = np.cross(b-a, c-a)
            proj = n @ [.09, -.77, .63]
            r, g, b = np.asarray(p.colors)[p.faces].mean(axis=1).T
            for cut in ((r-g > 66) & (b < 80), (g > 183) & (b > 126),
                        (g < 158) & (b > 80) & (r-g > 34)):
                self.assertGreater(proj[cut & (proj > 0)].sum(), .42)
        beans = pieces(self.gui, "酸豆角")
        self.assertGreaterEqual(len(beans), 12)
        lengths = [span(p)[0] for p in beans]
        self.assertTrue(.55 < np.median(lengths) < 1.28)
        self.assertGreaterEqual(len(pieces(self.gui, "红椒")), 4)
        for k in (self.luo, self.gui):
            self.assertGreaterEqual(len(pieces(k, "炸花生")), 8)
            self.assertGreaterEqual(len(pieces(k, "葱花")), 8)


if __name__ == "__main__":
    unittest.main()
