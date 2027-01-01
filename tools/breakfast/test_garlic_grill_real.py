"""蒜蓉烧烤实模：纵剖的长茄、翻波的半壳和调料落点。单位为厘米。"""
from dataclasses import replace
from math import ceil, floor
import unittest

import numpy as np

from compact import _round_positions
from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID, from_kitchen, refine_tops


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _local(p):
    xy = np.asarray(p.verts)[:, :2]
    _, frame = np.linalg.eigh(np.cov(xy.T))
    frame = frame[:, ::-1]  # 长轴、短轴
    center = .5*((xy @ frame).min(0)+(xy @ frame).max(0)) @ frame.T
    return center, frame, (xy-center) @ frame


class GarlicGrill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.egg = dish(Recipe("garlic_grill", "grilled_eggplant", "烤茄子"))
        cls.reef = dish(Recipe("garlic_grill", "grilled_oysters", "烤生蚝"))

    def test_plate_contact_and_room_to_slide(self):
        for k in (self.egg, self.reef):
            plate = k.parts[0]
            self.assertIn(plate.name.split("·")[0].strip(), RIGID)
            floor = _Surface()
            floor.add(plate)
            shift = np.ptp(np.array(plate.verts), axis=0).max()
            for body in _parts(k, "带蒂长茄") + _parts(k, "蚝壳"):
                self.assertAlmostEqual(min(z-floor(x, y) for x, y, z in body.verts), 0., delta=.01)
                for dx in (-.014*shift, .014*shift):
                    for dy in (-.0105*shift, .0105*shift):
                        clearance = min(z-floor(x+dx, y+dy) for x, y, z in body.verts)
                        self.assertGreaterEqual(clearance, -1e-5)
            _, faces = refine_tops(*from_kitchen(k))
            self.assertLessEqual(len(faces), 50000)

    def test_crinkled_skins_and_shells_do_not_pierce_themselves(self):
        for k in (self.egg, self.reef):
            v, f = refine_tops(*from_kitchen(k))
            xyz = v[:, :3].astype("<f4").astype(float)
            _round_positions(xyz, f, 8192)
            xyz *= np.ptp(k.parts[0].verts, axis=0).max()
            start = 0
            for part in k.parts:
                end = start + (len(part.verts) if part.smooth else 3*len(part.faces))
                if part.name in ("带蒂长茄", "蚝壳", "蚝肉"):
                    for stage, points in (("原模", np.asarray(part.verts)), ("L3 取整", xyz[start:end])):
                        # 沿盘宽逐厘米检查；横跨边界的三角面同时计入相邻两段。
                        faces = np.asarray(part.faces)
                        x = points[faces, 0]
                        low, high = x.min(1), x.max(1)
                        for a in range(floor(x.min()), ceil(x.max())):
                            nearby = faces[(low <= a+1) & (high >= a)]
                            with self.subTest(part=part.name, stage=stage, strip=a):
                                self.assertFalse(_pierced(replace(part, verts=points, faces=nearby)))
                start = end

    def test_whole_purple_eggplant_opens_to_a_long_garlic_channel(self):
        body, = _parts(self.egg, "带蒂长茄")
        center, frame, xy = _local(body)
        length, width = np.ptp(xy, axis=0)
        self.assertGreater(length, 2.45*width)
        ends = [np.ptp(xy[xy[:, 0]*s > .39*length, 1]) for s in (-1, 1)]
        self.assertLess(min(ends), max(ends)*.57)
        r, g, b = np.asarray(body.colors).T
        self.assertGreater(np.mean((g < 62) & (b > g+14)), .15)
        self.assertGreater(np.mean((r > 202) & (g > 150) & (b < g-18)), .12)
        top = _Surface()
        top.add(body)
        for x in (-.18*length, 0., .18*length):
            strip = xy[np.abs(xy[:, 0]-x) < .3, 1]
            lo, hi = strip.min(), strip.max()
            left, mid, right = [top(*(center+frame @ (x, lo+u*(hi-lo)))) for u in (.11, .5, .89)]
            self.assertGreater(mid, .35)
            self.assertGreater(min(left, right)-mid, .29)
        garlic = [np.mean(p.verts, axis=0)[:2] for p in _parts(self.egg, "金蒜")]
        x, y = ((garlic-center) @ frame).T
        self.assertGreater(np.ptp(x), .64*length)
        self.assertLess(np.percentile(abs(y), 95), .31*width)

    def test_distinct_wavy_shells_hold_plump_dark_fringed_oysters(self):
        shells = _parts(self.reef, "蚝壳")
        meat = _parts(self.reef, "蚝肉")
        self.assertGreaterEqual(len(shells), 3)
        self.assertEqual(len(meat), len(shells))
        occupied = _Surface()
        for shell, oyster in zip(shells, meat):
            self.assertTrue(all(occupied(x, y) < 0 for x, y, z in shell.verts))
            occupied.add(shell)
            center, frame, xy = _local(shell)
            length, width = np.ptp(xy, axis=0)
            self.assertGreater(length, 1.27*width)
            z = np.asarray(shell.verts)[:, 2]
            angle = np.arctan2(xy[:, 1]/width, xy[:, 0]/length)
            peaks = [z[abs(angle-a) < .18].max() for a in np.linspace(-3., 3., 20)]
            self.assertGreater(np.ptp(peaks), .43)
            self.assertGreater(np.mean(peaks)-occupied(*center), .9)
            light = np.min(shell.colors, axis=1)
            self.assertGreater(np.mean(light > 200), .08)
            self.assertGreater(np.mean(light < 105), .2)
            belly = np.array(oyster.verts)
            self.assertGreater(np.ptp(belly[:, 2]), 1.)
            self.assertGreater(np.ptp((belly[:, :2]-center) @ frame[:, 0]), length*.49)
            self.assertAlmostEqual(min(z-occupied(x, y) for x, y, z in belly), 0., delta=.045)
            red = np.array(oyster.colors)[:, 0]
            self.assertTrue(red.min() < 87 and red.max() > 215)

    def test_seasoning_sits_on_the_food(self):
        for k in (self.egg, self.reef):
            self.assertGreater(len(_parts(k, "金蒜")), 85)
            self.assertGreater(len(_parts(k, "葱花")), 10)
            self.assertGreater(len(_parts(k, "红椒")), 4)
            top = _Surface()
            for p in k.parts[1:]:
                if p.name in ("金蒜", "葱花", "红椒"):
                    gap = min(z-top(x, y) for x, y, z in p.verts)
                    self.assertTrue(-.10 < gap < .01, (p.name, gap))
                top.add(p)


if __name__ == "__main__":
    unittest.main()
