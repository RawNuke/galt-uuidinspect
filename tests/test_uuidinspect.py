"""Tests for uuidinspect. One real test per acceptance item in the brief."""

# Author: RawNuke
# Copyright (c) 2026 RawNuke. All rights reserved.

import json
import subprocess
import sys

import pytest

from uuidinspect import InvalidUUID, inspect, parse_uuid

V1 = "f81d4fae-7dec-11d0-a765-00a0c91e6bf6"
V1_NO_HYPHEN = "f81d4fae7dec11d0a76500a0c91e6bf6"
V4 = "12345678-1234-4234-8234-123456789abc"
V7 = "00000000-03e8-7000-8000-000000000000"
NIL = "00000000-0000-0000-0000-000000000000"
MAX = "ffffffff-ffff-ffff-ffff-ffffffffffff"


def run_cli(args, stdin=None):
    """Run the CLI in a subprocess and return (returncode, stdout, stderr)."""
    proc = subprocess.run(
        [sys.executable, "-m", "uuidinspect"] + args,
        input=stdin,
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout, proc.stderr


def test_version_4_random():
    report = inspect(V4)
    assert report["version"] == 4
    assert report["version_name"] == "random (v4)"
    assert report["variant"] == "RFC"
    assert "timestamp" not in report
    assert "unix_ms" not in report
    code, _, _ = run_cli([V4])
    assert code == 0


def test_version_1_timestamp():
    report = inspect(V1)
    assert report["version"] == 1
    assert report["variant"] == "RFC"
    assert report["timestamp"] == "1997-02-03T17:43:12.216875+00:00"
    assert report["clock_seq"] == 10085
    assert report["node"] == "00a0c91e6bf6"
    code, _, _ = run_cli([V1])
    assert code == 0


def test_version_7_timestamp():
    report = inspect(V7)
    assert report["version"] == 7
    assert report["variant"] == "RFC"
    assert report["unix_ms"] == 1000
    assert report["timestamp"] == "1970-01-01T00:00:01+00:00"
    code, _, _ = run_cli([V7])
    assert code == 0


def test_nil_uuid():
    report = inspect(NIL)
    assert report["version_name"] == "nil"
    code, _, _ = run_cli([NIL])
    assert code == 0


def test_max_uuid():
    report = inspect(MAX)
    assert report["version_name"] == "max"
    code, _, _ = run_cli([MAX])
    assert code == 0


def test_no_hyphen_input():
    report = inspect(V1_NO_HYPHEN)
    assert report["canonical"] == V1


def test_braces_and_urn_prefix():
    braced = inspect("{" + V1 + "}")
    urn = inspect("urn:uuid:" + V1)
    direct = inspect(V1)
    assert braced["canonical"] == V1
    assert urn["canonical"] == V1
    assert braced["canonical"] == direct["canonical"]
    assert braced["hex"] == direct["hex"]


def test_uppercase_input():
    report = inspect(V1.upper())
    assert report["canonical"] == V1
    assert report["hex"] == V1.replace("-", "")


def test_microsoft_variant():
    report = inspect("12345678-1234-4234-c234-123456789abc")
    assert report["variant"] == "Microsoft"


def test_invalid_inputs():
    for bad in ("not-a-uuid", "0123456789abcdef0123456789abcde"):
        assert len(bad) == 31 or bad == "not-a-uuid"
        with pytest.raises(InvalidUUID):
            inspect(bad)
        code, _, stderr = run_cli([bad])
        assert code == 1
        assert "not a valid UUID" in stderr


def test_expect_version():
    code, _, _ = run_cli(["--expect-version", "4", V4])
    assert code == 0
    code, _, stderr = run_cli(["--expect-version", "4", V1])
    assert code == 1
    assert "expected version 4" in stderr


def test_json_shape_and_stdin():
    code, stdout, _ = run_cli(["--format", "json"], stdin=V4 + "\n")
    assert code == 0
    report = json.loads(stdout)
    assert isinstance(report, dict)
    for key in ("input", "canonical", "hex", "version", "version_name", "variant"):
        assert key in report


def test_dash_reads_stdin():
    code, stdout, _ = run_cli(["-"], stdin=V1 + "\n")
    assert code == 0
    assert "canonical: " + V1 in stdout


def test_no_uuid_given():
    code, _, stderr = run_cli([], stdin="")
    assert code == 2
    assert "no UUID given" in stderr


def test_help_exits_zero_and_lists_fields():
    code, stdout, _ = run_cli(["--help"])
    assert code == 0
    for name in ("timestamp", "clock_seq", "node", "unix_ms", "version_name"):
        assert name in stdout
    assert "exit codes" in stdout
    code, stdout, _ = run_cli(["-h"])
    assert code == 0


def test_version_6_has_no_timestamp():
    report = inspect("1ec9414c-232a-6b00-b3c8-9f6bdeced846")
    assert report["version"] == 6
    assert report["version_name"] == "reordered-time (v6)"
    assert "timestamp" not in report
