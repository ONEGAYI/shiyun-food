"""从实模检查外脊切口、裹衣、配菜与餐盘的接触，单位厘米。"""
from dataclasses import replace
import unittest

import numpy as np

from compact import _round_positions
from noodler import _Surface
from recipes import Recipe, dish
from test_wok_favorites_real import _pierced
from tray_mesh import RIGID, from_kitchen, refine_tops


class FriedCutlet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plate = dish(Recipe("fried_cutlet", "tonkatsu", "日式炸猪排"))

    def parts(self, name):
        return [p for p in self.plate.parts if p.name == name]

    def test_crust_and_fine_shreds_do_not_pierce_themselves_even_at_l3(self):
        v, f = refine_tops(*from_kitchen(self.plate))
        xyz = v[:, :3].astype("<f4").astype(float)
        _round_positions(xyz, f, 8192)
        xyz *= np.ptp(self.plate.parts[0].verts, axis=0)[0]
        start = 0
        for i, p in enumerate(self.plate.parts):
            end = start+(len(p.verts) if p.smooth else 3*len(p.faces))
            if p.name.split("·")[0].strip() not in RIGID:
                self.assertFalse(_pierced(p), (i, p.name))
                self.assertFalse(_pierced(replace(p, verts=xyz[start:end])), (i, p.name, "L3"))
            start = end

    def test_sliced_loin_has_thick_meat_and_one_exposed_cross_section(self):
        cuts = self.parts("炸猪排")
        self.assertGreaterEqual(len(cuts), 6)
        spans, exposed = [], []
        for cut in cuts:
            v = np.asarray(cut.verts)
            r, g, b = np.asarray(cut.colors).T
            meat = (g > 162) & (b > 126)
            shell = (r-g > 42) & (g-b > 42)
            self.assertGreater(meat.mean(), .12)
            self.assertGreater(shell.mean(), .32)
            self.assertGreater(np.ptp(g[shell]), 75)
            self.assertTrue(1.45 < np.ptp(v[:, 2]) < 3.)
            spans.append(np.ptp(v[:, :2], axis=0).max())
            # 切面朝上那一片要露出大块整肉；不能仅在侧面画一道白线。
            faces = np.asarray(cut.faces)
            a, b, c = v[faces[meat[faces].all(axis=1)]].transpose(1, 0, 2)
            exposed.append(np.maximum(0, np.cross(b-a, c-a)[:, 2]).sum()/2)
        self.assertGreater(np.ptp(spans), 2.)
        self.assertGreater(max(exposed), 6.)
        self.assertLess(np.median(exposed), 3.)

    def test_panko_and_glossy_broken_sauce_follow_the_crust(self):
        surface = _Surface()
        highlights = 0
        for cut in self.parts("炸猪排"):
            surface.add(cut)
            # 低机位还看得到侧面的浅金糠尖，不能只给朝上的一面撒糠。
            _, y, z = np.asarray(cut.verts).T
            _, g, b = np.asarray(cut.colors).T
            side = (z > .24) & (z < 1.38) & (y < np.median(y))
            highlights += np.count_nonzero(side & (g > 185) & (b < 113))
        self.assertGreater(highlights, 90)
        flakes, glaze = self.parts("面包糠"), self.parts("猪排酱")
        self.assertGreater(len(flakes), 140)
        self.assertGreaterEqual(len(glaze), 4)
        self.assertGreater(np.ptp(np.vstack([p.verts for p in glaze])[:, 0]), 7.)
        for p in flakes + glaze:
            gap = [z-surface(x, y) for x, y, z in p.verts]
            self.assertLessEqual(min(gap), .01, (p.name, min(gap)))
            self.assertGreater(max(gap), .025)
        for p in glaze:
            self.assertLess(p.rough, .24)
            self.assertLess(np.mean(p.colors, axis=0)[1], 80)

    def test_fine_cabbage_is_heaped_behind_the_pork_beside_a_lemon_wedge(self):
        core, = self.parts("菜丝底")
        top = _Surface()
        top.add(core)
        shreds = self.parts("包菜丝")
        self.assertGreater(len(shreds), 70)
        for p in shreds:
            gap = [z-top(x, y) for x, y, z in p.verts]
            self.assertLess(min(gap), 0.)
            self.assertGreater(max(gap), .04)
        heap = np.vstack([p.verts for p in shreds])
        self.assertGreater(max(heap[:, 2]), 4.)
        self.assertGreater(np.mean(heap[:, 1]), 2.)
        self.assertGreater(np.median([np.ptp(p.verts, axis=0).max() for p in shreds]), 2.)
        # 菜心本身也要嫩白，不能让露在丝缝间的底色像一颗深绿的菜球。
        self.assertGreater(np.mean(core.colors, axis=0)[1], 221)
        self.assertGreater(np.mean(np.vstack([p.colors for p in shreds]), axis=0)[2], 170)
        wedge, = self.parts("柠檬角")
        self.assertGreater(np.ptp(wedge.verts, axis=0).max(), 3.5)
        r, g, b = np.asarray(wedge.colors).T
        self.assertGreater(((r > 210) & (g > 145) & (b < 75)).mean(), .2)
        self.assertGreater((b > 154).mean(), .08)

    def test_food_rests_on_the_plate_and_clears_rim_even_in_motion(self):
        dishware, = self.parts("青釉 · 碟")
        profile = [(x, z) for x, y, z in reversed(dishware.verts) if x >= 0 and y == 0]
        radius, height = np.array(profile[:np.argmax([z for _, z in profile])+1]).T
        drift = 2*max(radius)*np.hypot(.014, .0105)
        for p in self.plate.parts:
            if p.name.split("·")[0].strip() in RIGID:
                continue
            x, y, z = np.asarray(p.verts).T
            reach = (np.hypot(x, y)+drift)/np.cos(np.pi/64)
            self.assertLess(max(reach), max(radius))
            gap = min(z-np.interp(reach, radius, height))
            self.assertGreaterEqual(gap, -1e-6, (p.name, gap))
            if p.name in {"炸猪排", "菜丝底", "柠檬角"}:
                self.assertLess(min(z), .01, p.name)


if __name__ == "__main__":
    unittest.main()
