#!/usr/bin/env python3
"""Append-only lesson design learning ledger; no model training or automatic policy promotion."""
import argparse
from contextlib import contextmanager
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys

# Resolve the shared lock helper within this installed plugin.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] /
                       "secondary-school-lecture-slide" / "scripts"))
try:
    from file_lock import locked_stream
finally:
    sys.path.pop(0)

DEFAULT = Path.home() / ".local/share/secondary-school-lecture-slide/learning/ledger.jsonl"
CATEGORIES = ("pedagogy", "curriculum", "content", "illustration", "layout",
              "teacher-preference", "powerpoint", "workflow", "other")
SCOPES = ("global", "subject", "profile")
NEXT = {
    "OBSERVED": {"VERIFIED", "REJECTED"},
    "VERIFIED": {"PROMOTED", "REJECTED"},
    "PROMOTED": {"RETIRED"},
    "REJECTED": set(),
    "RETIRED": set(),
}

def clean(text, field, limit=1000):
    text = text.strip()
    if not text or len(text) > limit or "\n" in text or "\r" in text:
        raise ValueError(f"{field} must be one line with 1–{limit} characters")
    return text

def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

def fold(events):
    items = {}
    for event in events:
        ident = event["id"]
        action = event["state"]
        if action == "OBSERVED":
            if ident in items:
                raise ValueError(f"Duplicate record event: {ident}")
            data = dict(event)
            data["history"] = [event]
            items[ident] = data
        else:
            if ident not in items or action not in NEXT[items[ident]["state"]]:
                raise ValueError(f"Invalid ledger transition: {ident}, {action}")
            item = items[ident]
            item["state"] = action
            item["history"].append(event)
    return items

@contextmanager
def locked(path, writable=False):
    if not writable and not path.exists():
        yield None, []
        return
    if writable:
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_APPEND, 0o600)
        stream = os.fdopen(fd, "a+", encoding="utf-8")
    else:
        stream = path.open("r", encoding="utf-8")
    with stream, locked_stream(stream, shared=not writable):
        stream.seek(0)
        events = [json.loads(line) for line in stream if line.strip()]
        fold(events)  # fail closed on invalid transition
        yield stream, events

def append(stream, event):
    stream.write(json.dumps(event, ensure_ascii=False, separators=(",", ":"))+"\n")
    stream.flush()
    os.fsync(stream.fileno())

def record(path, *, case, category, scope, selector, before, change, evidence, proposal):
    if category not in CATEGORIES or scope not in SCOPES:
        raise ValueError("Unknown category or scope")
    if scope == "global" and selector:
        raise ValueError("Global scope cannot have a selector")
    if scope != "global" and not selector:
        raise ValueError("Subject/profile scope requires a selector")
    if category == "teacher-preference" and scope != "profile":
        raise ValueError("Teacher preferences must remain profile-scoped")
    data = {
        "case": clean(case, "case", 120), "category": category, "scope": scope,
        "selector": clean(selector, "selector", 120).casefold() if selector else "",
        "before": clean(before, "before"), "change": clean(change, "change"),
        "evidence": clean(evidence, "evidence"), "proposal": clean(proposal, "proposal"),
    }
    ident = hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:24]
    with locked(path, writable=True) as (stream, events):
        items = fold(events)
        if ident in items:
            return {"id": ident, "state": items[ident]["state"], "duplicate": True}
        event = {"id": ident, "state": "OBSERVED", "timestamp": now(), **data}
        append(stream, event)
    return {"id": ident, "state": "OBSERVED", "duplicate": False}

def transition(path, ident, state, evidence):
    evidence = clean(evidence, "evidence/approval")
    with locked(path, writable=True) as (stream, events):
        items = fold(events)
        if ident not in items:
            raise ValueError(f"Unknown observation: {ident}")
        old = items[ident]["state"]
        if state not in NEXT[old]:
            raise ValueError(f"Cannot transition from {old} to {state}")
        key = "approval" if state == "PROMOTED" else "evidence"
        append(stream, {"id": ident, "state": state, "timestamp": now(), key: evidence})
    return {"id": ident, "state": state}

def read_items(path):
    with locked(path) as (_, events):
        return list(fold(events).values())

def rules(path, subject="", profile=""):
    chosen = []
    for item in read_items(path):
        if item["state"] != "PROMOTED":
            continue
        allowed = item["scope"] == "global" or (
            item["scope"] == "subject" and item["selector"] == subject.strip().casefold()
        ) or (
            item["scope"] == "profile" and item["selector"] == profile.strip().casefold()
        )
        if allowed:
            chosen.append({k: item[k] for k in ("id", "category", "scope", "selector", "proposal")})
    return chosen

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ledger", type=Path, default=DEFAULT, help="Local private ledger; option precedes subcommand")
    sub = parser.add_subparsers(dest="command", required=True)
    recorder = sub.add_parser("record")
    for field in ("case", "before", "change", "evidence", "proposal"):
        recorder.add_argument("--"+field, required=True)
    recorder.add_argument("--category", choices=CATEGORIES, required=True)
    recorder.add_argument("--scope", choices=SCOPES, required=True)
    recorder.add_argument("--selector", default="")
    for name in ("verify", "reject", "retire", "promote"):
        cmd = sub.add_parser(name)
        cmd.add_argument("id")
        cmd.add_argument("--approval" if name == "promote" else "--evidence", required=True)
    query = sub.add_parser("rules")
    query.add_argument("--subject", default="")
    query.add_argument("--profile", default="")
    lister = sub.add_parser("list")
    lister.add_argument("--state", choices=tuple(NEXT))
    args = parser.parse_args()
    path = args.ledger.expanduser()
    try:
        if args.command == "record":
            res = record(path, **{k: getattr(args,k) for k in (
                "case","category","scope","selector","before","change","evidence","proposal")})
        elif args.command in ("verify", "reject", "retire", "promote"):
            state = {"verify":"VERIFIED","reject":"REJECTED","retire":"RETIRED","promote":"PROMOTED"}[args.command]
            res = transition(path, args.id, state, getattr(args,"approval" if state=="PROMOTED" else "evidence"))
        elif args.command == "rules":
            res = rules(path, args.subject, args.profile)
        else:
            res = [item for item in read_items(path) if not args.state or item["state"] == args.state]
        print(json.dumps(res, ensure_ascii=False, indent=2))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"Learning ledger failed: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
