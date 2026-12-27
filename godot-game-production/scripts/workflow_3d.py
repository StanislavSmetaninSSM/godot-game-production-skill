"""Opt-in local guide selection, checked copies and minimal diagnostic records."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import time

from godot_probe import require, strict_json

GUIDES = Path(__file__).resolve().parents[1] / "references" / "3d"
SUBJECTS = {
    "robot": "objects",
    "prop": "objects",
    "vehicle": "vehicles",
    "plant": "world",
    "environment": "world",
    "character": "characters",
    "creature": "creatures",
}
BLOCK = 1024**2


def fingerprint(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(BLOCK):
            h.update(chunk)
    return h.hexdigest()


def plan(a):
    parts = sorted(set(a.subjects))
    scope = dict(action=a.action, subjects=parts, reference=a.reference, export=a.export)
    if a.action != "build":
        require(not a.export and not parts and not a.reference, "Only build takes design choices")
        options = {
            "review": ["inspection", "tools"],
            "export": ["delivery", "tools", "inspection"],
            "repair": ["recovery", "inspection"],
        }
        return scope, {a.action: options[a.action]}
    require(parts, "Resolve ambiguous subjects before reading")
    phases = {}
    if a.reference:
        phases["design"] = ["design", "reference-views", "inspection"]
    phases["model"] = list(
        dict.fromkeys(
            ["production", "forms"]
            + ["objects"] * ("vehicle" in parts)
            + [SUBJECTS[k] for k in parts]
            + ["surfaces", "inspection"]
        )
    )
    if a.export:
        phases["export"] = ["delivery", "tools"]
    return scope, phases


def guide(a):
    scope, phases = plan(a)
    docs = {k: [x + ".md" for x in v] for k, v in phases.items()}
    if a.command == "preview":
        titles = {}
        for names in docs.values():
            for name in names:
                with (GUIDES / name).open(encoding="utf8") as f:
                    titles[name] = f.readline(256).strip().lstrip("# ")
        return dict(scope=scope, phases=list(docs), guides=docs, titles=titles)
    require(
        a.phase in docs and 1 <= a.budget <= 200000, "Phase unavailable or budget outside 1..200000"
    )
    old = {}
    if a.retained:
        previous = strict_json(a.retained.read_text(encoding="utf-8-sig"))
        require(
            isinstance(previous, dict) and previous.get("scope") == scope,
            "Brief changed, discard old context",
        )
        old = previous.get("receipts")
        require(isinstance(old, dict), "Invalid receipts")
        prior = previous.get("phase")
        require(prior in docs, "Unknown retained phase")
        if a.phase != prior:
            require(
                not previous.get("missing") and set(docs[prior]) <= old.keys(),
                "Incomplete context, reread phase " + prior,
            )
    remaining = a.budget
    sent, receipts, missing = {}, {}, []
    for name in dict.fromkeys(d for names in docs.values() for d in names):
        if name not in docs[a.phase] and name not in old:
            continue
        data = (GUIDES / name).read_bytes()
        sig = hashlib.sha256(data).hexdigest()
        if old.get(name) == sig:
            receipts[name] = sig
        elif name in docs[a.phase]:
            content = data.decode("utf8")
            if len(content) > remaining:
                missing.append(dict(path=name, characters=len(content)))
            else:
                sent[name] = content
                receipts[name] = sig
                remaining -= len(content)
        else:
            phase = next(key for key, names in docs.items() if name in names)
            raise ValueError("Changed guide, reread phase " + phase + " or start fresh")
    return dict(scope=scope, phase=a.phase, delivered=sent, receipts=receipts, missing=missing)


def transfer(a):
    src = a.source.resolve(strict=True)
    dest = a.destination.absolute()
    limit = a.limit_mib * BLOCK
    require(
        0 < src.stat().st_size <= limit and src.is_file(),
        "Expected nonempty local file within budget",
    )
    require(not os.path.lexists(dest), "Destination already exists")
    h = hashlib.sha256()
    size = 0
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        stage = Path(temp) / "staged"
        with src.open("rb") as f, stage.open("xb") as out:
            before = os.fstat(f.fileno())
            while chunk := f.read(BLOCK):
                size += len(chunk)
                require(size <= limit, "Transfer budget exceeded")
                h.update(chunk)
                out.write(chunk)
        sig = h.hexdigest()
        require(a.sha256 is None or a.sha256.lower() == sig, "Sender digest mismatch")
        current = src.stat()
        require(
            os.path.samestat(before, current)
            and size == current.st_size == before.st_size
            and current.st_mtime_ns == before.st_mtime_ns
            and fingerprint(src) == sig,
            "Source changed",
        )
        require(fingerprint(stage) == sig, "Staging mismatch")
        os.link(stage, dest)
        require(
            dest.stat().st_size == size and fingerprint(dest) == sig, "Check the published copy"
        )
    return dict(sha256=sig, bytes=size)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    actions = p.add_subparsers(dest="command", required=True)
    for op in ("preview", "read", "copy", "record"):
        cmd = actions.add_parser(op)
        cmd.add_argument("--trace", type=Path, required=op == "record")
        if op in ("preview", "read"):
            cmd.add_argument("action", choices=["build", "review", "export", "repair"])
            cmd.add_argument("--subjects", nargs="+", choices=SUBJECTS, default=[])
            cmd.add_argument("--reference", action="store_true")
            cmd.add_argument("--export", action="store_true")
            if op == "read":
                cmd.add_argument("--phase", required=True)
                cmd.add_argument("--budget", type=int, default=48000)
                cmd.add_argument("--retained", type=Path)
        elif op == "copy":
            cmd.add_argument("source", type=Path)
            cmd.add_argument("destination", type=Path)
            cmd.add_argument("--limit-mib", type=int, default=256)
            cmd.add_argument("--sha256")
        else:
            cmd.add_argument("decision", choices=["observed", "review", "failed", "skipped"])
            cmd.add_argument("artifacts", type=Path, nargs="+")
    a = p.parse_args()
    start = time.monotonic()
    kind = {"copy": "transfer", "record": "attestation"}.get(a.command, "context")
    entry = dict(
        kind=kind, operation=a.command, status="error", utc=datetime.now(timezone.utc).isoformat()
    )
    if a.trace:
        inputs = [v for k, v in vars(a).items() if isinstance(v, Path) and k != "trace"] + getattr(
            a, "artifacts", []
        )
        require(
            a.trace.suffix.lower() in (".jsonl", ".log", "")
            and not a.trace.is_symlink()
            and not a.trace.resolve().is_relative_to(GUIDES.parents[1]),
            "Use a dedicated external trace",
        )
        for path in inputs:
            require(
                a.trace.resolve() != path.resolve()
                and not (a.trace.exists() and path.exists() and path.samefile(a.trace)),
                "Trace aliases an input or output",
            )
        if a.trace.exists():
            require(a.trace.is_file(), "Invalid trace")
            with a.trace.open("rb") as f:
                first = f.readline(16384)
            require(
                not first
                or (
                    first.endswith(b"\n")
                    and strict_json(first).get("schema") == "workflow-event/v1"
                ),
                "Expected workflow log",
            )
    try:
        if kind == "context":
            result = guide(a)
            entry.update(
                action=result["scope"]["action"],
                phase=result.get("phase"),
                documents=list(result.get("receipts", {}).values()),
                pending=len(result.get("missing", [])),
            )
        elif kind == "transfer":
            result = transfer(a)
            entry.update(result)
        else:
            result = dict(decision=a.decision, digests=[fingerprint(f) for f in a.artifacts])
            entry.update(result)
        entry["status"] = "ok"
    finally:
        if a.trace:
            entry.update(
                schema="workflow-event/v1", elapsed_ms=round((time.monotonic() - start) * 1000)
            )
            with a.trace.open("a", encoding="utf8") as log:
                log.write(json.dumps(entry) + "\n")
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, AttributeError, OSError, RecursionError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
