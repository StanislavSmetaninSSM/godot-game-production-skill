from pathlib import Path
import copy
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "godot-game-production/scripts"
sys.path.insert(0, str(SCRIPTS))


class Review(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        import art_review
        self.mod = art_review
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.base = self.root / "frozen"
        self.out = self.root / "report"
        self.im = Image.new("RGB", (80, 40), "#804020")
        self.im.save(self.root / "a.png")
        self.im.save(self.root / "b.png")
        self.source = self.root / "actor.gd"
        self.source.write_text("original")
        self.cases = [dict(id=x, file=x+".png", tick=i, view="near", pose="stride",
                           light="key", size=[80, 40]) for i,x in enumerate("ab")]
        self.rois = {x: [dict(name="eye", box=[1,1,4,4], metric="rgb", limit=5),
                         dict(name="scene", box=[0,0,80,40], metric="rgb", limit=15)]
                     for x in "ab"}
        self.key = self.mod.freeze(self.root, self.cases, self.rois, ["actor.gd"], self.base)

    def compare(self):
        return self.mod.review(self.base, self.key, self.root, self.cases, self.out)

    def test_unmodified_and_non_destructive_restore(self):
        self.assertFalse(self.compare()["findings"])
        self.source.write_text("changed")
        dest = self.root / "recovered"
        self.mod.restore(self.base, self.key, "actor.gd", dest)
        self.assertEqual(dest.read_text(), "original")
        with self.assertRaises(FileExistsError):
            self.mod.restore(self.base, self.key, "actor.gd", self.source)
        self.assertEqual(self.source.read_text(), "changed")

    def test_small_feature_orders_cases_and_retains_evidence(self):
        self.im.paste("white", (1,1,5,5))
        self.im.save(self.root / "b.png")
        result = self.compare()
        self.assertEqual(result["findings"], ["b"])
        self.assertEqual(result["ranked"][0]["worst"], "eye")
        self.assertTrue((self.out / "01-b" / "candidate.png").is_file())
        self.assertEqual(result["ranked"][0]["areas"][1]["breach"], False)

    def test_wrong_context_and_missing_capture(self):
        saved = copy.deepcopy(self.cases)
        for key,value in [("view","side"),("pose","stride2"),("light","sky"),("tick",9),("size",[40,80])]:
            self.cases = copy.deepcopy(saved)
            self.cases[0][key] = value
            with self.assertRaises(ValueError):
                self.compare()
        for bad in [[],saved[:1],[saved[0]]*2]:
            self.cases = bad
            with self.assertRaises(ValueError):
                self.compare()
        self.assertFalse(self.out.exists())

    def test_invalid_source_or_baseline(self):
        with self.assertRaises(ValueError):
            self.mod.freeze(self.root,self.cases,self.rois,["../other"],self.root/"other")
        with self.assertRaises(ValueError):
            self.mod.review(self.base, "0"*64, self.root, self.cases, self.out)
        (self.base / "files" / "actor.gd").write_text("tampered")
        with self.assertRaises(ValueError):
            self.mod.restore(self.base,self.key,"actor.gd",self.root/"lost")

    def test_bad_regions_and_transparent_images(self):
        for i,value in enumerate([0,-1,float("nan"),True]):
            self.rois["a"][0]["limit"] = value
            with self.assertRaises(ValueError):
                self.mod.freeze(self.root,self.cases,self.rois,[],self.root/f"bad{i}")
        self.im.putalpha(0)
        self.im.save(self.root / "a.png")
        with self.assertRaises(ValueError):
            self.compare()

    def test_invisible_detail_needs_another_view(self):
        import numpy as np
        base = np.zeros((16,16,3),dtype=np.uint8)
        tag = base.copy()
        tag[4:6,4:6] = 255
        # Localised stripe loss can be diluted by unchanged pixels in the box.
        result = self.mod.visibility(base,tag,[0,0,8,8],4,candidate=tag,limit=1)
        self.assertEqual(result["screen_rgb"],255.)
        self.assertEqual(result["assessment"],"review")
        low = self.mod.visibility(base,tag,[0,0,16,16],4,candidate=base,limit=1)
        self.assertEqual(low["assessment"],"unverified")
        self.assertEqual(self.mod.visibility(base,tag,[4,4,2,2],4,candidate=base,limit=1)["assessment"],"within")
        # Only the declared crop counts. A small visible sliver is insufficient.
        self.assertTrue(self.mod.visibility(base,tag,[4,4,2,2],20)["covered"])
        self.assertFalse(self.mod.visibility(base,tag,[0,0,16,16],20)["covered"])
        self.assertEqual(self.mod.visibility(base,tag,[8,8,4,4],20)["pixels"],0)
        with self.assertRaises(ValueError):
            self.mod.visibility(base,tag,[0,0,2,2],0)

    def test_texture_and_highlight_signals(self):
        import numpy as np
        a = np.zeros((20,20,3),dtype=float)
        b = a.copy()
        b[:,::2] = 255
        m = self.mod.metrics(a,b)
        self.assertEqual(m["bright"], 50.)
        self.assertGreater(m["grain"], 100)
        self.assertAlmostEqual(m["contrast"],127.5, places=10)
        self.assertEqual(m["rgb"],127.5)

    @unittest.skipUnless(os.environ.get("GODOT_BIN"), "needs Godot")
    def test_turntable(self):
        h = SCRIPTS / "review_views.gd"
        self.assertTrue(h.is_file())
        (self.root / "project.godot").write_text("config_version=5\n")
        (self.root / h.name).write_bytes(h.read_bytes())
        (self.root / "probe.gd").write_text("""extends SceneTree
func _initialize():
    var helper=preload("res://review_views.gd")
    var samples=helper.orbit(Vector3.ZERO,4.,12)
    assert(samples.size()==37)
    assert(samples[0].y<0 and samples[24].y>0)
    assert(samples[12].distance_to(samples[23])>1.)
    assert(samples[36].length()<3.)
    assert(helper.orbit(Vector3.ZERO,-4.,12).is_empty())
    print("orbit ok")
    quit()
""")
        p = subprocess.run([os.environ["GODOT_BIN"],"--headless","--path",str(self.root),
                            "--quit-after","10","--script","probe.gd"],capture_output=True,timeout=20)
        self.assertIn(b"orbit ok",p.stdout,p.stderr)
        self.assertNotIn(b"ERROR:",p.stderr)
