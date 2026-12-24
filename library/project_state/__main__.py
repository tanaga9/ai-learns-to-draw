"""Inspect a project or record one decision. No external requests."""
import argparse
import json
import sys

from .models import Decision, Impact, Project, RecordRequest, Status
from .state import StateError, parse, plan, record, status

SCHEMAS = {"manifest": Project, "record": RecordRequest, "decision": Decision,
           "status": Status, "plan": Impact}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise StateError("usage", "command", message)


def run():
    parser = Parser(description=__doc__)
    actions = parser.add_subparsers(dest="command", required=True)
    schema = actions.add_parser("schema", help="Print JSON Schema")
    schema.add_argument("name", choices=SCHEMAS)
    show = actions.add_parser("status", help="Inspect a goal and its evidence")
    preview = actions.add_parser("plan", help="Preview a change to one input")
    write = actions.add_parser("record", help="Read one decision request from stdin")
    for command in (show, preview, write):
        command.add_argument("root")
    show.add_argument("goal")
    preview.add_argument("artifact")
    preview.add_argument("revision", type=int)
    args = parser.parse_args()
    if args.command == "schema":
        return SCHEMAS[args.name].model_json_schema()
    if args.command == "status":
        return status(args.root, args.goal)
    if args.command == "plan":
        return plan(args.root, args.artifact, args.revision)
    return record(args.root, parse(RecordRequest, sys.stdin.buffer.read()))


def main():
    try:
        print(json.dumps(run(), ensure_ascii=False))
    except StateError as exc:
        print(json.dumps(exc.as_dict()), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
