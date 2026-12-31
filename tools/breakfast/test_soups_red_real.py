"""量成品的出水高度、切丝厚度和落桌净空，单位为厘米。"""
from math import cos, hypot, pi
from statistics import mean, median
import unittest

from recipes import Recipe, dish
from test_potage_real import _span, _surface
from test_simmered_dishes_real import _cut, _support


def _parts(recipe):
    parts = {}
    for part in dish(recipe).parts:
        parts.setdefault(part.name, []).append(part)
    return parts


class HomeSoups(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tomato = _parts(Recipe("soups_red", "tomato_egg_soup", "番茄蛋汤"))
        cls.sour = _parts(Recipe("soups_red", "hot_sour_soup", "酸辣汤"))
        cls.mushroom = _parts(Recipe("soups_red", "mushroom_tofu_soup", "菌菇豆腐汤"))

    def test_food_meets_the_liquid_but_does_not_reach_the_ceramic_on_landing(self):
        for bowl in (self.tomato, self.sour, self.mushroom):
            soup = next(p[0] for name, p in bowl.items() if name.startswith("汤底 ·"))
            level = _surface(soup)
            vessel = bowl["青釉 · 碗"][0]
            radius = max(x for x, _, _ in vessel.verts)
            surface = median(z for _, _, z in soup.verts)
            depth = surface-min(z for _, _, z in vessel.verts)
            self.assertAlmostEqual(max(hypot(x, y) for x, y, _ in soup.verts), .922*radius, delta=.05)
            immersed, raised = [], []
            for name, pieces in bowl.items():
                if name in ("青釉 · 碗", "靛青线", "描金口", "青弦纹", soup.name):
                    continue
                for p in pieces:
                    # 落桌惯性不带动汤汁和油珠，固体最远移动碗径的 1.75%。
                    slip = 0 if name in ("香油花", "红油花") else .035*radius
                    for x, y, z in p.verts:
                        below = max(0, surface-z)/(.34*depth)
                        self.assertLess(below, 1., name)
                        self.assertLess(hypot(x, y)+slip, (.922-.064*below)*radius*cos(pi/64), name)
                    dz = [z-level(x, y) for x, y, z in p.verts]
                    if min(dz) <= 0:
                        immersed.append(p)
                    else:
                        raised.append(p)
            rests = _support(immersed)
            for p in raised:
                self.assertTrue(rests(p), (soup.name, p.name, p.verts[0]))

    def test_tomato_wedges_break_through_wide_thin_egg_folds(self):
        wedges, ribbons = self.tomato["软番茄瓣"], self.tomato["绸蛋花"]
        self.assertGreaterEqual(len(wedges), 6)
        self.assertGreater(median(_span(p) for p in wedges), 2.)
        self.assertGreaterEqual(len(ribbons), 13)
        area, thickness = zip(*map(_cut, ribbons))
        self.assertTrue(.025 < median(thickness) < .13)
        self.assertGreater(max(area), 2.4)
        self.assertGreater(max(area), 3*min(area))
        self.assertGreater(median(g for p in ribbons for _, g, _ in p.colors), 185)
        self.assertLess(median(g for p in wedges for _, g, _ in p.colors), 100)

    def test_hot_sour_is_julienned_not_diced(self):
        for name in ("木耳丝", "笋丝", "豆腐条", "胡萝卜丝"):
            pieces = self.sour[name]
            self.assertGreaterEqual(len(pieces), 6)
            self.assertGreater(median(map(_span, pieces)), 2.3)
            self.assertLess(median(_cut(p)[0]/_span(p) for p in pieces), .7)
        self.assertLess(median(g for p in self.sour["木耳丝"] for _, g, _ in p.colors), 65)
        self.assertGreater(median(_cut(p)[1] for p in self.sour["豆腐条"]),
                           1.6*median(_cut(p)[1] for p in self.sour["笋丝"]))

    def test_shimeji_caps_enoki_stems_and_soft_tofu_are_distinct(self):
        caps, needles = self.mushroom["蟹味菇"], self.mushroom["金针菇"]
        self.assertGreaterEqual(len(caps), 7)
        self.assertGreater(len(needles), len(caps))
        self.assertGreater(median(_cut(p)[0] for p in caps), 2.5*median(_cut(p)[0] for p in needles))
        for p in caps:
            greens = [g for _, g, _ in p.colors]
            self.assertGreater(max(greens)-min(greens), 90)
        blocks = self.mushroom["嫩豆腐"]
        self.assertGreaterEqual(len(blocks), 6)
        self.assertGreater(median(_cut(p)[1] for p in blocks), .94)
        self.assertGreater(median(g for p in blocks for _, g, _ in p.colors), 198)

    def test_tomato_juice_vinegar_glaze_and_clear_stock_have_different_tints(self):
        tomato = self.tomato["汤底 · 番茄汤"][0]
        vinegar = self.sour["汤底 · 酸辣芡汤"][0]
        stock = self.mushroom["汤底 · 菌菇清汤"][0]
        self.assertGreater(mean(r for r, _, _ in tomato.colors), 35+mean(r for r, _, _ in vinegar.colors))
        self.assertGreater(mean(g for _, g, _ in stock.colors), 188)
        self.assertGreater(len(self.sour["红油花"]), len(self.mushroom["香油花"]))


if __name__ == "__main__":
    unittest.main()
