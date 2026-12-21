"""Bounded diagnostics for trusted, imported Godot 4 projects. See references/godot-checks.md."""

import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys

PROBE = Path(__file__).with_name("runtime_probe.gd").resolve()


def require(flag, message):
    if not flag:
        raise ValueError(message)


def strict_json(raw):
    def unique(items):
        obj = dict(items)
        require(len(obj) == len(items), "duplicate JSON key")
        return obj

    def number(token):
        result = float(token)
        require(math.isfinite(result), "expected finite number")
        return result

    return json.loads(raw, object_pairs_hook=unique, parse_float=number, parse_constant=number)


def fields(obj, mandatory, optional=()):
    require(
        isinstance(obj, dict) and set(mandatory) <= obj.keys() <= set(mandatory) | set(optional),
        f"expected fields {mandatory}, optional {optional}",
    )


def name(value):
    return (
        isinstance(value, str)
        and bool(value.strip())
        and value == value.strip()
        and not re.search(r"[\x00-\x1f:\\]", value)
    )


def relative(path):
    return name(path) and all(x not in ("", ".", "..") for x in path.split("/"))


def numeric(v):
    return type(v) in (int, float) and abs(v) <= 2**53 - 1 and math.isfinite(v)


def validate(plan):
    fields(plan, ["scene", "ticks", "inputs", "checks"])
    scene = plan["scene"]
    require(
        isinstance(scene, str)
        and scene.startswith("res://")
        and relative(scene[6:])
        and scene.endswith((".tscn", ".scn")),
        "invalid scene",
    )
    ticks = plan["ticks"]
    require(type(ticks) is int and 1 <= ticks <= 36000, "ticks must be an integer in 1..36000")
    for section in ("inputs", "checks"):
        rows = plan[section]
        require(isinstance(rows, list) and len(rows) <= 20000, section + " must be a bounded array")
        for i, row in enumerate(rows):
            tick = row.get("tick") if isinstance(row, dict) else None
            require(type(tick) is int and 0 <= tick < ticks, f"{section}[{i}] tick outside plan")
    require(plan["checks"], "at least one check is required")
    seen = set()
    for item in plan["inputs"]:
        fields(item, ["tick", "action", "event"], ["strength"])
        require(
            item["event"] in ("tap", "press", "release") and name(item["action"]),
            "invalid action or event",
        )
        key = (item["tick"], item["action"])
        require(key not in seen, "conflicting action on same tick")
        seen.add(key)
        if "strength" in item:
            x = item["strength"]
            require(item["event"] != "release" and numeric(x) and 0 < x <= 1, "invalid strength")
    for check in plan["checks"]:
        if "pressed" in check:
            fields(check, ["tick", "action", "pressed"])
            require(
                name(check["action"]) and type(check["pressed"]) is bool, "invalid input predicate"
            )
            continue
        node = check.get("node")
        require(node == "." or relative(node), "node must be scene relative")
        if "exists" in check:
            fields(check, ["tick", "node", "exists"])
            require(type(check["exists"]) is bool, "exists must be boolean")
            continue
        fields(check, ["tick", "node", "property", "value"], ["op", "tolerance"])
        key = check["property"]
        require(
            isinstance(key, str) and re.fullmatch(r"\w+(?::\w+)*", key), "invalid property path"
        )
        op = check.get("op", "==")
        value = check["value"]
        require(op in ("==", "!=", "<", "<=", ">", ">=", "approx"), "invalid comparison")
        require(
            numeric(value) or (op in ("==", "!=") and type(value) in (str, bool)),
            "invalid expected value",
        )
        if op == "approx":
            tol = check.get("tolerance")
            require(numeric(tol) and tol >= 0, "approx needs a nonnegative absolute tolerance")
        else:
            require("tolerance" not in check, "tolerance only applies to approx")


