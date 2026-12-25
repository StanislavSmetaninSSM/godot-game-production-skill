import os
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"godot-game-production"/"scripts"))
import procedural_bake as bake


@unittest.skipIf(np is None, "install numpy or run in Blender")
class BakeTests(unittest.TestCase):
    def setUp(self):
        self.seq = np.tile(np.eye(4), (3, 1, 1))
        self.seq[:, 0, 3] = [11, 12, 13]

    def test_godot_columns_change_basis_and_units(self):
        cols = np.array([[[0,1,0], [-1,0,0], [0,0,1], [2,4,6]]])
        result = bake.from_godot(cols, meters=.5)
        np.testing.assert_allclose(result[0], [[0,0,-1,1],[0,1,0,-3],[1,0,0,2],[0,0,0,1]])

    def test_armature_space_to_channels(self):
        rest = np.eye(4)
        rest[0,3] = 4
        base = rest.copy()
        base[0,3] = 3
        parent = self.seq.copy()
        parent[:,0,3] -= 1
        parent[:,:2,:2] = [[0,-1],[1,0]]
        child = parent @ np.linalg.inv(base) @ rest
        child[:,2,3] += 2
        local = bake.channels(rest, child, base, parent)
        np.testing.assert_allclose(local[:,2,3], 2)
        np.testing.assert_allclose(local[:, :2, 3], 0)
        np.testing.assert_allclose(bake.channels(rest,self.seq)[:,0,3], [7,8,9])

    def test_reject_bad_samples(self):
        for row,col,value in [(0,0,0), (2,2,-1), (3,2,.25), (2,1,float('nan')), (0,2,.3)]:
            with self.subTest(val=value), self.assertRaises(ValueError):
                seq = self.seq.copy()
                seq[1,row,col] = value
                bake.channels(np.eye(4),seq)
        with self.assertRaises(ValueError):
            bake.channels(np.eye(4),self.seq,np.eye(4),self.seq[:1])
        with self.assertRaises(ValueError):
            bake.from_godot(self.seq)
        with self.assertRaises(ValueError):
            bake.from_godot(np.ones((4,3)),meters=0)

    def test_quaternion_continuity(self):
        q = np.array([[1.,0,0,0],[-1.,0,0,0],[1.,0,0,0],[0.,1,0,0],[0.,-1,0,0]])
        fixed = bake.continuous(q)
        self.assertTrue((np.sum(fixed[1:]*fixed[:-1],axis=1)>=0).all())

    def test_incomplete_or_misaligned_take(self):
        for tracks,ticks in [({},[1,2,3]), ({"a":self.seq[:1]},[1,2,3]),
                             ({"b":self.seq},[1,2,3]),({"a":self.seq},[1,3,4])]:
            with self.assertRaises(ValueError):
                bake.validate({"a"},tracks,ticks)
        self.assertEqual(bake.validate({"a"},{"a":self.seq},[0,1,2]),3)

    def test_bind_uses_explicit_rest_not_first_pose(self):
        rest = np.eye(4)
        rest[0, 3] = 10
        target = np.eye(4)
        target[1, 3] = 2
        frames = bake.bind_track(self.seq, rest, target)
        np.testing.assert_allclose(frames[:,0,3], [1,2,3])
        np.testing.assert_allclose(frames[:,1,3], [2,2,2])
        with self.assertRaises(ValueError):
            bake.bind_track(self.seq, np.zeros((4,4)), target)

class LiveBlender(unittest.TestCase):
    @unittest.skipUnless(os.environ.get("BLENDER_BIN"), "set BLENDER_BIN for Blender 4.5")
    def test_bake_reopen_and_subframe(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "live.py"
            script.write_text('''import bpy
import numpy as np
import os
import subprocess
import tempfile
import sys
from pathlib import Path
sys.path.insert(0,sys.argv[-1])
import procedural_bake as b

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.object.armature_add()
r=bpy.context.object
r.pose.bones[0].name='Base'
bpy.ops.object.mode_set(mode='EDIT')
e=r.data.edit_bones.new('Tip')
e.head=(0,0,1)
e.tail=(0,0,2)
e.parent=r.data.edit_bones['Base']
bpy.ops.object.mode_set(mode='OBJECT')
moves=np.tile(np.eye(4),(5,1,1))
moves[:,0,3]=np.arange(5)*.1
tracks={bone.name:b.bind_track(moves,np.eye(4),bone.matrix_local) for bone in r.data.bones}
try:
    b.bake_action(r,tracks,range(5),'Bad',offsets=['Base'])
    raise AssertionError("non-neutral control accepted")
except ValueError:
    assert 'Bad' not in bpy.data.actions
a=b.bake_action(r,tracks,range(5),'Good',offsets=['Tip'])
assert a.use_fake_user and len(a.fcurves)==10
assert all(k.interpolation=='LINEAR' for f in a.fcurves for k in f.keyframe_points)
dest=Path(sys.argv[-2])/'roundtrip.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
bpy.ops.wm.open_mainfile(filepath=str(dest))
s=bpy.context.scene
assert s.frame_end==5 and s.render.fps==60
r=bpy.context.object
s.frame_set(3,subframe=.5)
assert abs(r.pose.bones['Tip'].head.x-.25)<1e-5
print('BAKE ROUNDTRIP PASS')
''', encoding='utf-8')
            scripts = Path(bake.__file__).resolve().parent
            proc = subprocess.run([os.environ["BLENDER_BIN"], "-b", "--factory-startup",
                                   "--disable-autoexec", "--python-exit-code", "1",
                                   "-P", str(script), "--", folder, str(scripts)],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  timeout=100, encoding="utf-8", errors="replace")
            self.assertEqual(proc.returncode, 0, proc.stdout[-1800:])
            self.assertIn("BAKE ROUNDTRIP PASS", proc.stdout)
