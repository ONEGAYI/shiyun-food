"""麻辣小龙虾实模：整虾比例、成对开钳和堆叠落点。尺寸为厘米。"""
from dataclasses import replace
from math import hypot
import unittest

import numpy as np

from leafy_sides import _Bed
from noodler import _Surface
import recipes
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID


def _parts(group, name):
    return [part for part in group if part.name == name]


def _span(part):
    # 取食材自身的长宽高，不让侧卧角度改变比例判断。
    points = np.asarray(part.verts)
    _, _, axes = np.linalg.svd(points-points.mean(axis=0), full_matrices=False)
    return sorted(np.ptp(points @ axes.T, axis=0), reverse=True)


def _crosses(a, b):
    offset = len(a.verts)
    other = [(i+offset, j+offset, k+offset) for i, j, k in b.faces]
    return _pierced(replace(a, verts=a.verts+b.verts, faces=a.faces+other))


class Crayfish(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plate = recipes.dish(recipes.Recipe("river_crayfish", "crayfish", "小龙虾"))
        cls.groups = []
        for part in cls.plate.parts:
            if part.name.split(" · ")[0] in RIGID:
                continue
            if part.name in {"头胸甲", "干辣椒段", "蒜瓣", "花椒", "香菜茎"}:
                cls.groups.append([])
            cls.groups[-1].append(part)
        cls.whole = [g for g in cls.groups if g[0].name == "头胸甲"]

    def test_thick_glossy_carapace_and_tail_curled_under_belly(self):
        self.assertGreaterEqual(len(self.whole), 6)
        for group in self.whole:
            head = group[0]
            belly, = _parts(group, "卷腹甲")
            length, width, depth = _span(head)
            self.assertGreater(length, 3.)
            self.assertGreater(depth, length*.45)
            self.assertGreater(width, 1.7)
            for part in (head, belly):
                self.assertLess(part.rough, .24)
                r, g, b = np.asarray(part.colors).T
                self.assertGreater(np.mean((r > 180) & (r-g > 100) & (b < 65)), .52)
                self.assertGreater(np.ptp(g), 65.)
            eyes = _parts(group, "虾眼")
            self.assertEqual(len(eyes), 2)
            self.assertLess(np.mean(eyes[0].colors), 50.)
            # 尾扇朝头部回折，不能和直身海虾一样伸在腹甲最远端。
            eye = np.mean([p.verts for p in eyes], axis=(0, 1))
            tip = np.mean(np.vstack([p.verts for p in _parts(group, "尾扇")]), axis=0)
            far = np.linalg.norm(belly.verts-eye, axis=1).max()
            self.assertGreater(far-np.linalg.norm(tip-eye), length*.22)
            self.assertGreater(np.linalg.norm(tip-np.mean(head.verts, axis=0)), width*.94)

    def test_two_thick_claws_with_open_fingers_and_folded_legs(self):
        for group in self.whole:
            palms = _parts(group, "螯掌")
            fingers = _parts(group, "钳指")
            self.assertEqual(len(palms), 2)
            self.assertEqual(len(fingers), 4)
            self.assertEqual(len(_parts(group, "螯臂")), 2)
            for arm in _parts(group, "螯臂"):
                self.assertFalse(_pierced(arm), "钳臂急弯处不能穿过自己的外壳")
            for i, palm in enumerate(palms):
                length, width, depth = _span(palm)
                self.assertGreater(width, .84)
                self.assertGreater(depth, .48)
                a, b = fingers[2*i:2*i+2]
                self.assertGreater(length+_span(a)[0], 2.6)
                self.assertGreater(np.linalg.norm(np.mean(a.verts, axis=0)
                                                  - np.mean(b.verts, axis=0)), .51)
                for finger in (a, b):
                    distance = np.linalg.norm(np.array(palm.verts)[:, None]-finger.verts, axis=2)
                    self.assertLess(distance.min(), .24)
            self.assertEqual(len(_parts(group, "步足")), 8)
            whiskers = _parts(group, "触须")
            self.assertEqual(len(whiskers), 2)
            self.assertGreater(min(_span(p)[0] for p in whiskers), 2.)

    def test_whiskers_grow_from_the_shell_clear_of_eyes_and_pincers(self):
        for i, group in enumerate(self.whole):
            for whisker in _parts(group, "触须"):
                self.assertTrue(_crosses(group[0], whisker), f"第 {i+1} 只虾的须根脱离头胸甲")
                for obstacle in _parts(group, "虾眼")+_parts(group, "钳指"):
                    self.assertFalse(_crosses(whisker, obstacle), f"第 {i+1} 只虾的须穿过{obstacle.name}")

    def test_walking_legs_join_the_shell_behind_the_arms(self):
        for i, group in enumerate(self.whole):
            for leg in _parts(group, "步足"):
                self.assertTrue(_crosses(group[0], leg), f"第 {i+1} 只虾的步足脱离头胸甲")
                for arm in _parts(group, "螯臂"):
                    self.assertFalse(_crosses(arm, leg), f"第 {i+1} 只虾的步足穿过螯臂")

    def test_garnishes_have_support_even_without_whiskers(self):
        # 须能挡住下落路径，却不能独自托住小料。按整段干椒或整枝香菜一起探高。
        bed = _Bed()
        for i, group in enumerate(self.groups):
            if group[0].name != "头胸甲":
                with self.subTest(group=i+1, garnish=group[0].name):
                    gap = -max(bed.support(p.verts, ((a, c, b) for a, b, c in p.faces))[0]
                               for p in group)
                    self.assertLess(gap, .02, "移除触须后小料悬空")
            for part in group:
                if part.name != "触须":
                    bed.add(part)

    def test_whole_crayfish_and_spices_rest_in_the_sauced_well(self):
        china, = _parts(self.plate.parts, "青釉 · 碟")
        diameter = np.ptp(china.verts, axis=0)[0]
        oil, = _parts(self.plate.parts, "酱汁底 · 麻辣红油")
        self.assertLess(oil.rough, .23)
        self.assertGreater(np.ptp(oil.verts, axis=0).min(), .12)
        for name, count in (("干辣椒段", 6), ("蒜瓣", 4), ("花椒", 8)):
            self.assertGreaterEqual(len(_parts(self.plate.parts, name)), count)
        top = _Surface()
        levels = []
        for group in self.groups:
            points = np.vstack([p.verts for p in group])
            self.assertGreaterEqual(points[:, 2].min(), -1e-6)
            radii = np.linalg.norm(points[:, :2], axis=1)
            lip = np.interp(points[:, 2], [0., .144, .475, .93, 1.24],
                            [.39, .412, .44, .465, .4825])
            self.assertGreater(np.min(lip*diameter*.998 - radii), diameter*hypot(.014, .0105))
            gap = min(z-max(0., top(x, y)) for x, y, z in points)
            self.assertGreater(gap, -.025, group[0].name)
            self.assertLess(gap, .1, group[0].name)
            if group[0].name == "头胸甲":
                # 不能靠悬出去的细须独自支撑整只龙虾。
                shell = [p for p in group if p.name in ("头胸甲", "卷腹甲", "螯臂", "螯掌")]
                self.assertLess(min(z-max(0., top(x, y)) for p in shell
                                    for x, y, z in p.verts), .1)
                levels.append(np.mean(group[0].verts, axis=0)[2])
            for part in group:
                top.add(part)
        self.assertGreater(np.ptp(levels), 1.5)


if __name__ == "__main__":
    unittest.main()