def matches(check, actual):
    expected = next(check[k] for k in ("exists", "pressed", "value") if k in check)
    op = check.get("op", "==")
    if numeric(expected):
        require(numeric(actual), "expected a numeric observation")
    elif type(actual) != type(expected):
        return False
    if op == "approx":
        return abs(actual - expected) <= check["tolerance"]
    if op == "==":
        return actual == expected
    if op == "!=":
        return actual != expected
    return {
        "<": actual < expected,
        "<=": actual <= expected,
        ">": actual > expected,
        ">=": actual >= expected,
    }[op]


def reconcile(plan, trace):
    """Rebuild the schedule independently. Equal counts alone cannot prove execution."""
    fields(trace, ["ticks", "events"])
    require(
        type(trace["ticks"]) is int and trace["ticks"] == plan["ticks"], "incomplete physics run"
    )
    schedule = defaultdict(list)
    for i, row in enumerate(plan["inputs"]):
        schedule[row["tick"]].append((1, row["event"], i))
        if row["event"] == "tap":
            schedule[row["tick"] + 1].append((0, "up", i))
    for i, row in enumerate(plan["checks"]):
        schedule[row["tick"]].append((2, "check", i))
    expected = [
        [tick, kind, i]
        for tick in sorted(schedule)
        for _, kind, i in sorted(schedule[tick], key=lambda e: e[0])
    ]
    events = trace["events"]
    require(isinstance(events, list) and len(events) == len(expected), "event coverage mismatch")
    for key, row in zip(expected, events):
        check = key[1] == "check"
        require(
            isinstance(row, list)
            and len(row) == 3 + int(check)
            and row[:3] == key
            and type(row[0]) is int
            and type(row[2]) is int,
            f"missing or out of order: {key}",
        )
        if check:
            predicate = plan["checks"][key[2]]
            require(
                matches(predicate, row[3]),
                f"check {key[2]} failed at tick {key[0]}: observed {row[3]!r}, expected {predicate}",
            )


def log_errors(text, exception="", reason=""):
    """Exempt only an exact, single known diagnostic, with a visible reason."""
    require(
        bool(exception.strip()) == bool(reason.strip())
        and (not exception or re.fullmatch(r"(?:SCRIPT )?ERROR: [^\r\n]+", exception)),
        "pair a literal error with its reason",
    )
    errors, accepted = [], []
    for line in text.splitlines():
        line = line.strip()
        if re.search(
            r"\b(?:ERROR|FATAL|CRASH)\s*:|^ERROR\b|^SCRIPT ERROR\b|crashed with signal", line, re.I
        ):
            if exception and line == exception:
                accepted.append(dict(line=line, reason=reason))
            else:
                errors.append(line)
    return errors, accepted


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, obj):
    path.write_text(
        json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf8"
    )


def import_project(command, log, entry, timeout):
    """Run the editor only on explicit request. Keep partial bytes even on timeout."""
    entry.update(stage="import", log=log.name, deadline=timeout)
    with log.open("xb") as output:
        try:
            child = subprocess.run(
                command, stdout=output, stderr=subprocess.STDOUT, timeout=timeout
            )
        except subprocess.TimeoutExpired:
            entry["timed_out"] = True
            raise
        finally:
            output.flush()
            entry["sha256"] = digest(log)
    entry["exit"] = child.returncode
    raw = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf8", errors="replace"))
    entry["errors"], _ = log_errors(raw)
    require(child.returncode == 0 and not entry["errors"], "Godot import failed, see import.log")
    for stage in ("first_scan_filesystem", "loading_editor_layout"):
        require(
            re.search(r"(?m)^\s*\[\s*DONE\s*\]\s+" + stage + r"\s*$", raw),
            "Missing import completion for " + stage,
        )


