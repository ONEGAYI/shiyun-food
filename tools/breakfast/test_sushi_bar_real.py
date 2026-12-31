"""实模契约：醋饭承托、紫菜卷切面与三角饭团的掰口，单位为厘米。"""
from collections import Counter
from dataclasses import replace
from math import cos, radians, sin
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name.split(" · ")[0] == name]


def _span(part):
    return np.ptp(part.verts, axis=0)


def _area(part):
    a, b, c = np.array(part.verts)[part.faces].transpose(1, 0, 2)
    return np.linalg.norm(np.cross(b-a, c-a), axis=1).sum()/2


def _center(part):
    return np.mean(part.verts, axis=0)[:2]


def _nearest(parts, target):
    return min(parts, key=lambda p: np.linalg.norm(_center(p)-_center(target)))


def _visible_cut(k, pitch):
    # TR01 从 (.11,-1) 看向食物。把朝相机的深度当作高度，量无遮挡的馅心。
    angle = radians(pitch)
    front = np.array([.11, -1., 0.])/np.hypot(1, .11)
    up = np.array([0., 0., 1.])
    view = np.array([np.cross(up, front), up*cos(angle)-front*sin(angle),
                     front*cos(angle)+up*sin(angle)])
    shell, filling = _Surface(), []
    for p in k.parts:
        points = np.asarray(p.verts) @ view.T + [0, 0, 12]
        if p.name == "鲑鱼馅":
            filling.append(points)
        elif p.name != "鲑鱼碎":
            shell.add(replace(p, verts=points))
    return [np.array([(x, y) for x, y, z in piece if z > shell(x, y)]) for piece in filling]


