"""Route telemetry must not reward omitted work, time or memory."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'godot-game-production/scripts'))
from route_profile import analyze, compare


class TestProfile(unittest.TestCase):
    def setUp(self):
        self.rows = [[k*1000000//60,k,k,2,3,4,15,200,100,1+k%60//20,4] for k in range(120)]
        self.budget = dict(lap=60, video_bytes=500, p95_ms=17.67, worst_ms=20.834)
        self.stats = analyze(self.rows,**self.budget)

    def test_split(self):
        self.assertTrue(self.stats['within_budget'])
        self.assertEqual(2,len(self.stats['laps']))
        self.assertEqual(3,self.stats['laps'][1]['world_us']['p95'])
        self.assertEqual(4,self.stats['laps'][0]['effects_us']['max'])
        self.assertEqual(100,self.stats['peak_video_bytes'])
        self.assertFalse(analyze(self.rows,**dict(self.budget,video_bytes=99))['within_budget'])
        self.assertFalse(analyze(self.rows,**dict(self.budget,p95_ms=16.5))['within_budget'])
        self.rows[60][0]+=4500
        self.assertFalse(analyze(self.rows,**self.budget)['within_budget'])

    def test_gaps(self):
        for index,value in [(0,0),(1,39),(2,39),(3,-1),(4,None),(5,True),(6,0),(7,0),(8,0),(9,2),(10,-2)]:
            with self.subTest(column=index):
                rows=deepcopy(self.rows)
                rows[40][index]=value
                with self.assertRaises(ValueError):
                    analyze(rows,**self.budget)
        with self.assertRaises(ValueError):
            analyze(self.rows[:-1],**self.budget)

    def test_equivalent_load(self):
        other=deepcopy(self.rows)
        for row in other:row[6]-=5
        self.assertEqual(5,compare(self.rows,other,**self.budget)['mean_calls_saved'])
        for row in other:row[10]+=1
        with self.assertRaises(ValueError):
            compare(self.rows,other,**self.budget)

    def test_first_divergent_query_at_reload(self):
        from route_profile import check_replay
        route = [[1,'moving'],[2,'closed']]
        check_replay(route * 2, lap=2, reference=route)
        stale = route + [[1,'open'],route[1]]
        with self.assertRaisesRegex(ValueError, 'tick 2'):
            check_replay(stale, lap=2)
        with self.assertRaisesRegex(ValueError, 'tick 0'):
            check_replay(route * 2, lap=2, reference=stale[2:])
        for rows in [route, [None]*4, [[]]*4, [[True],[1],[1],[1]]]:
            with self.assertRaises(ValueError):
                check_replay(rows, lap=2)
