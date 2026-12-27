"""Surface measurements independent of controller state, asset names and frame origin."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production"/"scripts"))
try:
    import numpy as np
except ImportError:
    np = None

if np is not None:
    from walk_surfaces import paw_clearance, tail_sections, peak_stretch


@unittest.skipIf(np is None, "Requires NumPy (also available in Blender)")
class WalkSurfaces(unittest.TestCase):
    def setUp(self):
        self.ticks = [41,42,43]
        self.boxes = {key: np.array([[[x,0,0],[x+1,1,1]]]*3, float)
                      for x,key in enumerate("abcd", start=0)}
        for i,key in enumerate(self.boxes):
            self.boxes[key][:,:,0] += i
        self.rules = dict(first=41, count=3, contact=.01, max_sink=.005, min_gap=.5, min_support=2)
        self.rest = np.array([[[1,0,z],[0,1,z],[-1,0,z],[0,-1,z]] for z in range(3)],float)
        self.poses = np.stack([self.rest]*3)
        self.limits = dict(first=41, count=3, area_limits=(.9,1.1), min_forward=.5)

    def paws(self):
        return paw_clearance(self.ticks, self.boxes, **self.rules)

    def plume(self):
        return tail_sections(self.ticks, self.rest, self.poses, **self.limits)

    def test_airborne_near_miss_with_unchanged_landings(self):
        for key in "ad":
            self.boxes[key][1,:,1] += 2
        good = self.paws()
        self.assertTrue(good["clear"])
        self.assertEqual(len(good["pairs"]),6)
        self.boxes["d"][1] = self.boxes["a"][1]
        bad = self.paws()
        self.assertEqual(good["landings"], bad["landings"])
        self.assertEqual(bad["landings"], [(43,"a"),(43,"d")])
        self.assertFalse(bad["clear"])
        self.assertEqual(bad["support_min"], 2)
        hit = [p for p in bad["pairs"] if p["suspect_count"]]
        self.assertEqual([(p["paws"],p["tick"],p["gap"]) for p in hit], [(("a","d"),42,0)])

    def test_diagonal_and_exact_tolerance(self):
        self.boxes["a"][:,:,2] -= 1.75
        self.boxes["a"][:,:,0] += .5
        result = self.paws()
        self.assertAlmostEqual(result["pairs"][0]["gap"],np.hypot(.5,.75))
        self.boxes["a"][:,:,2] += 1.75
        self.assertTrue(self.paws()["clear"])
        self.boxes["a"][:,:,0] += .1
        self.assertFalse(self.paws()["clear"])

    def test_floor_and_loss_of_support(self):
        self.boxes["b"][1,:,1] -= .006
        result = self.paws()
        self.assertFalse(result["clear"])
        self.assertEqual(result["floor_tick"],42)
        for key in "abc":
            self.boxes[key][1,:,1] += 1
        result = self.paws()
        self.assertFalse(result["clear"])
        self.assertEqual(result["support_tick"],42)
        self.assertEqual(result["support_min"],1)

    def test_incomplete_or_invalid(self):
        for ticks in ([41,43,42],[41,42,42],[41,42],[41.,42.,43.],[True,42,43]):
            self.ticks=ticks
            for fun in (self.paws, self.plume):
                with self.assertRaises(ValueError):
                    fun()
        self.ticks=[41,42,43]
        for bad in (np.zeros((2,2,3)),np.full((3,2,3),np.nan),np.zeros((3,2,3)),
                    np.ones((3,2,3),bool),np.array([[[1,0,0],[0,1,1]]]*3)):
            self.boxes["a"]=bad
            with self.assertRaises(ValueError):
                self.paws()
        del self.boxes["a"]
        with self.assertRaises(ValueError):
            self.paws()

    def test_local_taper_compared_to_own_bind_and_winding(self):
        self.rest[-1,:,:2] *= .1
        self.rest=self.rest[:,::-1]
        self.poses=np.stack([self.rest]*3)
        self.poses[2]=self.rest[:, :, [2,0,1]]+17
        self.assertTrue(self.plume()["clear"])
        self.poses[1,2,:,:2] *= .8
        result=self.plume()
        self.assertFalse(result["clear"])
        self.assertAlmostEqual(result["area_min"]["value"],.64)
        self.assertEqual(result["area_min"]["ring"],2)
        self.assertEqual(result["area_min"]["tick"],42)

    def test_bulge_and_reversed_edge(self):
        self.poses[1,2,:,:2] *= 1.11
        self.assertFalse(self.plume()["clear"])
        self.poses[1] = self.rest
        self.poses[1,2,1,2] = .99
        result=self.plume()
        self.assertFalse(result["clear"])
        self.assertLess(result["forward_min"]["value"],0)
        self.assertEqual(result["forward_min"]["point"],1)
        self.poses[1] = self.rest
        self.poses[1,1] = self.rest[1,::-1]
        self.assertFalse(self.plume()["clear"])

    def test_bad_rest_or_observation(self):
        for rest in (self.rest[:1],self.rest[:,:2],self.rest*0,np.full_like(self.rest,np.inf)):
            with self.assertRaises(ValueError):
                tail_sections(self.ticks, rest, np.stack([rest]*3), **self.limits)
        self.poses[1,2]=np.nan
        with self.assertRaises(ValueError):
            self.plume()

    def test_one_stretched_edge(self):
        mesh=self.rest[0]
        pose=mesh.copy()
        pose[3]*=6
        result=peak_stretch(mesh,pose,[[0,1],[1,2],[2,3]])
        self.assertGreater(result["ratio"],4)
        self.assertEqual(result["edge"],[2,3])
        for edges in ([[0,0]],[[0,-1]],[[0,4]],[[0.,1.]],[]):
            with self.assertRaises(ValueError):
                peak_stretch(mesh,pose,edges)

    def test_repeated_tick_disguised_as_boolean(self):
        with self.assertRaises(ValueError):
            paw_clearance([True,2,3], self.boxes, **dict(self.rules,first=1))

    def test_zero_margin_still_flags_touch_and_reports_boundary_runs(self):
        self.rules["min_gap"]=0
        self.boxes["a"][[0,2],:,0]+=1
        result=self.paws()
        self.assertFalse(result["clear"])
        self.assertEqual(result["pairs"][0]["spans"],[(41,41),(43,43)])

    def test_volume_failure_even_with_parallel_rings(self):
        self.poses[1,1,:,:2]=0
        result=self.plume()
        self.assertFalse(result["clear"])
        self.assertEqual(result["area_min"]["value"],0.)

    def test_limits_must_suit_a_finite_rest_shape(self):
        for change in (dict(min_forward=0),dict(area_limits=(.7,.8)),dict(area_limits=(.8,np.nan))):
            with self.assertRaises(ValueError):
                tail_sections(self.ticks, self.rest, self.poses, **dict(self.limits,**change))
        for change in (dict(min_gap=-1),dict(contact=np.nan),dict(min_support=True)):
            with self.assertRaises(ValueError):
                paw_clearance(self.ticks,self.boxes,**dict(self.rules,**change))

    def test_masked_or_mixed_boolean_input_cannot_pass(self):
        self.boxes["b"] = np.ma.array(self.boxes["b"],mask=True)
        with self.assertRaises(ValueError):
            self.paws()
        self.poses=np.ma.array(self.poses,mask=False)
        self.poses.mask[1,1,2,1]=True
        with self.assertRaises(ValueError):
            self.plume()
        with self.assertRaises(ValueError):
            peak_stretch(self.rest[0],self.rest[0],[[0, True]])
        with self.assertRaises(ValueError):
            peak_stretch(self.rest[0],self.rest[0],[np.ma.array([0,1],mask=[True,False])])

    def test_twist_collapse_between_intact_sections(self):
        # Rotating one section by half a turn leaves every axial projection intact.
        self.poses[1,1,:,:2] *= -1
        report=self.plume()
        self.assertEqual(report["area_min"]["value"],1.)
        self.assertEqual(report["forward_min"]["value"],1.)
        self.assertFalse(report["clear"])
        self.assertEqual(report["mid_area_min"],dict(tick=42,ring=0,value=0.))
        self.rest[1,:,:2] *= -1
        with self.assertRaises(ValueError):
            self.plume()
