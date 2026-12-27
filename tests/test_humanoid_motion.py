from pathlib import Path
import math
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "godot-game-production/scripts"
sys.path.insert(0, str(SCRIPTS))


class Gesture(unittest.TestCase):
    def setUp(self):
        self.touches = [0, 6, 12, 24, 36, 42, 48, 60, 72]
        self.anchors = [(i / 50, math.sin(i * .1), .4) for i in range(73)]
        self.points = []
        for j, (a,b) in enumerate(zip(self.touches, self.touches[1:])):
            for i in range(a,b):
                p = (i-a)/(b-a)
                self.points.append((self.anchors[i][0] + (j//2+1) * (p if j%2==0 else 1-p),
                                    self.anchors[i][1]+3, .4))
        self.points.append((self.anchors[-1][0],self.anchors[-1][1]+3,.4))

    def score(self):
        from humanoid_motion import gesture_profile
        return gesture_profile(self.points, self.anchors, self.touches)

    def test_speed_translation_scale_cannot_fix_a_repeated_shape(self):
        result = self.score()
        self.assertEqual(result["cycles"], 4)
        self.assertGreater(result["phase_rms"], .1)
        self.assertLess(result["shape_rms"], 1e-9)
        self.assertLess(result["worst_pair"]["distance"], 1e-9)

    def test_planar_profile_uses_only_true_xy_samples(self):
        from humanoid_motion import planar_gesture_profile
        p = [v[:2] for v in self.points]
        a = [v[:2] for v in self.anchors]
        self.assertEqual(planar_gesture_profile(p, a, self.touches), self.score())
        with self.assertRaisesRegex(ValueError, "stationary"):
            planar_gesture_profile(a, a, self.touches)
        for invalid in (a[:-1], self.anchors, [(None, 1)] + a[1:], [[1, float("inf")]] + a[1:]):
            with self.assertRaises(ValueError):
                planar_gesture_profile(p, invalid, self.touches)
        p[8] = (5, 2)
        self.assertGreater(planar_gesture_profile(p, a, self.touches)["shape_rms"], .1)

    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "needs Godot")
    def test_planar_free_loaded_and_continuity(self):
        helper = SCRIPTS / "humanoid_motion_2d.gd"
        self.assertTrue(helper.is_file())
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "project.godot").write_text("config_version=5\n")
            (root / helper.name).write_bytes(helper.read_bytes())
            (root / "probe.gd").write_text("""extends SceneTree
func _initialize():
    var m = preload("res://humanoid_motion_2d.gd")
    var mid = m.cue(40., 0., 30., 50., 80.)
    assert(mid == 1. and m.cue(99., 0., 30., 50., 80.) == 0.)
    assert(m.cue(15., 0., 30., 50., 80.) == .5)
    assert(m.free_arm(NAN, .2, .2, .2).is_zero_approx())
    var a = m.free_arm(.4, .7, .3, .6)
    assert(a == m.free_arm(.4, .7, .3, .6))
    assert(a.distance_to(m.free_arm(.4+TAU, .7, .3, .6)) < .00001)
    assert(a.distance_to(m.free_arm(.4, -.8, .3, .6)) > .05)
    assert(a.distance_to(m.free_arm(.4, .7, .3, 0.)) > .2)
    assert(m.carry(.4, .2, .6).length() < .22)
    assert(m.carry(.4, .2, .6) != m.carry(.4, .2, 0.))
    assert(m.carry(.4, .2, INF) == Vector2.ZERO)
    print("planar verified")
    quit()
""")
            run = subprocess.run([os.environ["GODOT_BIN"], "--headless", "--path", d,
                                  "--quit-after", "20", "--script", "probe.gd"],
                                 capture_output=True, timeout=25)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn(b"planar verified", run.stdout, run.stderr)
            self.assertNotIn(b"ERROR:", run.stderr)

    def test_mid_swing_difference_and_recurring_pair(self):
        p = self.points
        for i in range(12,36):
            x,y,z = p[i]
            p[i] = x,y+math.sin((i-12)*math.pi/12),z
        r = self.score()
        self.assertGreater(r["shape_rms"], .1)
        self.assertNotIn(12, r["worst_pair"]["starts"])
        self.assertEqual(r["cycles"], 4)

    def test_excludes_incomplete_cycles_and_rejects_invalid_samples(self):
        self.touches.pop()
        self.assertEqual(self.score()["cycles"], 3)
        for v in (None, (False,0,0), (0,0), (0,float("nan"),0)):
            self.points[6]=v
            with self.assertRaises(ValueError):
                self.score()

    def test_static_and_unordered_data_fail(self):
        self.points = self.anchors.copy()
        with self.assertRaisesRegex(ValueError, "stationary"):
            self.score()
        self.touches[2] = 4
        with self.assertRaisesRegex(ValueError, "contact"):
            self.score()

    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "needs Godot")
    def test_control_lag_reset_and_timestep(self):
        helper = SCRIPTS / "humanoid_motion.gd"
        self.assertTrue(helper.is_file())
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "project.godot").write_text("config_version=5\n")
            (root / helper.name).write_bytes(helper.read_bytes())
            (root / "probe.gd").write_text("""extends SceneTree
func _initialize():
    var m = preload("res://humanoid_motion.gd").new()
    var a=m.sample(1./60.,0.,0.,Vector2.ZERO,0.,0.,0.)
    assert(not a.is_empty())
    assert(m.sample(0.,0.,0.,Vector2.ZERO,1.,0.,0.).is_empty())
    assert(m.sample(1./60.,NAN,0.,Vector2.ZERO,1.,0.,0.).is_empty())
    var b=m.sample(1./60.,0.,0.,Vector2(.4,0.),1.,0.,0.)
    assert(b.gaze.x>0 and b.gaze.x<.4 and b.gaze.x>b.turn)
    assert(b.blade<b.blade_target and b.blade>a.blade)
    for i in 240:
        b=m.sample(1./60.,0.,0.,Vector2(.4,0.),1.,0.,0.)
    assert(abs(b.blade_target-b.blade)<.0001)
    m.reset()
    assert(m.sample(1./60.,0.,0.,Vector2.ZERO,0.,0.,0.)==a)
    print("controls verified")
    quit()
""")
            run = subprocess.run([os.environ["GODOT_BIN"],"--headless","--path",d,
                                  "--quit-after","20","--script","probe.gd"],
                                 capture_output=True, timeout=25)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertIn(b"controls verified",run.stdout,run.stderr)

if __name__ == "__main__":
    unittest.main()
