"""清汤加肉和红汤小面的水线、配料承托和面束，单位为厘米。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


class NoodleBowls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lanzhou = dish(Recipe("northern_noodles", "lanzhou_noodles", "兰州牛肉面"))
        cls.chongqing = dish(Recipe("northern_noodles", "chongqing_noodles", "重庆小面"))

    def test_soup_meets_bowl_and_moving_toppings_have_support_and_room(self):
        for k in (self.lanzhou, self.chongqing):
            bowl, = _parts(k, "青釉 · 碗")
            radius = np.ptp(bowl.verts, axis=0)[0]/2
            soup, = [p for p in k.parts if p.name.startswith("汤底 · ")]
            self.assertLess(soup.rough, .2)
            self.assertAlmostEqual(max(np.hypot(*np.asarray(soup.verts).T[:2])), .922*radius, delta=.05)
            surface = _Surface()
            for p in k.parts:
                if p.name.split("·")[0].strip() in RIGID:
                    continue
                x, y, z = np.asarray(p.verts).T
                self.assertLess(np.hypot(x, y).max()+.036*radius, .92*radius, p.name)
                gap = min(c-max(0., surface(a, b)) for a, b, c in p.verts)
                self.assertLess(gap, .01, p.name)
                if p.name not in ("二细拉面", "碱水细面"):
                    self.assertGreater(gap, -.24, p.name)
                surface.add(p)

    def test_lanzhou_keeps_clear_broth_beside_chilli_oil_and_thin_meat(self):
        broth, = _parts(self.lanzhou, "汤底 · 牛肉清汤")
        x = np.asarray(broth.verts)[:, 0]
        green = np.asarray(broth.colors)[:, 1]
        self.assertGreater(np.mean(green[x > 2] > 150), .65)
        self.assertGreater(np.mean(green[x < -2] < 100), .58)
        for name, count in (("白萝卜片", 3), ("熟牛肉片", 4)):
            slices = _parts(self.lanzhou, name)
            self.assertGreaterEqual(len(slices), count)
            for p in slices:
                _, axes = np.linalg.eigh(np.cov(np.array(p.verts).T))
                thick, width, length = np.ptp(np.array(p.verts) @ axes, axis=0)
                self.assertTrue(.12 < thick < .46*width and length > 2.4)
                if name == "熟牛肉片":
                    self.assertGreater(np.ptp(np.array(p.colors)[:, 1]), 105)
                else:
                    self.assertGreater(np.mean(p.colors, axis=0)[1], 175)
        self.assertGreater(len(_parts(self.lanzhou, "蒜苗段")), 18)

    def test_noodle_turns_do_not_pierce_themselves_or_show_cut_ends(self):
        for k, name in ((self.lanzhou, "二细拉面"), (self.chongqing, "碱水细面")):
            noodles = _parts(k, name)
            self.assertEqual([i for i, p in enumerate(noodles) if _pierced(p)], [])
            for p in noodles:
                tips = np.asarray(p.verts).reshape(-1, 6, 3)[[0, -1]]
                self.assertLess(tips[:, :, 2].max(), 0.)

    def test_chongqing_raises_finer_strands_under_peanuts_and_preserved_greens(self):
        broth, = _parts(self.chongqing, "汤底 · 麻辣红汤")
        red, green, _ = np.asarray(broth.colors).T
        self.assertGreater(np.mean(red > 2*green), .84)
        for name, count in (("芽菜", 14), ("花生仁", 7), ("油辣子", 20), ("葱花", 10)):
            pieces = _parts(self.chongqing, name)
            self.assertGreaterEqual(len(pieces), count)
            self.assertGreater(np.median([np.mean(p.verts, axis=0)[2] for p in pieces]), .7)
        # 不能整把花生和葱花聚在单一点竖直堆叠。
        high = max(z for p in self.chongqing.parts for x, y, z in p.verts)
        noodles = _parts(self.chongqing, "碱水细面")
        self.assertLess(high - max(z for p in noodles for x, y, z in p.verts), 1.65)
        greens = _parts(self.chongqing, "烫青菜")
        self.assertGreaterEqual(len(greens), 2)
        for leaf in greens:
            self.assertGreater(max(np.ptp(leaf.verts, axis=0)), 5.)
            self.assertGreater(np.ptp(np.asarray(leaf.colors)[:, 1]), 90)
        for k, name, low, high in ((self.lanzhou, "二细拉面", .16, .23),
                                   (self.chongqing, "碱水细面", .10, .16)):
            noodles = _parts(k, name)
            self.assertGreaterEqual(len(noodles), 18)
            for p in noodles:
                rings = np.asarray(p.verts).reshape(-1, 6, 3)
                centers = rings.mean(axis=1)
                r = np.linalg.norm(rings-centers[:, None], axis=2)
                self.assertTrue(low < r.min() <= r.max() < high)
                self.assertGreater(np.linalg.norm(np.diff(centers, axis=0), axis=1).sum(), 6.)
            crest = max(z for p in noodles for _, _, z in p.verts)
            if k is self.lanzhou:
                self.assertLess(crest, 1.35)
            else:
                self.assertGreater(crest, 1.6)


if __name__ == "__main__":
    unittest.main()
