"""烘焙餐品在厘米坐标下的切面、表皮和实际接触。"""
from collections import Counter
from dataclasses import replace
import unittest

import numpy as np

from noodler import _Surface
from recipes import Recipe, dish
from tray_mesh import RIGID


def _parts(k, name):
    return [p for p in k.parts if p.name == name]


def _long_pore(surface, x, y, height):
    # 孔底上方应容得下一条约 3.2 mm 的弦；几个方向取样以容纳歪斜的孔眼。
    return any(all(height-.30 < surface(x+s*dx, y+s*dy) < height-.057
                   for s in (-1., -.5, .5, 1.))
               for dx, dy in ((.16, 0), (0, .16), (.113, .113), (-.113, .113)))


def _drop_width(glaze, center):
    # 在最低点向上 1.35 mm 取水平截线，沿圆周切向量挂滴的宽度。
    xyz = np.asarray(glaze.verts)
    bottom = xyz[xyz[:, 2].argmin()]
    height = bottom[2]+.135
    a, b = xyz[np.asarray(glaze.faces).ravel()], xyz[np.roll(glaze.faces, 1, axis=1).ravel()]
    crosses = (a[:, 2] < height) & (b[:, 2] >= height)
    a, b = a[crosses], b[crosses]
    t = (height-a[:, 2])/(b[:, 2]-a[:, 2])
    cut = a[:, :2]+(b[:, :2]-a[:, :2])*t[:, None]-bottom[:2]
    cut = cut[np.linalg.norm(cut, axis=1) < .65]
    dx, dy = bottom[:2]-center
    return np.ptp(cut @ np.array([-dy, dx]))/np.hypot(dx, dy)


