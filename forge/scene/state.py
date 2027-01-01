#!/usr/bin/env python3
"""Resumable Mode B scene-level state and generation-queue manager."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

VALID_STEP_STATUSES = ("pending", "in_progress", "done", "skipped", "failed")
VALID_GATE_STATUSES = ("PASS", "FAIL", "PENDING", "NEEDS REVIEW", "UNKNOWN")


def load_scene_state(state_path: Path) -> dict:
    return json.loads(state_path.read_text(encoding="utf-8"))


def save_scene_state(state_path: Path, state: dict) -> None:
    state["updatedAt"] = datetime.now(timezone.utc).isoformat()
    tmp = state_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, indent=2), encoding="utf-8")
    tmp.replace(state_path)


def next_scene_step(state: dict) -> dict | None:
    for step in state.get("steps", []):
        if step.get("status") in ("pending", "in_progress", "failed"):
            return step
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage Mode B scene-state.json")
    sub = parser.add_subparsers(dest="cmd", required=True)

    st = sub.add_parser("status")
    st.add_argument("--state", type=Path, required=True)
    st.add_argument("--json", action="store_true")

    mk = sub.add_parser("mark")
    mk.add_argument("step_id")
    mk.add_argument("--state", type=Path, required=True)
    mk.add_argument("--status", choices=VALID_STEP_STATUSES, default="done")
    mk.add_argument("--evidence", action="append", default=[])
    mk.add_argument("--reason", default="")

    gt = sub.add_parser("gate")
    gt.add_argument("gate_name")
    gt.add_argument("gate_status", choices=VALID_GATE_STATUSES)
    gt.add_argument("--state", type=Path, required=True)

    q = sub.add_parser("queue-set")
    q.add_argument("kind", choices=("architecture", "objects"))
    q.add_argument("item_id")
    q.add_argument("item_status", choices=("pending", "in_progress", "validated", "failed"))
    q.add_argument("--state", type=Path, required=True)

    args = parser.parse_args(argv)
    if not args.state.is_file():
        print(f"ERROR: state file not found: {args.state}", file=sys.stderr)
        return 1
    state = load_scene_state(args.state)

    if args.cmd == "status":
        nxt = next_scene_step(state)
        if args.json:
            print(json.dumps({"roomId": state.get("roomId"), "nextStep": nxt, "gateStatus": state.get("gateStatus"), "queues": state.get("queues")}, indent=2))
        else:
            print(f"SCENE room={state.get('roomId')} next={nxt['id'] if nxt else 'complete'}")
            for s in state.get("steps", []):
                print(f"  [{s['status']}] {s['id']}: {s['title']}")
        return 0

    if args.cmd == "mark":
        found = False
        for step in state.get("steps", []):
            if step["id"] == args.step_id:
                step["status"] = args.status
                if args.evidence:
                    step["evidence"] = list(dict.fromkeys([*step.get("evidence", []), *args.evidence]))
                if args.reason:
                    step["reason"] = args.reason
                found = True
                break
        if not found:
            print(f"ERROR: unknown step id {args.step_id!r}", file=sys.stderr)
            return 1
        save_scene_state(args.state, state)
        nxt = next_scene_step(state)
        print(f"MARKED {args.step_id}={args.status} next={nxt['id'] if nxt else 'complete'}")
        return 0

    if args.cmd == "gate":
        gates = state.setdefault("gateStatus", {})
        if args.gate_name not in gates:
            print(f"ERROR: unknown gate {args.gate_name!r}", file=sys.stderr)
            return 1
        gates[args.gate_name] = args.gate_status
        save_scene_state(args.state, state)
        print(f"GATE {args.gate_name}={args.gate_status}")
        return 0

    if args.cmd == "queue-set":
        queue = state.setdefault("queues", {}).setdefault(args.kind, [])
        for row in queue:
            if row.get("id") == args.item_id:
                row["status"] = args.item_status
                break
        else:
            queue.append({"id": args.item_id, "status": args.item_status})
        save_scene_state(args.state, state)
        print(f"QUEUE {args.kind}/{args.item_id}={args.item_status}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