def phase(args, report, stage):
    out = args.out
    log = out / (stage + ".log")
    result = out / (stage + ".json")
    cmd = [
        args.godot,
        "--headless",
        "--path",
        str(args.project),
        "--script",
        str(PROBE),
        "--",
        stage,
        str(out),
    ]
    with log.open("xb") as stream:
        try:
            child = subprocess.run(
                cmd, stdout=stream, stderr=subprocess.STDOUT, timeout=args.timeout
            )
        finally:
            stream.flush()
            entry = dict(stage=stage, log=log.name, sha256=digest(log))
            report["phases"].append(entry)
    entry["exit"] = child.returncode
    text = log.read_text(encoding="utf8", errors="replace")
    errors, accepted = (
        log_errors(text, args.allow_line, args.reason) if stage == "runtime" else log_errors(text)
    )
    entry.update(errors=errors, accepted=accepted)
    require(result.is_file(), f"{stage} did not finish, see {log.name}")
    entry.update(data=result.name, data_sha256=digest(result))
    data = strict_json(result.read_text(encoding="utf8"))
    require(isinstance(data, dict), f"invalid {stage} record")
    require("failure" not in data, str(data.get("failure")))
    if stage == "resources":
        report["unresolved_uids"] = data.get("unresolved_uids", [])
        report["relocations"] = data.get("relocations", [])
        report["missing"] = data.get("missing", [])
        report["checked"] = data.get("checked", 0)
        require(not report["missing"] and report["checked"] > 0, "missing or unreadable resources")
        require(
            not report["unresolved_uids"],
            "unresolved resource identity, reimport and review references",
        )
    require(child.returncode == 0 and not errors, f"{stage} errors, see {log.name}")
    return data


def execute(args, plan):
    args.project = args.project.resolve(strict=True)
    require((args.project / "project.godot").is_file(), "missing project.godot")
    require(1 <= args.timeout <= 1800, "timeout must be 1..1800 seconds")
    require(
        plan is not None or not (args.allow_line or args.reason), "runtime exceptions require run"
    )
    if args.import_timeout is not None:
        require(1 <= args.import_timeout <= 86400, "import timeout must be 1..86400 seconds")
    log_errors("", args.allow_line, args.reason)
    args.out = args.out.resolve()
    require(not args.out.is_relative_to(args.project), "use a fresh output outside the project")
    args.out.mkdir(parents=True, exist_ok=False)
    report = dict(
        status="FAILED",
        phases=[],
        project=str(args.project),
        godot=args.godot,
        probe_sha256=digest(PROBE),
        driver_sha256=digest(Path(__file__)),
        scope="Local diagnostic only. No visual, gameplay or release acceptance.",
    )
    try:
        if plan is not None:
            write(args.out / "plan.json", plan)
            report["plan_sha256"] = digest(args.out / "plan.json")
        if args.import_timeout is not None:
            entry = {}
            report["phases"].append(entry)
            import_project(
                [args.godot, "--headless", "--path", str(args.project), "--import"],
                args.out / "import.log",
                entry,
                args.import_timeout,
            )
        phase(args, report, "resources")
        if plan is not None:
            trace = phase(args, report, "runtime")
            report["trace"] = trace
            reconcile(plan, trace)
            require(report["plan_sha256"] == digest(args.out / "plan.json"), "plan changed")
        report["status"] = "OBSERVED" if plan else "RESOURCES_ONLY"
    except (ValueError, OSError, subprocess.SubprocessError, RecursionError) as exc:
        report["failure"] = str(exc)
        raise
    finally:
        write(args.out / "report.json", report)
    return report["status"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("validate").add_argument("plan", type=Path)
    for mode in ("resources", "run"):
        p = modes.add_parser(mode)
        p.add_argument("project", type=Path)
        p.add_argument("out", type=Path)
        if mode == "run":
            p.add_argument("plan", type=Path)
        p.add_argument("--godot", default="godot")
        p.add_argument("--timeout", type=int, default=120)
        p.add_argument(
            "--import-timeout",
            type=int,
            help="Opt in to editor import on a trusted copy with a separate deadline in seconds",
        )
        p.add_argument("--allow-line", default="")
        p.add_argument("--reason", default="")
    args = parser.parse_args()
    try:
        plan = None
        if args.mode != "resources":
            plan = strict_json(args.plan.read_text(encoding="utf-8-sig"))
            validate(plan)
        print("VALID_PLAN" if args.mode == "validate" else execute(args, plan))
        return 0
    except (ValueError, OSError, subprocess.SubprocessError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
