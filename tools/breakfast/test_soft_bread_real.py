"""从上桌后的闭合面包网格量切口、支撑和起酥层，单位厘米。"""
import unittest

import numpy as np

import recipes
from noodler import _Surface
from tray_mesh import RIGID


def _center(part):
    p = np.asarray(part.verts)
    return (p.min(0) + p.max(0)) / 2


def _white(part):
    r, g, b = np.asarray(part.colors).T
    return np.asarray(part.verts)[(r > 224) & (g > 200) & (b > 153)]


class SoftBread(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.toast = recipes.dish(recipes.Recipe("soft_bread", "toast", "吐司"))
        cls.buns = recipes.dish(recipes.Recipe("soft_bread", "pineapple_bun", "菠萝包"))

    def test_closed_bread_rests_on_board_plate_or_slice(self):
        for dish in (self.toast, self.buns):
            solids = [p for p in dish.parts if p.name.split(" · ")[0] not in RIGID]
            support = _Surface()
            support.add(dish.parts[0])
            for part in sorted(solids, key=lambda p: min(z for x, y, z in p.verts)):
                with self.subTest(name=part.name):
                    # 表皮、切口和孔底同属一个闭合面；共边必须恰好反向使用一次。
                    n = len(part.verts)
                    a = np.asarray(part.faces)
                    b = np.roll(a, -1, axis=1)
                    edges = (a*n + b).ravel()
                    self.assertEqual(len(np.unique(edges)), len(edges))
                    np.testing.assert_array_equal(np.sort(edges), np.sort((b*n + a).ravel()))
                    self.assertEqual(n - len(a)//2, 2)
                    xyz = np.asarray(part.verts)
                    # 过近的裂纹交点会让酥边相穿。短边也应跨出 L3 的单个量化格。
                    unit = np.ptp(dish.parts[0].verts, axis=0)[0]/8192
                    self.assertGreater(np.linalg.norm(xyz[a]-xyz[b], axis=2).min(), np.sqrt(3)*unit)
                    gap = np.array([z - support(x, y) for x, y, z in xyz])
                    self.assertGreaterEqual(gap.min(), -1e-6)
                    contact = xyz[gap < .02]
                    self.assertGreater(len(contact), 6)
                    self.assertGreater(np.ptp(contact[:, 0]), 4.)
                    self.assertGreater(np.ptp(contact[:, 1]), 2.)
                support.add(part)

    def test_two_offset_slices_show_the_same_domed_crumb_as_the_loaf(self):
        loaf, = [p for p in self.toast.parts if p.name.endswith("留段")]
        slices = [p for p in self.toast.parts if p.name.endswith("切片")]
        self.assertEqual(len(slices), 2)
        shift = _center(slices[0])[:2] - _center(slices[1])[:2]
        self.assertTrue(.7 < np.linalg.norm(shift) < 2.7)
        self.assertGreater(max(z for x, y, z in loaf.verts), 8.)
        # 用切面自身的长轴量宽，转过的留段不能按水平外包框算。
        crumb = _white(loaf)
        _, axes = np.linalg.eigh(np.cov(crumb[:, :2].T))
        width = (crumb[:, :2] - crumb[:, :2].mean(0)) @ axes[:, 1]
        self.assertTrue(6. < np.ptp(width) < 8.5)
        crown = crumb[abs(width) < 1., 2].max()
        shoulder = crumb[abs(width) > .46*np.ptp(width), 2].max()
        self.assertGreater(crown - shoulder, .8)
        r, g, b = np.asarray(loaf.colors)[np.array(loaf.verts)[:, 2] > crown].T
        self.assertGreater(np.count_nonzero((g < 130) & (r-g > 55)), 20)
        for p in slices:
            x, y, z = np.asarray(p.verts).T
            self.assertTrue(1.1 < np.ptp(z) < 2.)
            side = np.asarray(loaf.verts)[:, 0]
            self.assertTrue(x.max() < side.min() or x.min() > side.max())
            white = _white(p)
            self.assertGreater(np.ptp(white[:, 0]), 6.)
            self.assertGreater(np.ptp(white[:, 1]), 7.4)
            # 切面有凹下去的气室，不能只在平面上涂色。
            inside = (z > z.max()-.4) & (abs(x-_center(p)[0]) < 2.) & (abs(y-_center(p)[1]) < 2.)
            self.assertGreater(np.mean(z[inside] < z.max()-.065), .012)
            self.assertGreater(np.mean(z[inside] > z.max()-.025), .38)

    def test_vertical_cuts_face_both_the_viewer_and_the_window(self):
        for k, name in ((self.toast, "留段"), (self.buns, "半包")):
            part, = [p for p in k.parts if p.name.endswith(name)]
            a, b, c = np.asarray(part.verts)[part.faces].transpose(1, 0, 2)
            r, g, blue = np.asarray(part.colors)[part.faces].mean(1).T
            pale = (r > 215) & (g > 190) & (blue > 140)
            # 以白芯的投影面积定切面朝向，避免仅靠增白材质掩盖整片背光。
            normal = np.cross(b-a, c-a)[pale].sum(0)
            x, y, up = normal / np.linalg.norm(normal)
            right, front = np.array([x+.11*y, .11*x-y]) / np.hypot(1., .11)
            with self.subTest(name=name):
                self.assertGreater(front, .6)
                self.assertGreater(-.57*right + .76*up - .31*front, 0.)

    def test_bun_has_a_broad_pale_unfilled_cut_and_low_rounded_shape(self):
        whole, = [p for p in self.buns.parts if p.name.endswith("整包")]
        half, = [p for p in self.buns.parts if p.name.endswith("半包")]
        w, d, h = np.ptp(whole.verts, axis=0)
        self.assertTrue(8. < w < 10. and .92 < d/w < 1.08 and .42 < h/w < .64)
        # 半包是斜放的，沿白芯短轴量前后厚度，不把转过来的切面宽算进去。
        _, axes = np.linalg.eigh(np.cov(_white(half)[:, :2].T))
        self.assertLess(np.ptp(np.asarray(half.verts)[:, :2] @ axes[:, 0]), .65*d)
        # 用朝相机的投影面积量白芯，几粒白点或只有一圈浅色边都不够。
        a, b, c = np.asarray(half.verts)[half.faces].transpose(1, 0, 2)
        front = np.maximum(0., .5*np.cross(b-a, c-a) @ [.11, -1., 0.])/np.hypot(1., .11)
        r, g, blue = np.asarray(half.colors)[half.faces].mean(1).T
        pale = (g > 190) & (blue > 140) & (r-g < 40)
        self.assertGreater(front[pale].sum(), 18.)
        self.assertLess(front[pale].sum(), front.sum()*.95)
        self.assertGreater(np.ptp(_white(half)[:, 0]), .79*w)

    def test_bread_clears_the_rim_when_sliding(self):
        for dish in (self.toast, self.buns):
            plate = dish.parts[0]
            surface = _Surface()
            surface.add(plate)
            x, y, z = np.asarray(plate.verts).T
            diameter = np.ptp(x+.11*y)/np.hypot(1., .11)
            # 同时取两轴的最大位移，沿径向外探圆盘；木盘四角取各自的切向极值。
            reach = diameter*np.hypot(.014, .0105)
            for part in dish.parts:
                if part.name.split(" · ")[0] in RIGID:
                    continue
                points = np.asarray(part.verts)
                for u, v, h in points[points[:, 2] < z.max()]:
                    if dish is self.buns:
                        scale = 1 + reach/np.hypot(u, v)
                        heights = [surface(u*scale, v*scale)]
                    else:
                        heights = [surface(u+dx*diameter, v+dy*diameter)
                                   for dx in (-.014, .014) for dy in (-.0105, .0105)]
                    self.assertGreaterEqual(min(heights), 0., part.name)
                    self.assertGreaterEqual(h, max(heights)-1e-6, part.name)

    def test_hong_kong_crackle_has_irregular_raised_golden_scales(self):
        whole, = [p for p in self.buns.parts if p.name.endswith("整包")]
        x, y, z = np.asarray(whole.verts).T
        center = _center(whole)
        r, g, b = np.asarray(whole.colors)[z > .66*z.max()].T
        self.assertGreater(np.median(r-g), 34)
        self.assertGreater(np.median(g-b), 65)
        self.assertGreater(np.ptp(g), 72)
        # 取顶壳实高，沿三条弦找两边都鼓起的裂谷，排除彩绘平网格。
        skin = _Surface()
        skin.add(whole)
        widths = []
        for off in (-1.2, 0., 1.2):
            line = np.array([skin(center[0]+u, center[1]+off) for u in np.arange(-3., 3., .04)])
            dips = [i for i in range(9, len(line)-9) if line[i-1] > line[i] <= line[i+1]
                    and min(line[i-9:i].max(), line[i+1:i+10].max()) > line[i]+.07]
            widths.extend(.04*np.diff(dips))
        self.assertGreaterEqual(len(widths), 6)
        self.assertGreater(np.ptp(widths), .55)


if __name__ == "__main__":
    unittest.main()
