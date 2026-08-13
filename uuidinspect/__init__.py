"""
uuidinspect: decode one UUID into its version, variant, and embedded time.

This module holds the core functions. The command line entry lives in
``__main__.py``. The package uses the standard library only.
"""

# Author: RawNuke
# Copyright (c) 2026 RawNuke. All rights reserved.

import datetime
import re

__all__ = ["parse_uuid", "inspect", "InvalidUUID"]

_VERSION_NAMES = {
    1: "time-based (v1)",
    2: "dce-security (v2)",
    3: "name-based-md5 (v3)",
    4: "random (v4)",
    5: "name-based-sha1 (v5)",
    6: "reordered-time (v6)",
    7: "unix-time (v7)",
    8: "custom (v8)",
}

_URN_PREFIX_RE = re.compile(r"^urn:uuid:", re.IGNORECASE)
_HYPHENATED_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
_PLAIN_RE = re.compile(r"^[0-9a-fA-F]{32}$")

_EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
# The v1 timestamp counts 100-nanosecond intervals since 1582-10-15.
# This offset converts those intervals to Unix time.
_UNIX_OFFSET = 0x01B21DD213814000


class InvalidUUID(ValueError):
    """Raised when the input is not a valid UUID string."""


def parse_uuid(raw):
    """Return (hexdigits, canonical) for a valid UUID string.

    Accepted forms (case-insensitive): the hyphenated form, the plain
    32-hex-digit form, either wrapped in braces, and either with a
    leading ``urn:uuid:`` prefix. Raise InvalidUUID otherwise.
    """
    text = raw.strip()
    text = _URN_PREFIX_RE.sub("", text, count=1)
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]
    if _HYPHENATED_RE.fullmatch(text):
        hexdigits = text.replace("-", "").lower()
    elif _PLAIN_RE.fullmatch(text):
        hexdigits = text.lower()
    else:
        raise InvalidUUID("not a valid UUID: %s" % raw)
    canonical = "-".join(
        [
            hexdigits[0:8],
            hexdigits[8:12],
            hexdigits[12:16],
            hexdigits[16:20],
            hexdigits[20:32],
        ]
    )
    return hexdigits, canonical


def _variant_name(byte_value):
    """Return the variant name for the 9th byte of the UUID."""
    if byte_value & 0x80 == 0:
        return "NCS"
    if byte_value & 0xC0 == 0x80:
        return "RFC"
    if byte_value & 0xE0 == 0xC0:
        return "Microsoft"
    return "reserved"


def _iso8601(dt):
    """Format a UTC datetime as an ISO 8601 string."""
    text = dt.strftime("%Y-%m-%dT%H:%M:%S")
    if dt.microsecond:
        text += ".{:06d}".format(dt.microsecond)
    return text + "+00:00"


def inspect(raw):
    """Decode one UUID string into a report dictionary.

    The report holds the fields ``input``, ``canonical``, ``hex``,
    ``version``, ``version_name``, and ``variant``. Version 1 adds
    ``timestamp``, ``clock_seq``, and ``node``. Version 7 adds
    ``unix_ms`` and ``timestamp``. Raise InvalidUUID for bad input.
    """
    hexdigits, canonical = parse_uuid(raw)
    version = int(hexdigits[12], 16)
    variant = _variant_name(int(hexdigits[16:18], 16))

    if hexdigits == "0" * 32:
        version_name = "nil"
    elif hexdigits == "f" * 32:
        version_name = "max"
    else:
        version_name = _VERSION_NAMES.get(version, "unknown")

    report = {
        "input": raw,
        "canonical": canonical,
        "hex": hexdigits,
        "version": version,
        "version_name": version_name,
        "variant": variant,
    }

    if version == 1:
        time_high = int(hexdigits[12:16], 16) & 0x0FFF
        time_mid = int(hexdigits[8:12], 16)
        time_low = int(hexdigits[0:8], 16)
        intervals = ((time_high << 48) | (time_mid << 32) | time_low) - _UNIX_OFFSET
        seconds, remainder = divmod(intervals, 10_000_000)
        micros = remainder // 10
        dt = _EPOCH + datetime.timedelta(seconds=seconds, microseconds=micros)
        clock_seq = (int(hexdigits[16:18], 16) & 0x3F) << 8 | int(hexdigits[18:20], 16)
        report["timestamp"] = _iso8601(dt)
        report["clock_seq"] = clock_seq
        report["node"] = hexdigits[20:32]
    elif version == 7:
        unix_ms = int(hexdigits[0:12], 16)
        seconds, milliseconds = divmod(unix_ms, 1000)
        dt = _EPOCH + datetime.timedelta(seconds=seconds, milliseconds=milliseconds)
        report["unix_ms"] = unix_ms
        report["timestamp"] = _iso8601(dt)

    return report