class BreadRings(unittest.TestCase):
    def _model(self, slug, name):
        k = dish(Recipe("bread_rings", slug, name))
        self.assertLess(k.validate()["triangles"], 50000)
        for p in k.parts:
            edges = Counter((a, b) for f in p.faces for a, b in zip(f, f[1:]+f[:1]))
            self.assertTrue(all(n == edges[b, a] == 1 for (a, b), n in edges.items()), p.name)
            self.assertEqual(p.name.split(" · ")[0] in RIGID, p.name.startswith("青釉"))
        return k

    def _ring(self, part):
        # 实体有一个贯通孔；中孔不能缩成一个针眼。
        self.assertEqual(2*len(part.verts), len(part.faces))
        xyz = np.asarray(part.verts)
        low, high = xyz.min(0), xyz.max(0)
        center = (low+high)[:2]/2
        radial = np.linalg.norm(xyz[:, :2]-center, axis=1)
        self.assertGreater(radial.min(), .52)
        self.assertLess(radial.min(), .41*radial.max())
        self.assertAlmostEqual(low[2], 0., places=5)
        return center

    def test_sesame_cap_rests_on_cut_edge_leaving_porous_crumb_exposed(self):
        k = self._model("bagel", "贝果")
        base, = _parts(k, "贝果 · 切面")
        cap, = _parts(k, "贝果 · 芝麻盖")
        center = self._ring(base)
        offset = np.linalg.norm(self._ring(cap)-center)
        x, y, z = np.asarray(base.verts).T
        radius = np.hypot(x-center[0], y-center[1])
        self.assertTrue(4.5 < radius.max() < 6.7)
        self.assertTrue(radius.max() < offset < 1.5*radius.max())
        self.assertTrue(1.45 < z.max() < 2.6)

        # 平切面薄壳以内是大片浅色面瓤，深色孔向下凹，不是一圈褐色斑点。
        red, green, blue = np.asarray(base.colors).T
        inside = (radius > radius.min()+.55) & (radius < radius.max()-.55)
        crumb = inside & (z > z.max()-.3)
        bright = (green > 195) & (blue > 145)
        self.assertGreater(bright[crumb].mean(), .55)
        pits = crumb & (z < z.max()-.07) & (green < 170)
        self.assertGreater(np.count_nonzero(pits), 80)
        self.assertGreater(np.ptp(radius[pits]), 2.)
        self.assertGreater(np.count_nonzero((z < 1.) & (red > green+45)), 60)
        cut = _Surface()
        cut.add(base)
        long_pores = sum(_long_pore(cut, a, b, z.max()) for a, b in zip(x[pits], y[pits]))
        self.assertGreaterEqual(long_pores, 4)
        self.assertLess(long_pores, .16*np.count_nonzero(pits))

        # 从上半片底下反向量到切口，检查实际接触而不是包围盒的重合。
        underside = _Surface()
        underside.add(replace(cap, verts=[(a, b, 6-c) for a, b, c in cap.verts],
                              faces=[f[::-1] for f in cap.faces]))
        clearance = [6-underside(a, b)-c for a, b, c in base.verts]
        self.assertTrue(-.01 < min(clearance) < .02)
        # 压缩时共点会保留原位，不能仅靠刀口尖端碰到一大片斜面来支撑。
        edge = set(map(tuple, np.asarray(base.verts)[z == z.max()].round(6)))
        self.assertTrue(edge.intersection(map(tuple, np.asarray(cap.verts).round(6))))

        top = _Surface()
        top.add(cap)
        seeds = _parts(k, "芝麻")
        self.assertGreater(len(seeds), 150)
        for seed in seeds:
            lengths = np.ptp(seed.verts, axis=0)
            self.assertTrue(.2 < np.linalg.norm(lengths) < .52)
            gap = [c-top(a, b) for a, b, c in seed.verts]
            self.assertLessEqual(min(gap), .005)
            self.assertGreater(max(gap), .03)

    def test_fried_rings_have_pale_waists_dripping_glaze_and_embedded_sprinkles(self):
        k = self._model("doughnut", "甜甜圈")
        cakes = _parts(k, "炸面圈")
        self.assertEqual(len(cakes), 2)
        centers = np.array([self._ring(p) for p in cakes])
        top = _Surface()
        for name in ("巧克力淋面", "草莓淋面"):
            with self.subTest(topping=name):
                glaze, = _parts(k, name)
                xyz = np.asarray(glaze.verts)
                center = (xyz.max(0)+xyz.min(0))[:2]/2
                i = np.argmin(np.linalg.norm(centers-center, axis=1))
                dough = cakes[i]
                self.assertLess(np.linalg.norm(centers[i]-center), .35)
                self.assertGreater(dough.rough, glaze.rough+.14)
                x, y, z = np.asarray(dough.verts).T
                r = np.hypot(x-center[0], y-center[1])
                self.assertTrue(3.9 < r.max() < 5.2)
                self.assertTrue(2.8 < z.max() < 4.)
                red, green, blue = np.asarray(dough.colors).T
                side = (r > .9*r.max()) & (z < 2.2)
                pale = side & (green > 186) & (blue > 105)
                self.assertGreater(np.count_nonzero(pale), 60)
                self.assertGreater(np.count_nonzero(side & (green < 152)), 60)

                # 外圈有局部挂滴垂到浅腰线以下，且没有用一整层色块盖住腰线。
                radial = np.linalg.norm(xyz[:, :2]-center, axis=1)
                outside = xyz[radial > .91*r.max(), 2]
                self.assertLess(outside.min(), np.median(z[pale])-.32)
                self.assertGreater(_drop_width(glaze, center), .32)
                self.assertGreater(np.quantile(outside, .55), np.median(z[pale])+.35)
                self.assertGreater(radial.min(), .55)
                self.assertGreater(xyz[:, 2].max()-z.max(), .09)
                red, green, blue = np.median(glaze.colors, axis=0)
                if name == "巧克力淋面":
                    self.assertTrue(red < 130 and green < 70 and blue < 55)
                else:
                    self.assertTrue(red > 220 and blue > green+15)
                top.add(glaze)

        pins = _parts(k, "彩针")
        self.assertTrue(40 < len(pins) < 150)
        self.assertGreaterEqual(len({p.colors[0] for p in pins}), 4)
        for pin in pins:
            self.assertTrue(.32 < np.linalg.norm(np.ptp(pin.verts, axis=0)) < .72)
            gap = [c-top(a, b) for a, b, c in pin.verts]
            self.assertTrue(-.16 < min(gap) < .01 < max(gap))


if __name__ == "__main__":
    unittest.main()
