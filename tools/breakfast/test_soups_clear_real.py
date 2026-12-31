"""三道清汤：食材过水线、切面的颜色分层与端盘滑移余量。"""
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


class ClearSoups(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.melon = dish(Recipe("soups_clear", "melon_rib_soup", "冬瓜排骨汤"))
        cls.corn = dish(Recipe("soups_clear", "corn_chicken_soup", "玉米胡萝卜鸡汤"))
        cls.beef = dish(Recipe("soups_clear", "radish_beef_soup", "萝卜牛肉汤"))

    def test_waterline_immersed_cuts_and_sliding_clearance(self):
        for k in (self.melon, self.corn, self.beef):
            bowl, = _parts(k, "青釉 · 碗")
            radius, depth = max(x for x, _, _ in bowl.verts), -min(z for _, _, z in bowl.verts)
            liquid, = [p for p in k.parts if p.name.startswith("汤底 · ")]
            self.assertAlmostEqual(max(np.hypot(x, y) for x, y, _ in liquid.verts),
                                   .922*radius, delta=.06)
            bed = _Surface()
            bed.add(liquid)
            for p in k.parts:
                if p.name.split(" · ")[0] in RIGID:
                    continue
                x, y, z = np.array(p.verts).T
                # 按实际斜壁内径和最大惯性位移检验，深处不能穿过碗腹。
                room = np.interp(-z/depth, (0, .34, .573, .74), (.922, .858, .719, .53))
                self.assertLess(-min(z), .74*depth)
                self.assertTrue((np.hypot(x, y)/radius+.035 < room*np.cos(np.pi/64)).all(),
                                (p.name, p.verts[0]))
                if p.name in ("葱段", "香菜叶"):
                    gap = min(c-bed(a, b) for a, b, c in p.verts)
                    self.assertTrue(-.12 < gap < .025, (p.name, gap))
                else:
                    if p.name != "玉米粒":
                        self.assertLess(min(z), -.08, p.name)
                        self.assertGreater(max(z), .18, p.name)
                    bed.add(p)

    def test_melon_has_a_pale_heart_and_ribs_have_open_bones(self):
        melon, ribs = _parts(self.melon, "冬瓜"), _parts(self.melon, "小排")
        self.assertGreaterEqual(len(melon), 5)
        self.assertGreaterEqual(len(ribs), 4)
        for p in melon:
            r, g, b = np.array(p.colors).T
            self.assertGreater((g-r).max(), 25)
            self.assertGreater(np.mean((r > 210) & (b > 178)), .2)
            self.assertGreater(np.ptp(np.array(p.verts)[:, 2]), 1.4)
        for p in ribs:
            # 露出水面的骨环包住骨髓，不把整块肉涂成一种颜色。
            points = np.array(p.verts)
            _, g, _ = np.array(p.colors).T
            dark = points[(g < 75) & (points[:, 2] > .02)]
            ivory = points[(g > 212) & (points[:, 2] > .02)]
            self.assertGreater(len(dark), 3)
            self.assertGreater(len(ivory), 5)
            self.assertLess(np.linalg.norm(dark[:, None]-ivory, axis=2).min(), .28)

    def test_cut_cobs_show_pith_and_tight_rings_of_kernels(self):
        cobs, grains = _parts(self.corn, "玉米芯"), _parts(self.corn, "玉米粒")
        self.assertGreaterEqual(len(cobs), 2)
        for cob in cobs:
            xyz = np.array(cob.verts)
            origin = xyz.mean(axis=0)
            axis = np.linalg.eigh(np.cov(xyz.T))[1][:, -1]
            along = (xyz-origin) @ axis
            near = [p for p in grains if np.linalg.norm(np.mean(p.verts, axis=0)-origin) < 2.]
            self.assertGreaterEqual(len(near), 36)
            self.assertGreater(np.ptp(along), 1.85)
            # 每粒的根都要扎进芯里，粒冠才从芯的外缘鼓出来。
            for p in near:
                q = np.array(p.verts)-origin
                radial = np.linalg.norm(q-np.outer(q @ axis, axis), axis=1)
                self.assertLess(radial.min(), 1.)
                self.assertGreater(radial.max(), 1.34)
        for name in ("胡萝卜", "带皮鸡块"):
            cuts = _parts(self.corn, name)
            self.assertGreaterEqual(len(cuts), 4)
            r, g, b = np.vstack([p.colors for p in cuts]).T
            if name == "胡萝卜":
                self.assertGreater(np.median(r-g), 95)
            else:
                self.assertGreater(np.ptp(g), 85)

    def test_chicken_shows_skin_and_meat_not_a_row_of_marrow_holes(self):
        pieces = _parts(self.corn, "带皮鸡块")
        visible = [np.asarray(p.colors)[np.asarray(p.verts)[:, 2] > .1] for p in pieces]
        # 煲汤斩件中既有露髓的腿骨，也有带皮的厚肉，不用同一种肋排断面。
        cut_bones = [np.min(g) < 90 for _, g, _ in (c.T for c in visible)]
        self.assertIn(True, cut_bones)
        self.assertGreaterEqual(cut_bones.count(False), 2)
        self.assertGreater(sum(np.any((g > 188) & (r-b > 55))
                               for r, g, b in (c.T for c in visible)), 2)

    def test_beef_fibres_pale_radish_and_three_stock_colours(self):
        meat, radish = _parts(self.beef, "清炖牛腩"), _parts(self.beef, "白萝卜")
        self.assertGreaterEqual(len(meat), 5)
        self.assertGreaterEqual(len(radish), 5)
        for p in meat:
            _, g, _ = np.array(p.colors).T
            self.assertGreater(np.mean(g < 88), .25)
            self.assertGreater(np.mean(g > 144), .035)
        self.assertGreater(np.median([b for p in radish for _, _, b in p.colors]), 170)
        pork, chicken, beef = [np.median(next(p.colors for p in k.parts
                                              if p.name.startswith("汤底 · ")), axis=0)
                               for k in (self.melon, self.corn, self.beef)]
        self.assertGreater(pork[2]-chicken[2], 25)
        self.assertGreater(chicken[1]-beef[1], 20)


class Daikon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.beef = dish(Recipe("soups_clear", "radish_beef_soup", "萝卜牛肉汤"))

    def test_low_angle_sidewalls_keep_the_stock_glow(self):
        soup = next(p for p in self.beef.parts if p.name.startswith("汤底 · "))
        xy = np.array(soup.verts)[:, :2]
        for p in _parts(self.beef, "白萝卜"):
            xyz = np.array(p.verts)
            # 入格低机位能看见的下沿，保留同位置汤色的冷暖；侧壁背光要补亮。
            rim = (xyz[:, 2] > .02) & (xyz[:, 2] < .34)
            near = np.linalg.norm(xyz[rim, None, :2]-xy, axis=2).argmin(axis=1)
            r, _, b = np.array(soup.colors)[near].T
            red, _, blue = np.array(p.colors)[rim].T
            self.assertGreater(np.median(red), 237)
            self.assertGreater(np.median(red-blue), .75*np.median(r-b))

    def test_daikon_wet_cut_shows_thicker_pale_core_and_warm_waterline(self):
        for p in _parts(self.beef, "白萝卜"):
            z = np.array(p.verts)[:, 2]
            color = np.array(p.colors)
            # 裸露的厚切面应是偏冷的玉白；浸汤的薄边逐渐透出金褐色。
            top = color[z > .64*z.max()]
            wet = color[abs(z) < .20]
            self.assertGreater(len(wet), 5)
            self.assertLess(np.mean(top.min(axis=1) > 220), .12)
            self.assertGreater(np.median(top[:, 2]), 158)
            self.assertGreater(np.ptp(np.percentile(top[:, 2], [10, 90])), 24)
            warmth = np.median(wet[:, 0]-wet[:, 2])
            self.assertTrue(36 < warmth < 95, warmth)
            self.assertGreater(warmth-np.median(top[:, 0]-top[:, 2]), 19)
            self.assertLess(p.rough, .16)

    def test_daikon_is_cut_into_fans_not_rectangular_blocks(self):
        # 各个朝向都试包围矩形。保留萝卜弧面、向芯收尖，比倒圆角的方块少占两角。
        angles = np.arange(90)*np.pi/180
        axes = np.array([np.cos(angles), np.sin(angles)])
        fullness = []
        for p in _parts(self.beef, "白萝卜"):
            xy = np.array(p.verts)[:, :2]
            a, b, c = xy[np.array(p.faces)].transpose(1, 0, 2)
            cross = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c[:, 0]-a[:, 0])
            area = np.maximum(0, cross).sum()/2
            normal = np.array([-axes[1], axes[0]])
            box = np.ptp(xy @ axes, axis=0)*np.ptp(xy @ normal, axis=0)
            fullness.append(area/min(box))
        self.assertLess(np.median(fullness), .78)

if __name__ == "__main__":
    unittest.main()
