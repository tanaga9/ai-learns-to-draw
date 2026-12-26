"""Inspect a project or record one decision. No external requests."""
import argparse
import json
import sys

from .models import Decision, Impact, Project, RecordRequest, Status
from .state import STAGES, StateError, gate, parse, plan, record, status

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
    check = actions.add_parser("gate", help="Require current user approval before production")
    check.add_argument("root")
    check.add_argument("stage", choices=STAGES)
    preview = actions.add_parser("plan", help="Preview a change to one input")
    write = actions.add_parser("record", help="Read one decision request from stdin")
    find = actions.add_parser("references", help="Find references for a goal and intended use")
    find.add_argument("root")
    find.add_argument("goal")
    find.add_argument("use")
    find.add_argument("--destination", choices=("local", "public"), required=True)
    for tag in ("subject", "angle", "feature"):
        find.add_argument("--" + tag, action="append", default=[])
    find.add_argument("--limit", type=int, default=6)
    find.add_argument("--sheet", action="store_true")
    inspect_cmd = actions.add_parser("inspect", help="Render local review views")
    inspect_cmd.add_argument("root")
    inspect_cmd.add_argument("artifact")
    inspect_cmd.add_argument("revision", type=int)
    inspect_cmd.add_argument("--against", nargs=2, metavar=("ARTIFACT", "REVISION"))
    region = inspect_cmd.add_mutually_exclusive_group()
    region.add_argument("--bounds", nargs=4, type=int, metavar=("X", "Y", "WIDTH", "HEIGHT"))
    region.add_argument("--element")
    inspect_cmd.add_argument("--scale", type=int, default=2)
    inspect_cmd.add_argument("--context", type=int, default=24)
    for flag in ("mirror", "grayscale", "redline"):
        inspect_cmd.add_argument("--" + flag, action="store_true")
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
    if args.command == "gate":
        return gate(args.root, args.stage)
    if args.command == "plan":
        return plan(args.root, args.artifact, args.revision)
    if args.command == "references":
        from library.reference_board import references

        return references(args.root, args.goal, args.use, args.destination,
                          subject=args.subject, angle=args.angle, feature=args.feature,
                          limit=args.limit, sheet=args.sheet)
    if args.command == "inspect":
        from library.visual_review import inspect

        against = None
        if args.against:
            key, revision = args.against
            try:
                against = key, int(revision)
            except ValueError:
                parser.error("--against requires an integer revision")
        return inspect(args.root, args.artifact, args.revision, against=against,
                       bounds=args.bounds, element=args.element, scale=args.scale,
                       context=args.context, mirror=args.mirror, grayscale=args.grayscale,
                       redline=args.redline)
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
