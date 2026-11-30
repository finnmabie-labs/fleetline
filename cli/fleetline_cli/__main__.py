"""fleetline CLI for drivers' handhelds: quick ETA math offline."""

import argparse
import math
import sys

VERSION = "0.9.3"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fleetline")
    parser.add_argument("--version", action="store_true", help="print version and exit")
    sub = parser.add_subparsers(dest="cmd")
    eta = sub.add_parser("eta", help="minutes to cover a distance")
    eta.add_argument("km", type=float)
    eta.add_argument("--kmh", type=float, default=28.0)
    args = parser.parse_args(argv)

    if args.version:
        print(f"fleetline {VERSION} ({sys.platform})")
        return 0
    if args.cmd == "eta":
        print(math.ceil(args.km / args.kmh * 60))
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
