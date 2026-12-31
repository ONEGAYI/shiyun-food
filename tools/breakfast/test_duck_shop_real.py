"""卤鸭腿实模：带骨斩件沿原来的腿形排回浅碟。"""
import unittest

import numpy as np

import recipes
from noodler import _Surface
from tray_mesh import RIGID


class BraisedDuckLeg(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        dish = recipes.dish(recipes.Recipe("duck_shop", "braised_duck_leg", "卤鸭腿"))
        cls.parts = dish.parts
        cls.duck = [p for p in cls.parts if p.name.startswith("带皮鸭腿 · ")]

    def test_chopped_thigh_and_connected_shank(self):
        self.assertTrue(4 <= len(self.duck) <= 6)
        leg = np.vstack([p.verts for p in self.duck])
        self.assertGreater(np.ptp(leg[:, 0]), 14.)
        # 后腿先宽展，胫骨露出一截细杆，末端又鼓起一对关节。
        width = [np.ptp(p.verts, axis=0)[1] for p in self.duck]
        self.assertGreater(max(width), 6.5)
        self.assertGreater(max(width), 1.28*min(width))
        shank, = (p for p in self.duck if p.name.endswith("胫骨"))
        x, _, z = np.asarray(shank.verts).T
        tip = x.max()-x
        shaft = np.ptp(z[(tip > 1.6) & (tip < 3.2)])
        self.assertTrue(.45 < shaft < 1.1)
        self.assertGreater(np.ptp(z[tip < 1.]), 1.48*shaft)
        self.assertGreater(z.max(), 3.)
        for p in self.duck:
            # 斩件连皮带肉，每条边都有反向边，实体向外。
            xyz, f = np.asarray(p.verts), np.asarray(p.faces)
            a, b = f.ravel(), np.roll(f, 1, axis=1).ravel()
            np.testing.assert_array_equal(np.sort(a*len(xyz)+b), np.sort(b*len(xyz)+a))
            u, v, w = xyz[f].transpose(1, 0, 2)
            self.assertGreater((u*np.cross(v, w)).sum()/6, 8.)

    def test_skin_does_not_fold_back_into_the_cut(self):
        # 皮下薄脂的厚度接近毛孔起伏，沿同一刀面放样时，相邻三角不能反折重叠。
        for p in self.duck:
            f = np.asarray(p.faces)
            a, b, c = np.asarray(p.verts)[f].transpose(1, 0, 2)
            normals = np.cross(b-a, c-a)
            normals /= np.linalg.norm(normals, axis=1)[:, None]
            i, j = f.ravel(), np.roll(f, 1, axis=1).ravel()
            pair = np.argsort(np.minimum(i, j)*len(p.verts)+np.maximum(i, j))
            n, m = normals[pair//3].reshape(-1, 2, 3).transpose(1, 0, 2)
            self.assertGreater((n*m).sum(axis=1).min(), -.85)

    def test_lacquered_skin_and_exposed_layers(self):
        for p in self.duck:
            self.assertLess(p.rough, .24)
            xyz = np.asarray(p.verts)
            # 正面左下的斜刀口，有贴在皮下的浅脂、肌肉纤维和包着深色髓心的硬骨。
            depth = xyz @ [.70, .70, -.23]
            face = depth < depth.min()+.24
            muscle = xyz[face]
            z = muscle[:, 2]
            r, g, b = np.asarray(p.colors)[face].T
            bone = (z < .62*z.max()) & (r > 215) & (g > 160) & (b > 95)
            self.assertGreater(bone.sum(), 15)
            center = muscle[bone].mean(0)
            distance = np.linalg.norm(muscle-center, axis=1)
            self.assertTrue(.31 < np.median(distance[bone]) < .65)
            self.assertLess(np.median(r[distance < .23]), 115)
            lean = (distance > .78) & (r-g > 32) & (b > 58) & (g < 158)
            self.assertGreater(lean.mean(), .20)
            self.assertGreater(np.ptp(np.percentile(g[lean], [10, 90])), 28.)
            fat = (z > .68*z.max()) & (g > 164) & (r > 222)
            self.assertGreater(np.ptp(muscle[fat, 0]), 2.)
            # 皮背的卤色深、浅不一，不能与刀面的浅脂混成一色。
            top = (~face) & (xyz[:, 2] > .77*z.max())
            red, green, _ = np.asarray(p.colors)[top].T
            self.assertTrue(95 < np.median(red) < 180)
            self.assertGreater(np.median(red-green), 62)
            self.assertGreater(np.ptp(np.percentile(green, [10, 90])), 29.)

    def test_skin_has_fine_oil_and_pore_contrast(self):
        # 只量皮面相距两毫米以内的色差，不能靠换一块肉的卤色代替毛孔。
        for p in self.duck:
            xyz, rgb, f = map(np.asarray, (p.verts, p.colors, p.faces))
            skin = (xyz[:, 2] > 1.9) & (rgb[:, 2] < 68)
            i, j = f.ravel(), np.roll(f, 1, axis=1).ravel()
            near = skin[i] & skin[j] & (np.linalg.norm(xyz[i]-xyz[j], axis=1) < .2)
            self.assertGreater(np.sum(near & (rgb[i, 0]-rgb[j, 0] > 78)), 30)

    def test_braise_and_blanch_on_the_flat_well(self):
        plate, = (p for p in self.parts if p.name == "青釉 · 碟")
        radius = np.asarray(plate.verts)[:, 0].max()
        sauce = [p for p in self.parts if p.name.startswith("酱汁底 · ")]
        self.assertEqual(len(sauce), 1)
        x, y, z = np.asarray(sauce[0].verts).T
        self.assertLess(sauce[0].rough, .20)
        self.assertAlmostEqual(z.min(), 0.)
        self.assertTrue(.06 < z.max() < .18)
        self.assertTrue(6.2 < np.hypot(x, y).max() < .78*radius)
        greens = [p for p in self.parts if p.name == "菜心"]
        self.assertTrue(2 <= len(greens) <= 4)
        for p in greens:
            red, g, b = np.asarray(p.colors).T
            self.assertGreater(np.ptp(g), 110)
            self.assertGreater(np.median(g-b), 64)
            # 叶片可以搭上相邻的叶片，浅色菜梗不能只靠叶尖支撑而悬空。
            xyz = np.asarray(p.verts)
            stem = xyz[red > 180, :2].mean(0)
            self.assertLess(xyz[np.linalg.norm(xyz[:, :2]-stem, axis=1) < 1., 2].min(), .12)

        # 斜刀口上下遮挡，沿刀面法向而非垂直投影检查相邻两块是否分开。
        intervals = sorted((d.min(), d.max()) for p in self.duck
                           for d in [np.asarray(p.verts) @ [.70, .70, -.23]])
        for (_, end), (start, _) in zip(intervals, intervals[1:]):
            self.assertTrue(0 < start-end < .55)
        surface = _Surface()
        wall = sorted((x, z) for x, y, z in plate.verts
                      if 0 <= x < .98*radius and abs(y) < 1e-6 and z >= 0)
        r, h = np.asarray(wall).T
        for p in self.parts:
            if p.name.split("·")[0].strip() in RIGID:
                continue
            x, y, z = np.asarray(p.verts).T
            reach = np.hypot(x, y)+.035*radius
            self.assertLess(reach.max(), r.max())
            self.assertTrue((z >= np.interp(reach, r*np.cos(np.pi/64), h)-1e-6).all())
            gap = (z.min() if p.name.startswith("带皮鸭腿 · ") else
                   min(c-max(0., surface(a, b)) for a, b, c in p.verts))
            self.assertTrue(-.08 <= gap <= .01, (p.name, gap))
            surface.add(p)


if __name__ == "__main__":
    unittest.main()
