"""Taktical Vision – Genesis I: lokaler Programmeinstieg."""
import argparse
import json
from pathlib import Path
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(description="Taktical Vision – Genesis I")
    parser.add_argument("--database", default="data/vision_eda.db")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("status")
    process = commands.add_parser("process")
    process.add_argument("value")
    process.add_argument("--codec", action="append", required=True)
    process.add_argument("--json", action="store_true", dest="json_input")
    process.add_argument("--chain", action="store_true")
    process.add_argument("--store-details", action="store_true")
    args = parser.parse_args(argv)
    try:
        value = None
        if args.command == "process":
            value = json.loads(args.value) if args.json_input else args.value
        if args.database != ":memory:":
            Path(args.database).parent.mkdir(parents=True, exist_ok=True)
        from core.vision_system import VisionSystem
        with VisionSystem(args.database) as vision:
            if args.command == "process":
                result = vision.process(value, args.codec, source="standalone",
                                        chain=args.chain, store_details=args.store_details)
                code = 0 if result["completed"] else 1
            else:
                result = vision.status()
                code = 0
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return code
    except (ValueError, TypeError, RuntimeError, OSError, ImportError) as exc:
        print(f"Vision: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
