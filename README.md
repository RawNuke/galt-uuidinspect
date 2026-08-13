# uuidinspect

<!--
Author: RawNuke
Copyright (c) 2026 RawNuke. All rights reserved.
-->

Decode one UUID into its version, variant, and embedded time.
The tool uses the standard library only. It needs no third-party package.

## How to run

Run the tool from this folder.

```sh
python3 -m uuidinspect f81d4fae-7dec-11d0-a765-00a0c91e6bf6
```

If you omit the UUID, or pass `-`, the tool reads one UUID from standard input.
The tool inspects one UUID per run.

## Accepted input forms

The tool accepts these forms. Matching is case-insensitive.

- The hyphenated form `8-4-4-4-12`.
- The plain form with 32 hex digits and no hyphens.
- Either form wrapped in braces, for example `{...}`.
- Either form with the prefix `urn:uuid:`.

Any other text is not a valid UUID.

## Reported fields

- `input` the UUID as you gave it.
- `canonical` the lowercase hyphenated `8-4-4-4-12` form.
- `hex` the 32 lowercase hex digits.
- `version` the integer value of the 13th hex digit.
- `version_name` `nil`, `max`, a named version, or `unknown`.
- `variant` `NCS`, `RFC`, `Microsoft`, or `reserved`.
- `timestamp` the ISO 8601 UTC creation time. It appears for version 1 and version 7 only.
- `clock_seq` the clock sequence integer. It appears for version 1 only.
- `node` the 12 hex digits of the node. It appears for version 1 only.
- `unix_ms` the Unix milliseconds integer. It appears for version 7 only.

The text output prints each field on its own line.
The JSON output (`--format json`) prints one object with stable key order.

## Version meanings

- 1 `time-based (v1)`
- 2 `dce-security (v2)`
- 3 `name-based-md5 (v3)`
- 4 `random (v4)`
- 5 `name-based-sha1 (v5)`
- 6 `reordered-time (v6)`
- 7 `unix-time (v7)`
- 8 `custom (v8)`

Version 6 is identified as reordered-time.
The tool does not decode the version 6 timestamp.
The all-zero UUID is `nil`. The all-F UUID is `max`.

## Example output

```sh
$ python3 -m uuidinspect f81d4fae-7dec-11d0-a765-00a0c91e6bf6
input: f81d4fae-7dec-11d0-a765-00a0c91e6bf6
canonical: f81d4fae-7dec-11d0-a765-00a0c91e6bf6
hex: f81d4fae7dec11d0a76500a0c91e6bf6
version: 1
version_name: time-based (v1)
variant: RFC
timestamp: 1997-02-03T17:43:12.216875+00:00
clock_seq: 10085
node: 00a0c91e6bf6
```

## Options

- `--expect-version N` assert that the version equals `N`. `N` is an integer from 0 to 15.
- `--format {text,json}` choose the output format. The default is `text`.
- `-h`, `--help` print usage and exit 0.

## Exit codes

- `0` the input is a valid UUID. It matches `--expect-version` when given.
- `1` the input is not a valid UUID, or its version does not match `--expect-version`.
- `2` usage error, or no UUID given.

Results go to standard output. Errors go to standard error.

## Limits

- The tool decodes the timestamp for version 1 and version 7 only.
- The tool reads the bits as they are.
  It does not verify a name-based UUID against a namespace and a name.
- The tool never writes or transforms a UUID beyond printing the canonical form.
- The tool needs no network access and uses no file output.

## Tests

Run the test suite with `python3 -m pytest`.
Every acceptance test in the brief is a real test in `tests/test_uuidinspect.py`.

## License

MIT License. Copyright (c) 2026 RawNuke. All rights reserved.
See the `LICENSE` file.
