from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1] / "godot-game-production"
sys.path.insert(0, str(ROOT / 'scripts'))
from gait_variation import assess_steps, lag_ticks


def samples():
    # contact, lifted, held to the next contact
    return [dict(paw=i, tick=t+10*i, point=[x, i * 0.2], lift=h)
            for t, x, h in [(10,0.,.061),(59,.74,.080),(106,1.52,.064),(154,2.27,.07)]
            for i in range(4)]


class NaturalWalk(unittest.TestCase):
    def measure(self, events):
        return assess_steps(events, 4, bounds=[(43,53),(.65,.86),(.05,.105)],
                            min_ranges=[1,.015,.004])

    def test_offsets_are_not_cycle_variation(self):
        for channel in ['tick', 'point', 'lift']:
            rows = samples()
            for i, row in enumerate(rows[2::4]):
                row[channel] = dict(tick=30+i*48, point=[i*.76,.4], lift=.063)[channel]
            with self.assertRaisesRegex(ValueError, 'paw 2'):
                self.measure(rows)

    def test_scope_and_bounds(self):
        r = self.measure(samples())
        self.assertEqual(len(r), 4)
        self.assertEqual(r[1]['ticks'], [49,47,48])
        for key, value in [('tick',True),('point',[1,2,3]),('lift',.25),('lift',float('nan')),('paw',-1)]:
            rows = samples()
            rows[5][key] = value
            with self.assertRaises(ValueError):
                self.measure(rows)
        with self.assertRaises(ValueError):
            self.measure(samples()[:8])

    def test_lag_is_positive_only_in_the_following_direction(self):
        base = [0,1,4,6,4,0,-2,-1,0,2,5,2,0,1,0,2,0,-1,0,1,2,4,7,2]
        delayed = [0,0,0] + base[:-3]
        self.assertEqual(lag_ticks(base, delayed, 5)[0], 3)
        self.assertEqual(lag_ticks(delayed, base, 5)[0], -3)
        self.assertEqual(lag_ticks(base, base, 5)[0], 0)
        for invalid in [[0]*len(base), base[:-1], base[:-1]+[float('nan')]]:
            with self.assertRaises(ValueError):
                lag_ticks(base, invalid, 5)

    def test_lateral_support_is_signed_and_covers_both_sides(self):
        from gait_variation import assess_lean
        # Per tick, lateral offsets of planted paws and shoulder and hip centres.
        rows = [([-.14, -.12], -.024, -.017), ([.14, -.14], .003, -.001),
                ([.14, .12], .026, .012), ([.12, .13, -.13], .01, .015)]
        def check(items):
            return assess_lean(items, min_each=1, minimum=.002)
        result = check(rows)
        self.assertEqual(result, dict(ticks=2, min_fore=.024, min_rear=.012))
        for modified in [([-.14, -.12], .024, -.017), ([-.14, -.12], -.024, .017),
                         ([-.14, -.12], -.024, 0), ([-.14, -.12], -.024, float('nan')),
                         ([False, -.12], -.024, -.017)]:
            with self.assertRaises(ValueError):
                check([modified] + rows[1:])
        with self.assertRaises(ValueError):
            check(rows[1:])
        with self.assertRaises(ValueError):
            assess_lean(rows, min_each=2, minimum=.002)
        with self.assertRaises(ValueError):
            assess_lean(rows, min_each=1, minimum=-.005)

    def test_skill_route(self):
        for name in ['SKILL.md','references/motion-quality.md','references/secondary-motion.md']:
            self.assertIn('quadruped-walk.md', (ROOT/name).read_text(encoding='utf8'))
        self.assertIn('gait_variation.py', (ROOT/'references/quadruped-walk.md').read_text(encoding='utf8'))


class InternalMotion(unittest.TestCase):
    def test_mid_swing_and_roll_are_independent(self):
        from gait_variation import assess_swing
        rows=[(.43,-19.,11.),(.57,-27.,18.),(.50,-21.,13.)]
        def check(seq):
            return assess_swing(seq,min_progress_range=.09,min_roll_range=6.)
        self.assertAlmostEqual(check(rows)['progress_range'],.14)
        for bad in [[(.5,a,b) for x,a,b in rows],[(x,-19.,11.) for x,a,b in rows],
                    rows[:2], rows[:2]+[(float('nan'),-12.,8.)],rows[:2]+[(.4,1.,19.)]]:
            with self.assertRaises(ValueError):
                check(bad)

    def test_wave_needs_propagation_at_both_joints(self):
        from gait_variation import assess_wave
        import math
        def signal(delay):
            return [math.sin((i-delay)*.15) for i in range(90)]
        def check(delays):
            return assess_wave([signal(t) for t in delays],radius=12,minimum_delay=3,
                               min_correlation=.70,min_range=1.0)
        self.assertEqual(check([0,4,10])['lags'],[4,6])
        for ds in [[0,0,5],[0,6,6],[0,5,2],[0,12,17],[0,4]]:
            with self.assertRaises(ValueError):
                check(ds)

    def test_volume_and_order_are_distinct(self):
        from gait_variation import assess_sections
        def check(rows):
            return assess_sections(rows,min_area_ratio=.95,min_forward_ratio=.25)
        check([[.99,.32],[.98,.55]])
        for rows in [[],[[.62,.4]],[[.98,-.12]],[[float('nan'),.3]]]:
            with self.assertRaises(ValueError):
                check(rows)