class SushiBar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sushi = dish(Recipe("sushi_bar", "sushi", "寿司"))
        cls.onigiri = dish(Recipe("sushi_bar", "onigiri", "饭团"))

    def test_food_rests_in_a_closed_shallow_tray_even_at_full_drift(self):
        for k in (self.sushi, self.onigiri):
            tray, = _parts(k, "长碟")
            self.assertIn("长碟", RIGID)
            self.assertLess(min(z for x, y, z in tray.verts), -.5)
            surface = _Surface()
            surface.add(tray)
            drift = _span(tray)[0] * np.hypot(.014, .0105)
            for p in k.parts:
                edges = Counter((a, b) for f in p.faces for a, b in zip(f, f[1:]+f[:1]))
                self.assertTrue(all(n == edges[b, a] == 1 for (a, b), n in edges.items()), p.name)
                if p is tray:
                    continue
                self.assertNotIn(p.name.split(" · ")[0], RIGID)
                self.assertGreaterEqual(min(z for x, y, z in p.verts), -1e-6, p.name)
                if p.name in ("手握醋饭", "卷醋饭", "三角白饭", "掰开白饭", "山葵"):
                    foot = [(x, y) for x, y, z in p.verts if z < .06]
                    self.assertGreater(np.ptp(foot, axis=0).min(), .55, p.name)
                    for x, y in foot:
                        dx, dy = np.sign((x, y))*drift
                        self.assertAlmostEqual(surface(x+dx, y+dy), 0., places=5, msg=p.name)

    def test_fish_follows_the_rice_arch_and_drops_beyond_its_ends(self):
        rice = _parts(self.sushi, "手握醋饭")
        self.assertGreaterEqual(len(rice), 2)
        for name in ("鲑鱼刺身", "金枪鱼赤身"):
            fillets = _parts(self.sushi, name)
            self.assertTrue(fillets)
            for p in fillets:
                bed = _nearest(rice, p)
                top = _Surface()
                top.add(bed)
                gap = min(z-top(x, y) for x, y, z in p.verts)
                self.assertTrue(-.13 < gap <= .025, (p.name, gap))
                _, axes = np.linalg.eigh(np.cov(np.asarray(bed.verts)[:, :2].T))
                width, length = np.ptp(np.asarray(bed.verts)[:, :2] @ axes, axis=0)
                self.assertGreater(length/width, 1.45)
                x, y, z = np.asarray(p.verts).T
                along = (np.column_stack([x, y])-_center(bed)) @ axes[:, 1]
                for side in (-1, 1):
                    self.assertGreater(max(side*along), length/2+.38)
                    self.assertLess(np.median(z[side*along > length/2]), z.max()-.42)
                if name == "鲑鱼刺身":  # 橘红鱼肉之间要有成带的亮脂纹。
                    green = np.asarray(p.colors)[:, 1]
                    self.assertGreater(np.percentile(green, 95)-np.median(green), 55)

    def test_roll_filling_is_exposed_inside_rice_and_a_thin_dark_rim(self):
        rolls = _parts(self.sushi, "卷海苔")
        self.assertGreaterEqual(len(rolls), 2)
        a = np.linspace(0, 2*np.pi, 24, endpoint=False)
        rays = np.array([np.cos(a), np.sin(a)])
        for seaweed in rolls:
            rice = _nearest(_parts(self.sushi, "卷醋饭"), seaweed)
            filling = _nearest(_parts(self.sushi, "卷心"), seaweed)
            rims = []
            for p in (seaweed, rice, filling):
                pts = np.array(p.verts)
                rims.append((pts[pts[:, 2] > 1.55, :2] @ rays).max(axis=0))
            self.assertLess(max(rims[0]-rims[1]), .2)
            self.assertGreater(min(rims[1]-rims[2]), .26)
            self.assertGreater(_span(filling)[:2].min(), 1.1)
            self.assertLess(np.mean(seaweed.colors), 75)
            self.assertGreater(np.mean(rice.colors), 195)
            top = _Surface()
            top.add(rice)
            self.assertLess(top(*_center(filling)), max(p[2] for p in filling.verts)-.14)
        ginger = _parts(self.sushi, "姜片")
        self.assertGreaterEqual(len(ginger), 3)
        # 姜片贴在一起，整叠也明显低于卷身。
        pile = np.vstack([p.verts for p in ginger])
        self.assertAlmostEqual(pile[:, 2].min(), 0., places=6)
        self.assertLess(pile[:, 2].max(), .72*min(_span(p)[2] for p in rolls))
        paste, = _parts(self.sushi, "山葵")
        self.assertGreater(np.linalg.norm(_center(paste)-_center(ginger[0])), 1.)

    def test_triangle_keeps_white_shoulders_around_a_folded_nori_strip(self):
        whole, = _parts(self.onigiri, "三角白饭")
        x, y, z = np.asarray(whole.verts).T
        self.assertGreater(z.max(), 5)
        self.assertLess(np.ptp(x[z > .82*z.max()]), .56*np.ptp(x))
        self.assertGreater(np.ptp(x[z < .25*z.max()]), .85*np.ptp(x))
        self.assertGreater(np.mean(whole.colors), 200)
        self.assertGreater(np.ptp(whole.colors, axis=0).min(), 16)
        band = _nearest(_parts(self.onigiri, "饭团海苔"), whole)
        self.assertTrue(.32 < _span(band)[2]/z.max() < .8)
        self.assertLess(_span(band)[0], .83*np.ptp(x))
        self.assertGreater(_span(band)[1], .60*np.ptp(y))
        self.assertAlmostEqual(min(v[2] for v in band.verts), 0., places=4)
        self.assertLess(np.mean(band.colors), 65)

    def test_salmon_flakes_are_framed_in_the_open_rice_both_views(self):
        halves = _parts(self.onigiri, "掰开白饭")
        self.assertTrue(halves)
        fillings = _parts(self.onigiri, "鲑鱼馅")
        self.assertEqual(len(halves), len(fillings))
        for filling in fillings:
            shell = _nearest(halves, filling)
            z = np.array(filling.verts)[:, 2]
            self.assertGreater(min(z), .35)
            self.assertLess(max(z), _span(shell)[2]-.45)
            self.assertGreater(np.ptp(z), 2.2)
            # 两半都是熟鱼肉；凹处仍有橙粉色的底，不能压成深褐色。
            red, green, blue = np.median(filling.colors, axis=0)
            self.assertTrue(red > green > blue > .39*red)
        # 掰开的鲑鱼以大瓣鱼肉为主，只在边缘翻起少数薄片。
        flakes = _parts(self.onigiri, "鲑鱼碎")
        self.assertGreater(len(flakes), len(fillings))
        body = sum(map(_area, fillings))
        self.assertGreater(body/(body+sum(map(_area, flakes))), 2/3)
        for pitch in (26, 39):
            for visible in _visible_cut(self.onigiri, pitch):
                self.assertGreater(np.ptp(visible, axis=0).min(), 1.8)


if __name__ == "__main__":
    unittest.main()
