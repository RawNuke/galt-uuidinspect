"""Command line entry for uuidinspect. Run with ``python3 -m uuidinspect``."""

# Author: RawNuke
# Copyright (c) 2026 RawNuke. All rights reserved.

import argparse
import json
import sys

from . import InvalidUUID, inspect

_HELP_EPILOG = """\
reported fields:
  input         the UUID as given
  canonical     lowercase hyphenated 8-4-4-4-12 form
  hex           the 32 lowercase hex digits
  version       integer value of the 13th hex digit
  version_name  nil, max, a named version, or unknown
  variant       NCS, RFC, Microsoft, or reserved
  timestamp     ISO 8601 UTC creation time (version 1 and 7 only)
  clock_seq     clock sequence integer (version 1 only)
  node          12 hex digits of the node (version 1 only)
  unix_ms       Unix milliseconds integer (version 7 only)

version meanings:
  1 time-based (v1), 2 dce-security (v2), 3 name-based-md5 (v3),
  4 random (v4), 5 name-based-sha1 (v5), 6 reordered-time (v6),
  7 unix-time (v7), 8 custom (v8). Version 6 carries no timestamp.

exit codes:
  0  the input is a valid UUID and matches --expect-version when given
  1  the input is not a valid UUID, or its version does not match
  2  usage or input error (no UUID given)
"""


def _build_parser():
    parser = argparse.ArgumentParser(
        prog="uuidinspect",
        description="Decode one UUID: version, variant, and embedded timestamp.",
        epilog=_HELP_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("uuid", nargs="?", default=None,
                        help="UUID string. If omitted or '-', read one line from stdin.")
    parser.add_argument("--expect-version", type=int, default=None, metavar="N",
                        help="assert the version equals N (integer 0 to 15)")
    parser.add_argument("--format", choices=["text", "json"], default="text",
                        help="output format (default: text)")
    return parser


def _read_stdin_uuid():
    return sys.stdin.read().strip()


def main(argv=None):
    """Run the CLI and return the exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.expect_version is not None and not (0 <= args.expect_version <= 15):
        parser.error("--expect-version must be an integer from 0 to 15")

    if args.uuid is None or args.uuid == "-":
        raw = _read_stdin_uuid()
        if not raw:
            sys.stderr.write("uuidinspect: no UUID given\n")
            return 2
    else:
        raw = args.uuid

    try:
        report = inspect(raw)
    except InvalidUUID as error:
        sys.stderr.write("uuidinspect: %s\n" % error)
        return 1

    if args.expect_version is not None and report["version"] != args.expect_version:
        sys.stderr.write(
            "uuidinspect: expected version %d but the UUID has version %d\n"
            % (args.expect_version, report["version"])
        )
        return 1

    if args.format == "json":
        sys.stdout.write(json.dumps(report, indent=2) + "\n")
    else:
        for key, value in report.items():
            sys.stdout.write("%s: %s\n" % (key, value))
    return 0


if __name__ == "__main__":
    sys.exit(main())
