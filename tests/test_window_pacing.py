"""Window evidence must reject hidden or unrelated runs before scoring the cadence."""
from copy import deepcopy
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'godot-game-production'/'scripts'))
from window_pacing import inspect_window

class Standalone(unittest.TestCase):
    def setUp(self):
        win=dict(root=True,owned=False,child=False,iconic=False,cloaked=False,foreground=False,inside=True,hwnd=51,x=-1920,y=50,width=1280,height=720)
        self.log=dict(mode='play',skips=0,draws=[[500000+k*1000000//60,k] for k in range(61)])
        self.app=dict(pid=172,hwnd=51,mode='play',count=61,bad_at=-1,first=400.,last=401.,first_us=500001,last_us=1500002,width=1280,height=720,args=['--single-window'],user_args=[])
        self.record=dict(pid=172,mode='play',command=['godot.exe','--single-window'],returncode=0,
                    samples=[[n/8,deepcopy(win),399.875+n/8] for n in range(11)])
    def score(self):
        return inspect_window(self.log,self.app,self.record,count=61,width=1280,height=720)
    def test_negative_position_on_actual_monitor_and_background_focus(self):
        self.assertTrue(self.score()['stable'])
        self.assertEqual(self.score()['foreground_samples'],0)
        self.assertIsNone(self.score()['five_point_samples'])
    def test_window_must_be_visible_and_same_size_for_each_sample(self):
        for key,value in dict(root=False,owned=True,child=True,iconic=True,cloaked=True,inside=False,hwnd=52,width=740,height=719,cloaked2=None).items():
            self.setUp()
            self.record['samples'][2][1]['cloaked' if key=='cloaked2' else key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):self.score()
    def test_launch_flags_cannot_be_hidden_in_another_log(self):
        for flag in ('--fixed-fps','--wid=19','--headless','--write-movie','--disable-render-loop','--minimized','--time-scale','--display-driver=headless'):
            for dest in ['args','command']:
                self.setUp()
                (self.app if dest=='args' else self.record)[dest].append(flag)
                with self.subTest(flag=flag,dest=dest),self.assertRaises(ValueError):self.score()
    def test_missing_coverage_or_bad_order(self):
        for a,b in [(0,4),(4,7),(6,11)]:
            self.setUp()
            del self.record['samples'][a:b]
            with self.assertRaises(ValueError):self.score()
        self.setUp()
        self.record['samples'].reverse()
        with self.assertRaises(ValueError):self.score()
    def test_pid_pose_and_clock_binding(self):
        for key,value in dict(mode='live',pid=52,count=22,bad_at=0,first_us=320000,first=395.,last_us=1470000,width=1290).items():
            self.setUp()
            self.app[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):self.score()
    def test_no_window_or_malformed_record(self):
        for item in [None,{},[],[None],1]:
            self.record['samples'][2][1]=item
            with self.assertRaises(ValueError):self.score()
    def test_stutter_is_still_a_failure(self):
        self.log['draws'][20][0]+=9000
        self.assertFalse(self.score()['stable'])
    def test_shortcuts_do_not_pass(self):
        for key,value in dict(mode='film',skips=1,warm=1,fixed_fps=60).items():
            self.setUp()
            self.log[key]=value
            with self.assertRaises(ValueError):self.score()
        self.setUp()
        self.log['draws'][3][1]=2
        with self.assertRaises(ValueError):self.score()

    @unittest.skipUnless(sys.platform=="win32", "Win32 evidence collection")
    def test_probe_rejects_embedded_launch_before_starting(self):
        import subprocess,tempfile
        with tempfile.TemporaryDirectory() as t:
            dest=Path(t)/'windows.json'
            command=[sys.executable,str(Path(__file__).resolve().parents[1]/'godot-game-production'/'scripts/window_probe.py'),
                     str(dest),'play','Godot.exe','--wid','123']
            r=subprocess.run(command,capture_output=True,text=True)
            self.assertIn("unsuitable playback option",r.stderr)
            self.assertFalse(dest.exists())

    def test_coverage_must_be_explicit(self):
        for source,key in [('record','command'),('window','foreground')]:
            self.setUp()
            if source=='window':
                del self.record['samples'][2][1][key]
            else:
                self.record[key]=[]
            with self.subTest(key=key),self.assertRaises(ValueError):self.score()

    def test_optional_five_point_observation(self):
        for _, win, _ in self.record['samples']:
            win['points']=5
        def exposed():
            return inspect_window(self.log,self.app,self.record,count=61,width=1280,height=720,
                                  require_points=True)
        self.assertEqual(exposed()['five_point_samples'],9)
        for value in [4,None,6,True]:
            self.record['samples'][3][1]['points']=value
            with self.subTest(value=value), self.assertRaises(ValueError):
                exposed()
        del self.record['samples'][3][1]['points']
        with self.assertRaises(ValueError):exposed()
        self.assertEqual(self.score()['five_point_samples'],8)

    def test_monotonic_coverage_and_accumulated_clock_drift(self):
        del self.record['samples'][4]
        self.record['samples'][4][0]+=.04
        with self.assertRaises(ValueError):self.score()
        self.setUp()
        for i,sample in enumerate(self.record['samples']):
            sample[0]=i*.17
        with self.assertRaises(ValueError):self.score()
        self.setUp()
        self.record['samples'][4][0]+=.02
        self.assertAlmostEqual(self.score()['max_gap_ms'],145.0)
