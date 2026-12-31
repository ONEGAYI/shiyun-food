"""烧味饭与蒲烧饭：量实模的切面、烤脊和承托关系，单位为厘米。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


class RoastRice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pork = dish(Recipe("roast_rice", "char_siu_rice", "广式叉烧饭"))
        cls.eel = dish(Recipe("roast_rice", "eel_rice", "鳗鱼饭"))

    def test_rice_stays_on_its_dish_and_supports_each_topping(self):
        for k, names in ((self.pork, ("叉烧斜片", "菜心")), (self.eel, ("蒲烧鳗",))):
            bed, = _parts(k, "饭心")
            grains = _parts(k, "米粒")
            self.assertGreater(len(grains), 80)
            self.assertLess(np.median([np.ptp(p.verts, axis=0)[2] for p in grains]), .23)
            floor = min(z for _, _, z in bed.verts)
            self.assertGreaterEqual(min(z for p in grains for _, _, z in p.verts), floor)
            top = _Surface()
            top.add(bed)
            for p in k.parts:
                if p.name not in names:
                    continue
                gaps = [z-top(x, y) for x, y, z in p.verts]
                self.assertLessEqual(min(gaps), 0., p.name)
                self.assertGreater(min(gaps), -.42, p.name)
                self.assertGreater(max(gaps), .43, p.name)
                if p.name != "蒲烧鳗":
                    # 整片肉搭在饭肩上，不能只用一个角支住，其余悬在半空。
                    self.assertGreater(np.mean(np.asarray(gaps) < .25), .12, p.name)
                    self.assertLess(max(z for _, _, z in p.verts), max(z for _, _, z in bed.verts)+2.85)
                top.add(p)

    def test_char_siu_shows_fat_and_meat_inside_a_red_toasted_edge(self):
        slices = _parts(self.pork, "叉烧斜片")
        self.assertGreaterEqual(len(slices), 8)
        for p in slices:
            pts = np.asarray(p.verts)
            _, axes = np.linalg.eigh(np.cov(pts.T))
            h, w, length = np.ptp(pts @ axes, axis=0)
            self.assertTrue(.48 < h < .58*w and 1.5*w < length < 7.)
            red, green, blue = np.asarray(p.colors).T
            self.assertGreater(np.mean((red > 108) & (green < 65)), .12)
            self.assertGreater(np.mean((red > 180) & (green > 82) & (blue > 54)), .21)
            self.assertGreater(np.mean((red > 224) & (green > 150)), .018)
            self.assertLess(p.rough, .29)
        self.assertGreaterEqual(len(_parts(self.pork, "菜心")), 2)
        plate, = _parts(self.pork, "青釉 · 碟")
        rice, = _parts(self.pork, "饭心")
        self.assertEqual(min(z for _, _, z in rice.verts), 0.)
        pts = np.asarray(rice.verts)
        # 包含落盘和换菜的惯性余量。
        width = np.ptp(np.asarray(plate.verts)[:, 0])
        self.assertLess(max(np.linalg.norm(pts[:, :2], axis=1))+.018*width, .39*width)

    def test_eel_sits_in_lacquer_box_with_two_raised_loins_and_grill_marks(self):
        box, = _parts(self.eel, "漆重箱")
        rice, = _parts(self.eel, "饭心")
        self.assertIn(box.name, RIGID)
        self.assertNotIn(rice.name, RIGID)
        floor = max(z for x, y, z in box.verts if x == y == 0.)
        self.assertEqual(min(z for _, _, z in rice.verts), floor)
        self.assertLess(min(z for _, _, z in box.verts), floor)
        self.assertGreater(np.ptp(box.verts, axis=0)[0], np.ptp(box.verts, axis=0)[1])
        base = _Surface()
        base.add(rice)
        fish = _parts(self.eel, "蒲烧鳗")
        self.assertEqual(len(fish), 3)
        self.assertGreater(np.ptp([np.mean(p.verts, axis=0)[0] for p in fish]), 7.)
        for p in fish:
            # 两头的切口也有肉芯相连，不能只有一圈皮。
            f = np.asarray(p.faces)
            edges = np.stack([f.ravel(), np.roll(f, 1, axis=1).ravel()], axis=1)
            _, uses = np.unique(np.sort(edges), axis=0, return_counts=True)
            self.assertTrue((uses == 2).all())
            x, y, _ = np.asarray(p.verts).T
            self.assertGreater(np.ptp(y), 1.8*np.ptp(x))
            # 前端平切面下方也要碰到饭，不能被隔壁鱼的一道边顶起。
            cut = min(y)+1.6
            front = [(u, v, h) for u, v, h in p.verts if v < cut]
            self.assertLess(min(h-base(u, v) for u, v, h in front), .01)
            red, green, blue = np.asarray(p.colors).T
            self.assertGreater(np.mean((red < 110) & (green < 50)), .085)
            self.assertGreater(np.mean((red > 195) & (green > 87)), .095)
            top = _Surface()
            top.add(p)
            # 在鱼身中段取三条纵剖面。两瓣厚肉明显高过中缝，烤面有起伏。
            cx = (max(x)+min(x))/2
            cuts = np.array([[top(cx+d, b) for b in np.linspace(-2.4, 2.4, 51)]
                             for d in (-.98, 0., .98)])
            self.assertGreater(np.median(np.minimum(cuts[0], cuts[2])-cuts[1]), .21)
            self.assertGreater(np.std(np.diff(cuts[0])), .025)


if __name__ == "__main__":
    unittest.main()
