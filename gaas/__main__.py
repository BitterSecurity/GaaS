"""Run with python -m gaas; all operations are local and simulation-only."""

import argparse
import json
import sys

from . import approve, make_plan, replay, simulate


def read_json(path):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid_constant(value):
        raise ValueError(f"invalid JSON constant: {value}")

    with open(path, encoding="utf-8") as source:
        return json.load(source, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def main():
    parser = argparse.ArgumentParser(description="Offline community-energy simulation")
    commands = parser.add_subparsers(dest="command", required=True)
    plan_parser = commands.add_parser("plan", help="build a deterministic plan")
    plan_parser.add_argument("scenario")
    approval_parser = commands.add_parser("approve", help="record consent for one exact plan")
    approval_parser.add_argument("plan")
    approval_parser.add_argument("--by", required=True, dest="approver")
    approval_parser.add_argument("--consent", required=True, help="exact consent statement")
    simulation_parser = commands.add_parser("simulate", help="simulate an approved plan")
    simulation_parser.add_argument("plan")
    simulation_parser.add_argument("approval")
    replay_parser = commands.add_parser("replay", help="recompute and verify evidence")
    replay_parser.add_argument("evidence")
    args = parser.parse_args()
    try:
        if args.command == "plan":
            result = make_plan(read_json(args.scenario))
        elif args.command == "approve":
            result = approve(read_json(args.plan), args.approver, args.consent)
        elif args.command == "simulate":
            result = simulate(read_json(args.plan), read_json(args.approval))
        else:
            result = replay(read_json(args.evidence))
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False))
    except (ValueError, OSError, RecursionError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