class FootfallRhythm(unittest.TestCase):
    def measure(self,ticks,old=None):
        from gait_variation import assess_rhythm
        def seq(t):
            return [(x,[1,2,0,3][i%4]) for i,x in enumerate(t)]
        return assess_rhythm(seq(ticks),seq(old if old is not None else range(0,len(ticks)*12,12)),
                             fast_max=46,slow_min=50,min_mean_shift=3.)

    def test_phrases_involve_all_four_paws(self):
        ticks=[*range(0,105,13),*range(115,203,11)]
        info=self.measure(ticks)
        self.assertEqual(info['slow_start'],0)
        self.assertGreaterEqual(info['fast_start'],5)
        self.assertAlmostEqual(info['mean_abs_shift'],64/17)

    def test_shifts_alternation_short_runs_and_invalid_labels(self):
        from gait_variation import assess_rhythm
        base=list(range(0,17*12,12))
        for times in [[t+7 for t in base],[t+(-1)**j*2+7 for j,t in enumerate(base)],
                      [t+x for t,x in zip(base,[0,1,2,3,4,5,6,7,8,9,10,11,9,9,8,8,7])],base[:7]]:
            with self.assertRaises(ValueError):
                self.measure(times)
        times=[*range(0,105,13),*range(115,203,11)]
        with self.assertRaises(ValueError):
            self.measure(times, times)
        with self.assertRaises(ValueError):
            self.measure([x+42 for x in times],times)
        valid=[(x,i%4) for i,x in enumerate(times)]
        for bad in [valid[:-1], [(x,(i+1)%4) for x,i in valid],[(True,0)]+valid[1:],
                    [(0,0),(0,1)]+valid[2:]]:
            with self.assertRaises(ValueError):
                assess_rhythm(bad,valid,fast_max=46,slow_min=50,min_mean_shift=3.)


class Distance(unittest.TestCase):
    def report(self, events, tolerance=1, separation=1):
        from gait_variation import contact_runs
        return contact_runs(events, tolerance=tolerance, separation=separation)

    def events(self,gaps):
        rows=[(0,2)]
        for gap in gaps:
            rows.append((rows[-1][0]+gap,(2,0,3,1)[len(rows)%4]))
        return rows

    def test_full_repeat_and_separate_paw_periods(self):
        r=self.report(self.events([11,13,10,14]*12))
        self.assertEqual(r['same_start']['count'],24)
        self.assertEqual(r['any_start']['count'],24)
        self.assertEqual([x['count'] for x in r['paws']],[5,5,6,5])
        self.assertIsNone(self.report(self.events([12]*48),separation=1000)['any_start'])

    def test_different_starting_paw(self):
        r=self.report(self.events([10,12,14]*8),0)
        self.assertEqual(r['any_start']['count'],12)
        # Break the alignment at twelve. An odd lag can still match a long run.
        r=self.report(self.events([10,12,14,15,11]*5),0)
        self.assertEqual(r['any_start']['count'],10)
        self.assertEqual(r['same_start']['count'],5)
        self.assertEqual(r['any_start']['starts'],[0,124])

    def test_rejects_missing_or_swapped_contacts(self):
        rows=self.events([12]*40)
        for case in (rows[:10],rows[:9]+rows[10:],rows[:10]+rows[9:],
                     rows[:4]+[(48,False)]+rows[5:]):
            with self.assertRaises(ValueError):self.report(case)

    def test_limit_same_paw_change_even_if_individual_gaps_are_safe(self):
        from gait_variation import plan_footfalls
        seq=plan_footfalls(([10]*4+[14]*4)*6, gaps=(9,15), periods=(43,53),
                           max_change=4, max_period_change=5,
                           limits={1:7}, paw_limits={1:5})
        cycles=[sum(seq[i:i+4]) for i in range(len(seq)-3)]
        self.assertLessEqual(max(abs(a-b) for a,b in zip(cycles,cycles[4:])),5)

    def test_repeated_goal_is_constrained_on_both_clocks(self):
        from gait_variation import plan_footfalls
        kw=dict(gaps=(9,15),periods=(43,53),max_change=4,limits={1:7},paw_limits={1:5})
        seq=plan_footfalls([12]*150,**kw)
        self.assertEqual(seq,plan_footfalls([12]*150,**kw))
        r=self.report(self.events(seq))
        self.assertLessEqual(r['any_start']['count'],7)
        self.assertLessEqual(max(x['count'] for x in r['paws']),5)
        self.assertTrue(all(9<=n<=15 for n in seq))
        self.assertTrue(all(abs(a-b)<=4 for a,b in zip(seq,seq[1:])))
        self.assertTrue(all(43<=sum(seq[i:i+4])<=53 for i in range(len(seq)-3)))
        with self.assertRaises(ValueError):
            plan_footfalls([12]*150, **kw, budget=5)
        with self.assertRaises(ValueError):
            plan_footfalls([12]*20,**dict(kw,gaps=(12,12)))

    def test_rejects_overlapping_runs_of_consecutive_landings(self):
        from gait_variation import plan_footfalls
        # The two runs of eight intervals share seven gaps.
        kw=dict(gaps=(12,12), periods=(48,48), max_change=1,
                limits={1:7}, paw_limits={1:5})
        self.assertEqual(plan_footfalls([12]*8, **kw), [12]*8)
        with self.assertRaisesRegex(ValueError, 'no feasible passage'):
            plan_footfalls([12]*9, **kw)

    def test_rejects_overlapping_runs_of_one_paws_periods(self):
        from gait_variation import plan_footfalls
        # Isolate one paw reaching its seventh period on landing 28.
        kw=dict(gaps=(12,12), periods=(48,48), max_change=1,
                limits={1:30}, paw_limits={1:5})
        self.assertEqual(plan_footfalls([12]*27, **kw), [12]*27)
        with self.assertRaisesRegex(ValueError, 'no feasible passage'):
            plan_footfalls([12]*28, **kw)
