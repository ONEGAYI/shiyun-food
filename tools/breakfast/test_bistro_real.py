"""从实模量刀口、餐盘落座、蘑菇出水和奶油贴汤的高度（厘米）。"""
from dataclasses import replace
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _low_view(part):
    # SDK 装盘的正面为 (.11, -1)，入格仰角 26°。把深度平移到正值供 _Surface 探高。
    x, y, z = np.asarray(part.verts).T
    a = np.deg2rad(26)
    u = (x+.11*y)/np.hypot(1., .11)
    d = (.11*x-y)/np.hypot(1., .11)
    return np.stack([u, np.cos(a)*z-np.sin(a)*d, 15+np.cos(a)*d+np.sin(a)*z], axis=1)


class Bistro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.steak = dish(Recipe("bistro", "steak", "牛排"))
        cls.soup = dish(Recipe("bistro", "mushroom_soup", "奶油蘑菇汤"))

    def test_seared_strip_and_slices_show_rosy_faces_at_the_low_angle(self):
        joint, = _parts(self.steak, "西冷")
        cuts = _parts(self.steak, "西冷切片")
        self.assertGreaterEqual(len(cuts), 3)
        self.assertGreater(np.ptp(joint.verts, axis=0)[0], 6.)
        front = _Surface()
        for p in [joint, *cuts]:
            front.add(replace(p, verts=_low_view(p).tolist()))
        for p in [joint, *cuts]:
            v = np.array(p.verts)
            r, g, b = np.array(p.colors).T
            pink = (r > 173) & (r-g > 48) & (b > 74) & (g-b < 30)
            self.assertGreater(np.ptp(v[pink, 2]), 1.15)
            self.assertLess(max(v[pink, 2]), max(v[:, 2]))
            self.assertLess(p.rough, .31)
            faces = np.asarray(p.faces)
            facets = _low_view(p)[faces[pink[faces].all(axis=1)]]
            a, b, c = facets.transpose(1, 0, 2)
            projected = np.cross(b-a, c-a)[:, 2]
            self.assertGreater(np.maximum(0., projected).sum()/2, 3.)
            if p is not joint:
                # 按每个三角形重心的深度剔除被下一片遮住的粉芯。
                visible = [area/2 for area, (x, y, d) in zip(projected, facets.mean(axis=1))
                           if area > 0 and front(x, y)-d < .001]
                self.assertGreater(sum(visible), 3.5)
        surface = np.array(joint.colors)[np.array(joint.verts)[:, 2] > 2.]
        # 煎面有深焦条和琥珀亮斑，不能只是单色的红褐块。
        self.assertGreater(np.mean(surface[:, 0] < 86), .06)
        self.assertGreater(np.mean(surface[:, 0] > 155), .08)

    def test_meat_and_sides_touch_the_plate_and_leave_room_to_slide(self):
        plate, = _parts(self.steak, "青釉 · 白瓷餐盘")
        radius = np.hypot(*np.asarray(plate.verts).T[:2])
        floor = max(radius[np.array(plate.verts)[:, 2] == 0.])
        self.assertGreaterEqual(len(_parts(self.steak, "花梗")), 2)
        self.assertGreaterEqual(len(_parts(self.steak, "烤薯角")), 3)
        juice, = _parts(self.steak, "酱汁底 · 肉汁")
        self.assertLess(juice.rough, .23)
        self.assertLess(np.ptp(juice.verts, axis=0)[2], .12)
        for p in self.steak.parts:
            if p.name.split("·")[0].strip() in RIGID:
                continue
            x, y, z = np.array(p.verts).T
            self.assertGreaterEqual(min(z), -1e-6, p.name)
            self.assertLess(max(np.hypot(x, y))+.035*max(radius), floor, p.name)
            if p.name in ("西冷", "西冷切片", "烤薯角"):
                self.assertLess(min(z), .08, p.name)

    def test_broccoli_rests_on_stem_and_crown(self):
        # 按花梗分朵检查，不能用另一朵贴盘的花蕾替斜立的梗尖作支点。
        parts = self.steak.parts
        starts = [i for i, p in enumerate(parts) if p.name == "花梗"]
        for start, end in zip(starts, starts[1:]+[len(parts)]):
            with self.subTest(stem=start):
                crown = [v for p in parts[start:end] if p.name == "花蕾" for v in p.verts]
                self.assertLess(min(z for _, _, z in parts[start].verts), .08)
                self.assertLess(min(z for _, _, z in crown), .08)

    def test_cream_on_bisque_in_wide_white_rim(self):
        dishware, = _parts(self.soup, "釉碗 · 白瓷汤盘")
        broth, = _parts(self.soup, "汤底 · 奶油蘑菇")
        rim = max(np.hypot(*np.asarray(dishware.verts).T[:2]))
        reach = max(np.hypot(*np.asarray(broth.verts).T[:2]))
        self.assertTrue(.64 < reach/rim < .83)
        self.assertGreater(np.median(dishware.colors, axis=0).min(), 215)
        self.assertTrue(140 < np.median(broth.colors, axis=0)[2] < 203)
        edge = np.asarray(broth.verts)[np.hypot(*np.asarray(broth.verts).T[:2]) > reach-.01]
        self.assertLess(min(np.linalg.norm(np.array(dishware.verts)-edge[0], axis=1)), .04)
        level = _Surface()
        level.add(broth)
        drizzle = _parts(self.soup, "汤底 · 淋奶油")
        self.assertGreater(np.ptp(np.vstack([p.verts for p in drizzle]), axis=0)[0], 8.)
        for p in drizzle:
            self.assertIn(p.name.split(" · ")[0], RIGID)
            self.assertGreater(np.mean(p.colors), np.mean(broth.colors)+25)
            gap = [z-level(x, y) for x, y, z in p.verts]
            self.assertLess(min(gap), .005)
            self.assertTrue(.01 < max(gap) < .09)

    def test_mushroom_slices_are_browned_and_partly_dipped(self):
        broth, = _parts(self.soup, "汤底 · 奶油蘑菇")
        level = _Surface()
        level.add(broth)
        slices = _parts(self.soup, "褐菇切片")
        self.assertGreaterEqual(len(slices), 3)
        self.assertGreaterEqual(len(_parts(self.soup, "黑胡椒")), 15)
        self.assertGreaterEqual(len(_parts(self.soup, "欧芹")), 3)
        for p in slices:
            x, y, z = np.asarray(p.verts).T
            self.assertGreater(min(np.ptp(x), np.ptp(y)), 2.1)
            self.assertLess(np.ptp(z), 1.25)
            self.assertGreater(np.ptp(np.asarray(p.colors)[:, 1]), 117)
            gap = [h-level(a, b) for a, b, h in p.verts]
            self.assertLess(min(gap), -.07)
            self.assertGreater(max(gap), .15)
            self.assertLess(max(np.hypot(x, y)), 6.)

    def test_parsley_and_cracked_pepper_sit_on_soup_not_inside_caps(self):
        broth, = _parts(self.soup, "汤底 · 奶油蘑菇")
        liquid, solids = _Surface(), _Surface()
        liquid.add(broth)
        for p in _parts(self.soup, "褐菇切片"):
            solids.add(p)
        for name in ("欧芹", "黑胡椒"):
            parts = _parts(self.soup, name)
            with self.subTest(garnish=name):
                for p in parts:
                    gap = [z-liquid(x, y) for x, y, z in p.verts]
                    self.assertLess(min(gap), 0.)
                    self.assertGreater(max(gap), 0.)
                # 叶尖不进菇盖，胡椒的边缘也不能穿进菇盖或叶片。
                self.assertGreater(min(z-solids(x, y) for p in parts for x, y, z in p.verts), -.02)
            if name == "欧芹":
                for p in parts:
                    solids.add(p)


if __name__ == "__main__":
    unittest.main()
