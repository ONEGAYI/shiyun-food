"""在手机食器的真实网格上量捏褶、切口与煎面；长度单位为厘米。"""
import unittest

import numpy as np

from recipes import Recipe, dish


def axes(part):
    xyz = np.asarray(part.verts)
    _, basis = np.linalg.eigh(np.cov(xyz[:, :2].T))
    across, along = (xyz[:, :2] @ basis).T
    return along, across, xyz[:, 2]


class FilledDumplings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.boiled = dish(Recipe("filled_dumplings", "pork_cabbage_dumplings", "猪肉白菜水饺"))
        cls.fried = dish(Recipe("filled_dumplings", "beef_potstickers", "牛肉锅贴"))

    def test_closed_skins_rest_inside_the_well(self):
        angles = np.arange(64)*np.pi/32
        directions = np.array([np.cos(angles), np.sin(angles)])
        for k in (self.boiled, self.fried):
            plate = next(p for p in k.parts if p.name.startswith("青釉"))
            china = np.asarray(plate.verts)
            well = (china[china[:, 2] == 0, :2] @ directions).max(axis=0)
            for p in k.parts:
                if not p.name.startswith(("水饺", "锅贴")):
                    continue
                with self.subTest(part=p.name):
                    xyz = np.asarray(p.verts)
                    self.assertAlmostEqual(xyz[:, 2].min(), 0)
                    foot = xyz[xyz[:, 2] < .12, :2] @ directions
                    self.assertLessEqual((foot.max(axis=0)-well).max(), 0)
                    # 露馅的断面也必须封闭，切口不依赖双面绘制。
                    f = np.asarray(p.faces)
                    edges = np.vstack([f[:, [i, (i+1) % 3]] for i in range(3)])
                    order = np.lexsort(np.sort(edges).T)
                    np.testing.assert_array_equal(edges[order[::2]], edges[order[1::2], ::-1])

    def test_round_belly_and_a_winding_pinched_seam(self):
        whole = [p for p in self.boiled.parts if p.name == "水饺"]
        self.assertGreaterEqual(len(whole), 5)
        for p in whole:
            along, across, z = axes(p)
            belly = np.ptp(across[z < z.max()*.60])
            seam = z > z.max()*.86
            self.assertTrue(.45*np.ptp(along) < belly < .75*np.ptp(along))
            self.assertGreater(z.max(), .8*belly)
            self.assertLess(np.ptp(across[seam]), .55*belly)
            self.assertGreater(np.ptp(along[seam]), .40*np.ptp(along))
            self.assertLess(p.rough, .35)

    def test_pork_and_cabbage_show_through_the_front_cut(self):
        halves = [p for p in self.boiled.parts if p.name == "水饺 · 剖开"]
        self.assertEqual(len(halves), 2)
        for p in halves:
            x, y, z = np.asarray(p.verts).T
            red, green, blue = np.asarray(p.colors).T
            mince = (red < 214) & (blue < 145) & (red > green+28)
            leaf = (green > red+8) & (green > blue+32)
            self.assertGreater(leaf.sum(), 5)
            self.assertGreater(np.ptp((x+.11*y)[mince]), 1.65)
            self.assertGreater(np.ptp(z[mince]), 1.35)
            self.assertLess(y[mince | leaf].mean(), y.mean()-.35)

    def test_potstickers_curve_to_two_sealed_points_around_a_plump_middle(self):
        sticks = [p for p in self.fried.parts if p.name == "锅贴"]
        self.assertGreaterEqual(len(sticks), 4)
        directions = []
        for p in sticks:
            along, across, z = axes(p)
            length = np.ptp(along)
            t = (along - along.min()) / length
            middle = np.abs(t-.5) < .06
            # 量中段实际粗细，不把月牙弯出来的空处也算成馅。
            self.assertGreater(length, 2.7*np.ptp(across[middle]))
            self.assertGreater(np.ptp(z[middle]), 1.75)
            yz = np.column_stack((across, z))
            center = yz[middle].mean(axis=0)
            ends = []
            for tip in (t < .018, t > .982):
                self.assertLess(np.ptp(yz[tip], axis=0).max(), 1.4)
                ends.append(yz[tip].mean(axis=0)-center)
            # 侧翻的锅贴弧线也随之翻起，因此在与长轴垂直的平面里量弯曲。
            self.assertGreater(ends[0] @ ends[1], (.18*length)**2)
            tips = (t < .018) | (t > .982)
            self.assertGreater(np.asarray(p.colors)[tips, 0].min(), 163)
            xy = np.asarray(p.verts)[:, :2]
            axis = xy[t > .98].mean(axis=0) - xy[t < .02].mean(axis=0)
            directions.append(axis/np.linalg.norm(axis))
        # 错开摆放，不是平移同一只。
        axes_xy = np.asarray(directions)
        self.assertLess(np.abs(axes_xy @ axes_xy.T).min(), .96)

    def test_golden_crust_and_pleats_show_on_different_sides(self):
        rolled = 0
        for p in self.fried.parts:
            if p.name != "锅贴":
                continue
            along, across, z = axes(p)
            red, green, blue = np.asarray(p.colors).T
            self.assertGreater(np.median(green), 165)
            middle = (along > along.min()+1) & (along < along.max()-1)
            crust = middle & (red > green+66) & (blue < 93)
            self.assertGreater(np.ptp(along[crust]), 5.5)
            self.assertGreater(np.ptp(green[crust]), 65)
            if z[crust].mean() > 1.:
                rolled += 1
                self.assertGreater(np.ptp(z[crust]), 1.2)
            else:
                self.assertLess(z[crust].max(), .42)
                t = (along-along.min())/np.ptp(along)
                belly = np.abs(t-.5) < .16
                seam = belly & (z > z.max()*.88)
                self.assertLess(np.ptp(across[seam]), .45*np.ptp(across[belly]))
                # 去掉月牙自身的弧度，捏褶仍有起伏。
                curve = np.polyfit(t[seam], across[seam], 2)
                folds = across[seam] - np.polyval(curve, t[seam])
                self.assertGreater(np.std(folds), .11)
        self.assertIn(rolled, (1, 2))


if __name__ == "__main__":
    unittest.main()
