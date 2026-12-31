"""从实模量重庆火锅的九格、出水高度和落桌时的余量（厘米）。"""
from collections import defaultdict
from dataclasses import replace
from math import hypot
from statistics import median
import unittest

import numpy as np

from recipes import Recipe, dish
from test_potage_real import _span, _surface
from test_simmered_dishes_real import _cut, _support
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID


class NineGridHotpot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = defaultdict(list)
        for p in dish(Recipe("copper_pot", "nine_grid_hotpot", "九宫格火锅")).parts:
            cls.parts[p.name].append(p)
        cls.pot, = cls.parts["釉碗 · 钢锅"]
        cls.soup, = cls.parts["汤底 · 牛油红汤"]
        cls.rails = cls.parts["釉碗 · 井字隔板"]
        cls.radius = max(hypot(x, y) for x, y, _ in cls.soup.verts)
        cls.waterline = median(z for _, _, z in cls.soup.verts)

    def test_one_red_broth_meets_the_round_pan_on_its_stand(self):
        stand, = self.parts["釉碗 · 圈座"]
        self.assertAlmostEqual(max(z for _, _, z in stand.verts),
                               min(z for _, _, z in self.pot.verts), delta=.02)
        self.assertGreater(_span(stand), 1.45*self.radius)
        self.assertTrue(1.04 < _span(self.pot)/(2*self.radius) < 1.17)
        wall = [hypot(x, y) for x, y, z in self.pot.verts if abs(z-self.waterline) < .15]
        self.assertAlmostEqual(min(wall), self.radius, delta=.03)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                red = [r-g for (x, y, _), (r, g, _) in zip(self.soup.verts, self.soup.colors)
                       if hypot(x-5*i, y-5*j) < 1.65]
                self.assertGreater(median(red), 85, (i, j))

    def test_four_upright_metal_blades_reach_both_sides(self):
        self.assertEqual(len(self.rails), 4)
        directions = []
        for p in self.rails:
            xs, ys, zs = zip(*p.verts)
            self.assertLess(min(zs), self.waterline-.3)
            self.assertTrue(.65 < max(zs)-self.waterline < 1.35)
            self.assertLess(p.rough, .3)
            long, short = sorted((xs, ys), key=lambda v: max(v)-min(v), reverse=True)
            self.assertTrue(.09 < max(short)-min(short) < .32)
            offset = (max(short)+min(short))/2
            self.assertTrue(.24 < abs(offset)/self.radius < .35)
            directions.append((long == xs, offset > 0))
            for end in (min(long), max(long)):
                self.assertAlmostEqual(hypot(end, offset), self.radius, delta=.1)
        self.assertEqual(len(set(directions)), 4)

    def test_food_stays_in_its_cell_and_in_the_soup_as_the_pot_lands(self):
        water = _surface(self.soup)
        slip = _span(self.pot)*hypot(.014, .0105)
        # 手机两侧落桌的惯性方向不同。还原 TR01 装配时的角度，取半程与极值。
        offsets = [(0., 0.)]
        for side in (-1, 1):
            a, b = side*.014, -.0105
            scale = _span(self.pot)/hypot(1., .11)
            offsets.extend(((a+.11*b)*scale*t, (.11*a-b)*scale*t) for t in (.5, 1.))
        fixed = (self.pot, self.soup, *self.rails, *self.parts["釉碗 · 圈座"])
        for p in fixed:
            self.assertIn(p.name.split(" · ")[0], RIGID)
        for name, pieces in self.parts.items():
            shift = 0. if name.split(" · ")[0] in RIGID else slip
            for p in pieces:
                if p in fixed:
                    continue
                xs, ys, _ = zip(*p.verts)
                self.assertLess(max(hypot(x, y) for x, y in zip(xs, ys))+shift,
                                self.radius-.02, name)
                for rail in self.rails:
                    for coords, axis in zip((xs, ys), zip(*rail.verts)):
                        if max(axis)-min(axis) < 1.:
                            self.assertTrue(max(coords)+shift < min(axis) or
                                            min(coords)-shift > max(axis), (name, p.verts[0]))
                if name == "毛肚刺":
                    continue  # 刺根须贴着肚片，单独检查。
                for dx, dy in offsets if shift else [(0., 0.)]:
                    dz = [z-water(x+dx, y+dy) for x, y, z in p.verts]
                    self.assertLess(min(dz), 0., (name, dx, dy))
                    self.assertGreater(max(dz), 0., (name, dx, dy))

    def test_peppers_and_folded_ingredients_do_not_pierce_each_other(self):
        solids = []
        for name in ("鲜毛肚", "涮牛肉", "青菜", "干辣椒", "花椒"):
            for p in self.parts[name]:
                self.assertFalse(_pierced(p), name)
                a = np.asarray(p.verts)
                low, high = a.min(0), a.max(0)
                for q, b, lo, hi in solids:
                    if np.any(high < lo) or np.any(low > hi):
                        continue
                    pair = replace(p, verts=np.vstack((a, b)),
                                   faces=np.vstack((p.faces, np.asarray(q.faces)+len(a))))
                    self.assertFalse(_pierced(pair), (name, q.name, p.verts[0], q.verts[0]))
                solids.append((p, a, low, high))

    def test_dark_stippled_tripe_in_the_middle_and_folded_slices_at_the_sides(self):
        tripe = self.parts["鲜毛肚"]
        self.assertGreater(max(map(_span, tripe)), 2.6)
        self.assertLess(max(max(abs(x), abs(y)) for p in tripe for x, y, _ in p.verts), 2.45)
        self.assertLess(median(g for p in tripe for _, g, _ in p.colors), 95)
        touches = _support(tripe)
        spikes = self.parts["毛肚刺"]
        self.assertGreater(len(spikes), 40)
        self.assertTrue(all(touches(p) for p in spikes))
        beef = self.parts["涮牛肉"]
        self.assertGreaterEqual(len(beef), 3)
        self.assertTrue(.07 < median(_cut(p)[1] for p in beef) < .35)
        self.assertGreater(median(_span(p) for p in beef), 2.)
        self.assertGreater(median(g-r for p in self.parts["青菜"] for r, g, _ in p.colors), 15)
        self.assertGreaterEqual(len(self.parts["干辣椒"]), 12)
        self.assertGreater(max(map(_span, self.parts["干辣椒"])), 2.)

    def test_peppercorns_and_golden_oil_bubbles_are_visible_across_the_pot(self):
        pepper, foam = self.parts["花椒"], self.parts["浮沫 · 油泡"]
        self.assertGreaterEqual(len(pepper), 25)
        self.assertGreaterEqual(len(foam), 65)
        self.assertGreater(median(g for p in foam for _, g, _ in p.colors), 125)
        def cell(t):
            return 0 if abs(t) < 2.55 else (1 if t > 0 else -1)

        cells = {(cell(x), cell(y)) for p in foam for x, y, _ in p.verts}
        self.assertGreaterEqual(len(cells), 7)


if __name__ == "__main__":
    unittest.main()
