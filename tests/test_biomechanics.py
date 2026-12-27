"""Analytic contracts and real Godot 4 tests for walking limbs."""
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'godot-game-production' / 'scripts'
sys.path.insert(0, str(SCRIPTS))


def fixture():
    rows = []
    for k in range(16):
        foot = [k // 6, 0.]
        angle = .4 + .05 * (k % 6)
        knee = [foot[0] + math.sin(angle), math.cos(angle)]
        hip = [foot[0], 2 * math.cos(angle)]
        rows.append(dict(tick=k, joints=[hip, knee, foot],
                         anchors={} if k % 6 >= 4 else {'a': foot.copy()}))
    return rows


class Walk(unittest.TestCase):
    def test_rigid(self):
        from biomechanics import inspect_limb
        r = inspect_limb(fixture(), [1, 1], first=0, count=16)
        self.assertEqual(r['landings'], [6, 12])
        self.assertEqual(r['max_drift'], 0)
        self.assertLess(max(r['length_errors']), 1e-8)
        self.assertAlmostEqual(r['peak_angle_change'][0], math.degrees(.5))

    def test_bad_motion_is_visible(self):
        from biomechanics import inspect_limb
        rows = fixture()
        rows[8]['joints'][0][1] += .4
        rows[9]['anchors']['a'][0] += .3
        r = inspect_limb(rows, [1, 1], first=0, count=16)
        self.assertGreater(r['length_errors'][0], .2)
        self.assertAlmostEqual(r['max_drift'], .3)

    def test_roll_switch_preserves_each_anchor(self):
        from biomechanics import inspect_limb
        rows = fixture()
        rows[1]['anchors']['b'] = [2., 0.]
        rows[2]['anchors'] = {'b': [2., 0.]}
        rows[3]['anchors'] = {'b': [2., 0.]}
        self.assertEqual(inspect_limb(rows, [1, 1], first=0, count=16)['max_drift'], 0.)

    def test_reject_incomplete(self):
        from biomechanics import inspect_limb
        for change in (lambda r: r.pop(), lambda r: r[3].update(tick=2),
                       lambda r: r[1].update(joints=[[0, 0]] * 3),
                       lambda r: r[3]['joints'][1].append(1),
                       lambda r: r[2]['joints'][0].append(float('nan')),
                       lambda r: r[1]['anchors'].update(b=[1, float('nan')]),
                       lambda r: [s.update(anchors={}) for s in r]):
            rows = fixture()
            change(rows)
            with self.assertRaises(ValueError):
                inspect_limb(rows, [1, 1], first=0, count=16)

    def test_surface_topology(self):
        from biomechanics import inspect_shell
        v = [[0.,0.,0.],[1.,0.,0.],[0.,1.,0.],[0.,0.,1.],[0.,0.,0.]]
        f = [[0,2,1],[4,1,3],[1,2,3],[2,0,3]]
        good = inspect_shell(v,f,quantum=1e-6)
        self.assertEqual(good['boundary_edges'],0)
        self.assertTrue(good['closed'])
        self.assertEqual(inspect_shell(v,f[:-1],quantum=1e-6)['boundary_edges'],3)
        flipped = [f[0][::-1]] + f[1:]
        for faces in (flipped, f+[f[0]], f+[[0,1,4]]):
            self.assertFalse(inspect_shell(v,faces,quantum=1e-6)['closed'])
        other = [[c+3 for c in p] for p in v]
        disconnected = inspect_shell(v+other,f+[[x+5 for x in t] for t in f],quantum=1e-6)
        self.assertFalse(disconnected['closed'])
        # Two disjoint shells can touch at a single welded vertex.
        mirror = [[-c for c in p] for p in v]
        touching = inspect_shell(v+mirror, f+[[x+5 for x in t] for t in f], quantum=1e-6)
        self.assertEqual(touching['components'], 2)
        self.assertFalse(touching['closed'])
        for faces in ([], [[0,-1,2]], [[0,True,3]], [[1,2,5]], [[2]]):
            with self.assertRaises(ValueError):
                inspect_shell(v,faces,quantum=1e-6)
        with self.assertRaises(ValueError):
            inspect_shell(v,f,quantum=0.)

    def test_shared_skin(self):
        from biomechanics import inspect_skin
        # A stationary torso and two moving limb regions, indexed after deformation.
        points = [[0.,0.,0.],[1.,0.,0.],[0.,1.,0.],[0.,0.,1.],[1.,1.,0.],[1.,0.,1.]]
        faces = [[0,1,2],[0,3,1],[1,4,2],[1,3,5],[1,5,4]]
        body, leg = [0,1,2,3], [4,5]
        r = inspect_skin(points,faces,body,[leg])
        self.assertEqual(r['shared_edges'],[2])
        self.assertTrue(r['linked'])
        shell = [[2.,0.,0.],[3.,0.,0.],[2.,1.,0.],[2.,0.,1.]]
        island = [[6,8,7],[6,7,9],[7,8,9],[8,6,9]]
        extra = inspect_skin(points+shell, faces+island, body, [leg+[6,7,8,9]])
        self.assertEqual(extra['shared_edges'], [2])
        self.assertFalse(extra['linked'])
        separated = points+[points[1],points[2],points[3]]
        bad = [[0,1,2],[0,3,1],[6,4,7],[6,8,5]]
        self.assertFalse(inspect_skin(separated,bad,body,[leg])['linked'])
        self.assertFalse(inspect_skin(points,faces[:3],body,[leg])['linked'])
        for invalid in [[], [[3,4]], [[9]], [[4],[4]], [[True]]]:
            with self.assertRaises(ValueError):
                inspect_skin(points,faces,body,invalid)

    def test_attachment_border(self):
        from biomechanics import closed_border
        triangle = [(3,1), (2,3), (2,1)]
        self.assertTrue(closed_border(triangle))
        for edges in ([], triangle[:-1], triangle+[(1,3)], triangle+[(2,4)],
                      triangle+[(4,5),(5,6),(6,4)], [(1,1)], [(True,1)]):
            self.assertFalse(closed_border(edges), edges)

    def test_instructions(self):
        ref = SCRIPTS.parent / 'references' / 'biomechanics.md'
        self.assertTrue(ref.exists())
        self.assertIn('references/biomechanics.md', (SCRIPTS.parent / 'SKILL.md').read_text('utf8'))
        for label in ['heel', 'carpus', 'stance', 'swing', 'forces', 'pelvis', 'inspect_shell', 'rim', 'alpha masks', 'inspect_skin', 'flank', 'closed_border', 'tail roots']:
            self.assertIn(label, ref.read_text('utf8').lower())

    @unittest.skipUnless(os.environ.get('GODOT_BIN'), 'set GODOT_BIN')
    def test_runtime(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/'project.godot').write_text('config_version=5\n')
            shutil.copyfile(SCRIPTS/'biomechanics.gd', root/'biomechanics.gd')
            (root/'probe.gd').write_text("""
extends SceneTree
const Walk=preload("res://biomechanics.gd")
func _init():
    var a=Vector3(0,.61,0)
    var b=Vector3(.1,0,.018)
    for s in [-1.,1.]:
        var l=Walk.chain(a,b,Vector3.RIGHT,s,.27,.29,.17,.3)
        if l.size()!=4 or sign(l[1].x-.05)!=s:quit(1);return
        for i in 3:
            if abs(l[i].distance_to(l[i+1])-[.27,.29,.17][i])>.00001:quit(2);return
    if not Walk.chain(a,b,Vector3.RIGHT,1.,.1,.1,.1,.4).is_empty():quit(3);return
    if not Walk.chain(a,a,Vector3.RIGHT,1.,.3,.3,.1,.3).is_empty():quit(4);return
    for pitch in [-.2,.0,.31]:
        var patch=Walk.rocker(pitch,.08,.19,.11)
        var pivot=Vector2(.19 if pitch<0. else -.08,-.11)
        if (patch+pivot.rotated(pitch)).distance_to(Vector2(pivot.x,0))>.000001:quit(5);return
    for side in [true,false]:
        if abs(Walk.boot_pitch(side,1.,.2,.1,.18)-Walk.boot_pitch(not side,0.,.7,.1,.18))>.00001:quit(6);return
    if Walk.accept(.15)<.95 or Walk.accept(.5)!=0.:quit(7);return
    if Walk.settle(3.,4.,1.)<4.:quit(8);return
    var low=PackedVector3Array([Vector3(0,0,0),Vector3(1,0,0),Vector3(0,0,1)])
    var high=PackedVector3Array([Vector3(0,.3,0),Vector3(1,.3,0),Vector3(0,.3,1)])
    if abs(Walk.section_gap(low,high,Vector3.UP*4.)-.3)>.00001:quit(9);return
    high[0].y=-.04
    if Walk.section_gap(low,high,Vector3.UP)>=0.:quit(10);return
    if Walk.section_gap(low,high,Vector3.ZERO)!=-INF:quit(11);return
    high[1]=Vector3.INF
    if Walk.section_gap(low,high,Vector3.UP)!=-INF:quit(12);return
    print("BIO_OK")
    quit()
""", encoding='utf8')
            p = subprocess.run([os.environ['GODOT_BIN'], '--headless', '--path', tmp, '--script', 'res://probe.gd'],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
            self.assertEqual(p.returncode, 0, p.stdout[-1500:])
            self.assertIn(b'BIO_OK', p.stdout)
