"""量实模的装盘、回折、浇酱与承托，长度为厘米。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID


class Spaghetti(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = dish(Recipe("trattoria", "spaghetti", "意大利面")).parts

    def pieces(self, name):
        return [p for p in self.parts if p.name == name]

    def test_shallow_porcelain_well_has_room_for_the_landing_slide(self):
        plate, *food = self.parts
        self.assertIn(plate.name.split("·")[0].strip(), RIGID)
        china = np.array(plate.verts)
        diameter = np.ptp(china[:, 0])
        flat = np.linalg.norm(china[china[:, 2] == 0, :2], axis=1).max()
        self.assertTrue(china[:, 2].min() < -.5 < 0 < china[:, 2].max() < 1.3)
        self.assertGreater(diameter/2-flat, 2.)
        self.assertGreater(np.median(plate.colors, axis=0).min(), 218)
        points = np.vstack([p.verts for p in food])
        self.assertAlmostEqual(points[:, 2].min(), 0.)
        self.assertTrue(.60 < np.ptp(points[:, 0])/diameter < .76)
        self.assertLess(np.hypot(*points.T[:2]).max()+.0175*diameter, .998*flat)
        self.assertTrue(3. < points[:, 2].max() < 6.5)

    def test_food_touches_its_support_and_moves_together(self):
        top = _Surface()
        for p in self.parts[1:]:
            self.assertNotIn(p.name.split("·")[0].strip(), RIGID)
            gap = min(z-max(0., top(x, y)) for x, y, z in p.verts)
            self.assertTrue(-.12 <= gap <= .015, (p.name, gap))
            # 跨过面条或肉粒时，尖端也可能刺穿上层三角面的内部。
            a, b, c = np.asarray(p.verts)[p.faces].transpose(1, 0, 2)
            bottom = np.cross(b-a, c-a)[:, 2] < -1e-9
            check = np.vstack([v[bottom] for v in ((a+b)/2, (b+c)/2, (c+a)/2, (a+b+c)/3)])
            worst = min(z-max(0., top(x, y)) for x, y, z in check)
            self.assertGreaterEqual(worst, -.12, (p.name, worst))
            top.add(p)

    def test_round_strands_are_long_and_fold_back_at_changing_radii_and_heights(self):
        strands = self.pieces("细圆意面")
        self.assertGreaterEqual(len(strands), 30)
        folded = 0
        for i, p in enumerate(strands):
            rings = np.array(p.verts).reshape(-1, 6, 3)
            path = rings.mean(axis=1)
            radii = np.linalg.norm(rings-path[:, None], axis=2)
            self.assertTrue(.11 < radii.min() <= radii.max() < .18)
            self.assertFalse(_pierced(p), i)
            length = np.linalg.norm(np.diff(path, axis=0), axis=1).sum()
            self.assertGreater(length, 9.)
            if (np.linalg.norm(path[0]-path[-1]) < .62*length
                    and np.ptp(np.hypot(*path.T[:2])) > 2.5 and np.ptp(path[:, 2]) > .6):
                folded += 1
        self.assertGreater(folded, len(strands)/3)

    def test_ragu_runs_down_the_front_and_leaves_noodles_showing_on_both_sides(self):
        sauce, = self.pieces("番茄肉酱")
        x, y, z = np.array(sauce.verts).T
        pasta = np.vstack([p.verts for p in self.pieces("细圆意面")])
        self.assertTrue(.53 < np.ptp(x)/np.ptp(pasta[:, 0]) < .82)
        self.assertLess(y.min(), -.7*abs(pasta[:, 1].min()))
        self.assertGreater(z.max()-z[y < -.63*abs(pasta[:, 1].min())].mean(), 1.1)
        r, g, b = np.median(sauce.colors, axis=0)
        self.assertTrue(r > 2*g > 2*b and sauce.rough < .28)
        meat, tomatoes = self.pieces("碎牛肉"), self.pieces("番茄块")
        self.assertGreater(len(meat), 65)
        self.assertGreater(len(tomatoes), 9)
        mince = np.median([np.ptp(p.verts, axis=0).max() for p in meat])
        self.assertTrue(.22 < mince < .57)
        self.assertGreater(np.median([np.ptp(p.verts, axis=0).max() for p in tomatoes]), 1.5*mince)

    def test_sauce_tips_rest_on_noodles_all_around_the_plate(self):
        base = _Surface()
        for p in self.pieces("细圆意面"):
            base.add(p)
        sauce, = self.pieces("番茄肉酱")
        x, y, z = np.array(sauce.verts).T
        gaps = z - [base(u, v) for u, v in zip(x, y)]
        # 从盘前 (-Y) 开始，每转 30° 检查酱边最外面 2 mm 内是否有面条托住。
        for angle in range(0, 360, 30):
            with self.subTest(angle=angle):
                a = np.deg2rad(angle)
                reach = x*np.sin(a) - y*np.cos(a)
                self.assertLess(gaps[reach > reach.max()-.2].min(), .1)

    def test_grated_parmesan_and_a_sprig_of_basil_crown_the_sauce(self):
        herbs, cheese = self.pieces("罗勒叶"), self.pieces("帕玛森碎")
        self.assertTrue(2 <= len(herbs) <= 4)
        self.assertGreater(len(cheese), 30)
        shavings = np.vstack([p.verts for p in cheese])
        self.assertLess(np.median(np.hypot(*shavings.T[:2])), 2.25)
        self.assertGreater(np.median(np.vstack([p.colors for p in cheese])[:, 1]), 200)
        for p in herbs:
            r, g, b = np.mean(p.colors, axis=0)
            self.assertTrue(g > max(r, b))
            self.assertGreater(np.ptp(p.verts, axis=0).max(), 1.)
            self.assertGreater(np.max(np.array(p.verts)[:, 2]), np.median(shavings[:, 2]))


if __name__ == "__main__":
    unittest.main()
