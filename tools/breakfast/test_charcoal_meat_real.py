"""新疆羊肉串与烤中翅：量实模的穿签、火色、关节和承托。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _axis(points):
    return np.linalg.eigh(np.cov(points.T))[1][:, -1]


class CharcoalMeat(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lamb = dish(Recipe("charcoal_meat", "lamb_skewers", "羊肉串"))
        cls.wings = dish(Recipe("charcoal_meat", "grilled_wings", "烤鸡翅"))

    def test_iron_goes_through_both_browned_lamb_and_golden_tail_fat(self):
        spits = _parts(self.lamb, "扁铁签")
        self.assertGreaterEqual(len(spits), 4)
        cuts = _parts(self.lamb, "羊腿肉") + _parts(self.lamb, "羊尾油")
        threaded = 0
        for spit in spits:
            iron = np.asarray(spit.verts)
            center, axis = iron.mean(0), _axis(iron)
            shaft = (iron-center) @ axis
            self.assertGreater(np.ptp(shaft), 18.)
            row = []
            for cut in cuts:
                d = np.mean(cut.verts, axis=0)-center
                if np.linalg.norm(np.cross(d, axis)) > .43:
                    continue
                along = (np.asarray(cut.verts)-center) @ axis
                row.append((along.min(), along.max(), cut.name))
                r, g, _ = np.asarray(cut.colors).T
                if cut.name == "羊尾油":
                    self.assertGreater(np.mean((r > 225) & (g > 136)), .30)
                else:
                    self.assertGreater(np.mean((r < 112) & (g < 50)), .08)
                    self.assertGreater(np.mean((r > 155) & (g > 54)), .21)
            row.sort()
            self.assertGreaterEqual(len(row), 5)
            threaded += len(row)
            # 浅色油脂夹在长肉块之间，不能全部连成一段。
            fat = [i for i, (_, _, name) in enumerate(row) if name == "羊尾油"]
            self.assertGreaterEqual(len(fat), 2)
            for i in fat:
                self.assertTrue(0 < i < len(row)-1)
                for a, b, name in (row[i-1], row[i+1]):
                    self.assertEqual(name, "羊腿肉")
                    self.assertLess(row[i][1]-row[i][0], b-a)
            self.assertTrue(all(-.05 < b[0]-a[1] < .24 for a, b in zip(row, row[1:])))
            bare = sorted((row[0][0]-shaft.min(), shaft.max()-row[-1][1]))
            self.assertTrue(.5 < bare[0] < 2.8 and bare[1] > 4.)
        self.assertEqual(threaded, len(cuts))
        seeds = _parts(self.lamb, "孜然粒")
        self.assertGreater(len(seeds), 40)
        self.assertTrue(all(.24 < np.ptp(np.asarray(p.verts) @ _axis(np.asarray(p.verts))) < .5
                            for p in seeds))

    def test_whole_skewers_and_seasonings_are_supported(self):
        surface = _Surface()
        row = []
        for p in self.lamb.parts:
            if p.name == "扁铁签":
                if row:
                    self._check_row(surface, row)
                row = [p]
            elif p.name in ("羊尾油", "羊腿肉"):
                row.append(p)
            elif p.name in ("孜然粒", "辣椒碎"):
                if row:
                    self._check_row(surface, row)
                    row = []
                gap = min(z-surface(x, y) for x, y, z in p.verts)
                self.assertTrue(-.07 < gap < .018, (p.name, gap))
            elif p.name.split(" · ")[0] in RIGID:
                surface.add(p)
        if row:
            self._check_row(surface, row)

    def _check_row(self, surface, row):
        iron, *cuts = row
        self.assertGreater(min(z-surface(x, y) for x, y, z in iron.verts), .05)
        gaps = [min(z-surface(x, y) for x, y, z in p.verts) for p in cuts]
        self.assertGreater(min(gaps), -.07)
        self.assertLess(min(gaps[:len(gaps)//2]), .09)
        self.assertLess(min(gaps[len(gaps)//2:]), .09)
        for p in cuts:
            surface.add(p)

    def test_grilled_flats_have_bent_joints_and_seared_skin(self):
        wings = _parts(self.wings, "烤中翅")
        self.assertGreaterEqual(len(wings), 5)
        self.assertFalse(any(p.name.startswith("酱汁底") for p in self.wings.parts))
        top = _Surface()
        top.add(self.wings.parts[0])
        for p in wings:
            xy = np.asarray(p.verts)[:, :2]
            axis = _axis(xy)
            length = xy @ axis
            across = xy @ (-axis[1], axis[0])
            self.assertTrue(6.3 < np.ptp(length) < 8.9)
            self.assertTrue(1.5 < np.ptp(length)/np.ptp(across) < 2.55)
            # 腕端侧折：两头连线偏离肉身中段，排除直的椭球。
            t = (length-length.min())/np.ptp(length)
            tips = [np.median(across[mask]) for mask in (t < .08, t > .92)]
            self.assertGreater(abs(np.mean(tips)-np.median(across[abs(t-.5) < .08])), .28)
            z = np.asarray(p.verts)[:, 2]
            r, g, b = np.asarray(p.colors).T
            # 侧折会带偏轮廓主轴。用两处露骨的中心连线，量肩、腕同一深度的宽度。
            bone = (r > 206) & (g > 140) & (b > 75)
            ends = [xy[bone & (s < .1)] for s in (t, 1-t)]
            self.assertTrue(all(len(end) for end in ends))
            start, stop = (end.mean(0) for end in ends)
            span = np.linalg.norm(stop-start)
            direction = (stop-start)/span
            along = (xy-start) @ direction / span
            width = xy @ (-direction[1], direction[0])
            spans = [np.ptp(width[(s > .1) & (s < .2)]) for s in (along, 1-along)]
            self.assertGreater(max(spans)-min(spans), .3)
            skin = (z > np.median(z)) & (abs(t-.5) < .31)
            self.assertGreater(np.mean((r[skin] > 206) & (g[skin] > 90)), .23)
            char = skin & (r < 110) & (g < 45)
            self.assertGreater(np.mean(char[skin]), .04)
            self.assertGreater(np.ptp(length[char]), 2.)
            self.assertGreater(np.ptp(across[char]), 1.3)
            gaps = [h-top(x, y) for x, y, h in p.verts]
            self.assertTrue(-.095 < min(gaps) < .022, min(gaps))
            self.assertGreaterEqual(min(z), 0.)
            top.add(p)


if __name__ == "__main__":
    unittest.main()
