"""两份盖饭的实模：卷口、切面、饭焦与落碗接触，单位为厘米。"""
from math import hypot
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _has_fold, _pierced
from tray_mesh import RIGID, from_kitchen, refine_tops


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _span(part):
    points = np.array(part.verts)
    _, axes = np.linalg.eigh(np.cov(points.T))
    return np.ptp(points @ axes, axis=0)


class SizzlingRice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.beef = dish(Recipe("sizzling_rice", "beef_rice", "肥牛饭"))
        cls.pot = dish(Recipe("sizzling_rice", "claypot_rice", "腊味煲仔饭"))

    def test_rice_touches_floor_and_clears_the_rim_at_full_slide(self):
        for k in (self.beef, self.pot):
            well = k.parts[0]
            row = [(x, z) for x, y, z in reversed(well.verts) if x >= 0 and y == 0]
            r, h = np.array(row[:np.argmax([z for x, z in row])+1]).T
            bed, = _parts(k, "饭心")
            self.assertLess(abs(min(p[2] for p in bed.verts)-h[0]), .02)
            food = np.vstack([p.verts for p in k.parts if p.name.split("·")[0].strip() not in RIGID])
            slide = hypot(.014, .0105)*np.ptp(np.vstack([p.verts for p in k.parts]), axis=0).max()
            edge = (np.linalg.norm(food[:, :2], axis=1)+slide)/np.cos(np.pi/64)
            self.assertLess(edge.max(), r.max())
            self.assertGreaterEqual(min(food[:, 2]-np.interp(edge, r, h)), -1e-5)
            _, faces = refine_tops(*from_kitchen(k))
            self.assertLessEqual(len(faces), 50000)

    def test_meat_and_garnishes_rest_on_existing_food(self):
        for k in (self.beef, self.pot):
            top = _Surface()
            groups = []
            for p in k.parts:
                if p.name.split("·")[0].strip() in RIGID:
                    continue
                if p.name == "外叶":
                    groups[-1].append(p)  # 外叶抱着菜心，整棵落在饭上。
                else:
                    groups.append([p])
            for pieces in groups:
                name = pieces[0].name
                if name not in ("饭心", "米粒", "饭焦"):
                    gap = min(z-top(x, y) for p in pieces for x, y, z in p.verts)
                    self.assertTrue(-.26 < gap < .02, (name, gap))
                for p in pieces:
                    top.add(p)
            self.assertLess(k.summary()["max"][2], 5.1)

    def test_glazed_beef_is_folded_with_pale_fat_and_tender_onion(self):
        beef = _parts(self.beef, "肥牛卷")
        self.assertGreaterEqual(len(beef), 12)
        self.assertGreater(sum(_has_fold(p) for p in beef), len(beef)*.65)
        for p in beef:
            self.assertFalse(_pierced(p))
            self.assertGreater(_span(p)[2], 2.55)
            r, g, b = np.asarray(p.colors).T
            self.assertGreater(np.mean((r > 216) & (g > 155) & (b > 92)), .065)
            self.assertGreater(np.mean(g < 106), .18)
        onions = _parts(self.beef, "洋葱瓣")
        self.assertGreaterEqual(len(onions), 7)
        for p in onions:
            h, w, length = _span(p)
            self.assertGreater(length, 1.7*w)
            self.assertLess(h, .61)
            self.assertGreater(np.median(p.colors, axis=0)[1], 145)

    def test_casserole_has_two_short_attached_ears_and_browned_edge(self):
        vessel, = _parts(self.pot, "釉碗 · 砂煲")
        radius = np.max(np.asarray(vessel.verts)[:, 0])
        ears = _parts(self.pot, "釉碗 · 短耳")
        self.assertEqual(len(ears), 2)
        self.assertLess(np.prod([np.mean(p.verts, axis=0)[0] for p in ears]), 0)
        for p in ears:
            x = abs(np.asarray(p.verts)[:, 0])
            self.assertLess(x.min(), radius-.24)
            self.assertTrue(.85 < x.max()-radius < 2.1)
        crisp = _parts(self.pot, "饭焦")
        self.assertGreater(len(crisp), 25)
        for p in crisp:
            self.assertGreater(hypot(*np.mean(p.verts, axis=0)[:2]), .67*radius)
            r, g, b = np.median(p.colors, axis=0)
            self.assertTrue(r > g+27 and g > b+28)

    def test_sausage_is_bias_cut_with_marbling_beside_layered_pork_and_greens(self):
        sausage = _parts(self.pot, "斜切腊肠")
        self.assertGreaterEqual(len(sausage), 8)
        for p in sausage:
            h, w, length = _span(p)
            self.assertTrue(1.38*w < length < 2.2*w and h < .43*w)
            r, g, b = np.asarray(p.colors).T
            self.assertGreater(np.mean((r > 224) & (g > 158) & (b > 103)), .055)
            self.assertGreater(np.mean((r < 153) & (g < 61)), .14)
        pork = _parts(self.pot, "广式腊肉")
        self.assertGreaterEqual(len(pork), 4)
        for p in pork:
            self.assertGreater(np.ptp(np.asarray(p.colors)[:, 1]), 113.)
        self.assertGreaterEqual(len(_parts(self.pot, "菜心")), 2)


if __name__ == "__main__":
    unittest.main()
