"""Coverage contracts and optional Godot 4 tests on disposable projects."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "godot-game-production/scripts"
sys.path.insert(0, str(SCRIPTS))
from godot_probe import validate, reconcile, log_errors, strict_json

GODOT = os.environ.get("GODOT_BIN")


def plan():
    return dict(
        scene="res://room.tscn",
        ticks=3,
        inputs=[dict(tick=0, event="tap", action="ui_accept")],
        checks=[
            dict(tick=0, node=".", property="total", value=1),
            dict(tick=1, action="ui_accept", pressed=False),
            dict(tick=2, node=".", property="total", value=1),
        ],
    )


class Contract(unittest.TestCase):
    def test_malformed(self):
        for tick in (True, -1, 3, 0.5, 1.0, "1"):
            for section in ["inputs", "checks"]:
                p = plan()
                p[section][0]["tick"] = tick
                with self.subTest(section=section, tick=tick), self.assertRaises(ValueError):
                    validate(p)
        for edits in [
            dict(ticks=True),
            dict(ticks=0),
            dict(checks=[]),
            dict(scene="res://../other.tscn"),
            dict(checks=[dict(tick=0, node=".", exists=True, property="x", value=0)]),
            dict(checks=[dict(tick=0, node="../root", exists=True)]),
            dict(inputs=[dict(tick=0, event="tap", action="x", strength=2)]),
            dict(inputs=plan()["inputs"] * 2),
            dict(extra=1),
        ]:
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                validate(plan() | edits)
        for invalid in ['{"a":2,"a":3}', "[NaN]", "[1e900]"]:
            with self.assertRaises(ValueError):
                strict_json(invalid)

    def test_strict_trace(self):
        p = plan()
        rows = [
            [0, "tap", 0],
            [0, "check", 0, 1],
            [1, "up", 0],
            [1, "check", 1, False],
            [2, "check", 2, 1],
        ]
        reconcile(p, dict(ticks=3, events=rows))
        for events in [
            rows[1:],
            rows + rows[-1:],
            rows[:-1],
            rows[:2] + rows[3:],
            rows[::-1],
            rows[:-1] + [[2, "check", 2, True]],
            rows[:-1] + [[2, "check", 2, 0]],
        ]:
            with self.assertRaises(ValueError):
                reconcile(p, dict(ticks=3, events=events))
        with self.assertRaises(ValueError):
            reconcile(p, dict(ticks=2, events=rows))

    def test_log_scope(self):
        raw = "WARNING: ordinary\nERROR: known\nSCRIPT ERROR: unknown\n   at: file\n"
        errors, exceptions = log_errors(raw, "ERROR: known", "reproduced baseline")
        self.assertEqual(errors, ["SCRIPT ERROR: unknown"])
        self.assertEqual(exceptions, [{"line": "ERROR: known", "reason": "reproduced baseline"}])
        self.assertTrue(log_errors(raw)[0])
        for args in [("known", ""), ("", "ignore"), (".*", "ignore")]:
            with self.assertRaises(ValueError):
                log_errors(raw, *args)


@unittest.skipUnless(GODOT, "Set GODOT_BIN for real engine checks")
class Engine(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.project = self.home / "scene with spaces"
        self.project.mkdir()
        self.out = self.home / "proof"
        self.script = self.project / "move.gd"
        self.room = self.project / "room.tscn"
        (self.project / "project.godot").write_text(
            'config_version=5\n[application]\nconfig/name="Runtime checks"\n'
        )
        self.room.write_text(
            '[gd_scene load_steps=2 format=3]\n[ext_resource type="Script" path="res://move.gd" id="1"]\n[node name="Room" type="Node"]\nscript = ExtResource("1")\n'
        )
        self.script.write_text(
            'extends Node\nvar total := 0\nfunc _physics_process(_dt):\n    if Input.is_action_pressed("ui_accept"):\n        total += 1\n'
        )

    def probe(self, p=None, ok=True, extra=()):
        args = ["resources" if p is None else "run", self.project, self.out]
        if p is not None:
            source = self.home / "test.json"
            source.write_text(json.dumps(p))
            args.append(source)
        result = subprocess.run(
            [sys.executable, "-B", SCRIPTS / "godot_probe.py", *args, "--godot", GODOT, *extra],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(result.returncode == 0, ok, result.stderr + result.stdout)
        report = json.loads((self.out / "report.json").read_text(encoding="utf8"))
        self.assertEqual(report["status"] != "FAILED", ok)
        for phase in report["phases"]:
            log = self.out / phase["log"]
            self.assertEqual(hashlib.sha256(log.read_bytes()).hexdigest(), phase["sha256"])
        return report

    def test_tap_and_final_cleanup(self):
        p = plan()
        p["inputs"].append(dict(tick=2, event="tap", action="ui_accept"))
        p["checks"][-1]["value"] = 2
        p["checks"].extend(
            [
                dict(tick=2, node=".", exists=True),
                dict(tick=0, node=".", property="total", op="approx", value=1.0, tolerance=0.01),
            ]
        )
        r = self.probe(p)
        self.assertEqual(r["status"], "OBSERVED")
        self.assertEqual(len({a["log"] for a in r["phases"]}), 2)
        self.assertEqual(r["trace"]["events"][-1], [3, "up", 1])

    def test_runtime_baseline_and_press_release(self):
        with self.script.open("a") as script:
            script.write('\nfunc _ready():\n    push_error("existing runtime issue")\n')
        p = plan()
        p["inputs"] = [
            dict(tick=0, event="press", action="ui_accept"),
            dict(tick=2, event="release", action="ui_accept"),
        ]
        p["checks"][1]["pressed"] = True
        p["checks"][-1]["value"] = 2
        p["checks"].append(dict(tick=2, action="ui_accept", pressed=False))
        r = self.probe(
            p, extra=("--allow-line", "ERROR: existing runtime issue", "--reason", "known")
        )
        self.assertEqual(r["phases"][1]["accepted"][0]["reason"], "known")

    def test_runtime_exemption_never_masks_scan(self):
        with (self.project / "project.godot").open("a") as config:
            config.write('\n[autoload]\nIssue="*res://issue.gd"\n')
        (self.project / "issue.gd").write_text(
            'extends Node\nfunc _ready():\n    push_error("scan issue")\n'
        )
        r = self.probe(
            plan(), False, extra=("--allow-line", "ERROR: scan issue", "--reason", "known")
        )
        self.assertEqual(len(r["phases"]), 1)
        self.assertIn("ERROR: scan issue", r["phases"][0]["errors"])

    def test_no_early_success(self):
        self.script.write_text("extends Node\nfunc _ready():\n    get_tree().quit(0)\n")
        self.probe(plan(), False)

    def test_final_tick_exit_code_is_preserved(self):
        with self.script.open("a") as script:
            script.write(
                "    step += 1\n    if step == 3:\n        get_tree().quit(2)\n\nvar step := 0\n"
            )
        r = self.probe(plan(), False)
        self.assertEqual(r["phases"][-1]["exit"], 2)

    def test_failed_predicate(self):
        self.probe(plan() | {"checks": [dict(tick=1, node=".", exists=False)]}, False)

    def test_unknown_action(self):
        p = plan()
        p["inputs"][0]["action"] = "not_bound_in_project"
        self.probe(p, False)

    def test_errors_cannot_be_suppressed(self):
        with (self.project / "project.godot").open("a") as config:
            config.write("run/disable_stderr=true\n")
        with self.script.open("a") as script:
            script.write('    push_error("physics issue")\n')
        r = self.probe(plan(), False)
        self.assertIn("disabled", r["failure"])

    def test_errors_disabled_by_runtime(self):
        with self.script.open("a") as script:
            script.write(
                '    Engine.print_error_messages = false\n    push_error("hidden error")\n'
            )
        r = self.probe(plan(), False)
        self.assertIn("disabled", r["failure"])

    def test_press_and_release_edges_match_held_state(self):
        self.script.write_text(
            "extends Node\nvar total := 0\nvar releases := 0\n"
            "func _physics_process(_dt):\n"
            '    if Input.is_action_just_pressed("ui_accept") and Input.is_action_pressed("ui_accept"):\n'
            "        total += 1\n"
            '    if Input.is_action_just_released("ui_accept"):\n'
            "        releases += 1\n"
        )
        for tick in (0, 1):
            with self.subTest(tick=tick):
                self.out = self.home / ("edges" + str(tick))
                p = plan()
                p["inputs"][0]["tick"] = tick
                p["checks"] = [
                    dict(tick=tick, node=".", property="total", value=1),
                    dict(tick=tick + 1, node=".", property="releases", value=1),
                    dict(tick=2, node=".", property="total", value=1),
                ]
                self.probe(p)

    def test_current_scene_in_ready(self):
        with self.script.open("a") as script:
            script.write(
                '\nfunc _ready():\n    if get_tree().current_scene != self:\n        push_error("wrong scene")\n'
            )
        self.probe(plan())

    def test_exact_tick_count(self):
        with self.script.open("a") as script:
            script.write('    print("actor tick")\n')
        self.probe(plan())
        lines = (self.out / "runtime.log").read_text().splitlines()
        self.assertEqual(lines.count("actor tick"), plan()["ticks"], lines)

    def test_unresolved_uid_with_valid_fallback(self):
        self.room.write_text(
            self.room.read_text().replace(
                'path="res://move.gd"', 'uid="uid://fake123456" path="res://move.gd"'
            )
        )
        r = self.probe(plan(), False)
        self.assertEqual(len(r["phases"]), 1)
        self.assertIn("fake123456", json.dumps(r["unresolved_uids"]))
        self.assertIn("move.gd", json.dumps(r["unresolved_uids"]))
        self.assertEqual(r["relocations"], [])

    def test_missing_orphan(self):
        (self.project / "orphan.tscn").write_text(
            self.room.read_text().replace("move.gd", "absent.gd")
        )
        r = self.probe(plan(), False)
        self.assertEqual(len(r["phases"]), 1)
        self.assertIn("absent.gd", json.dumps(r))

    def test_stale_path(self):
        subprocess.run(
            [GODOT, "--headless", "--path", self.project, "--import"],
            check=True,
            timeout=50,
            capture_output=True,
        )
        uid = (self.project / "move.gd.uid").read_text().strip()
        self.room.write_text(
            self.room.read_text().replace(
                'path="res://move.gd"', f'uid="{uid}" path="res://old.gd"'
            )
        )
        r = self.probe()
        self.assertEqual(r["status"], "RESOURCES_ONLY")
        self.assertIn("old.gd", json.dumps(r["relocations"]))
        self.assertIn("move.gd", json.dumps(r["relocations"]))

    def test_invalid_plan_never_launches(self):
        p = plan() | dict(ticks=1.5)
        src = self.home / "bad.json"
        src.write_text(json.dumps(p))
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                SCRIPTS / "godot_probe.py",
                "run",
                self.project,
                self.out,
                src,
                "--godot",
                "nonexistent-command",
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ticks", result.stderr)
        self.assertFalse(self.out.exists())
