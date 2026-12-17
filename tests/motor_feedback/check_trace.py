"""Compare a recorded PLC trace with the motor feedback acceptance cases."""

import argparse
import csv
import sys
from pathlib import Path

REFERENCE = Path(__file__).with_name("expected.csv")
KEY = ("case", "time_ms", "motor")
INPUTS = ("run_command", "run_feedback", "timeout_ms")


def read_rows(path, state_field):
    """Require a complete, unambiguous record for each motor and sample."""
    rows = {}
    columns = (*KEY, *INPUTS, state_field)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if not reader.fieldnames or sorted(reader.fieldnames) != sorted(columns):
            raise ValueError(f"{path.name} needs these columns: {', '.join(columns)}")
        for row in reader:
            if None in row or any(not (row[k] or "").strip() for k in columns):
                raise ValueError(f"{path.name} line {reader.line_num} has missing or extra data")
            key = tuple(row[k].strip() for k in KEY)
            if key in rows:
                raise ValueError(f"Duplicate sample: {' / '.join(key)}")
            rows[key] = tuple(row[k].strip() for k in (*INPUTS, state_field))
    if not rows:
        raise ValueError(f"{path.name} contains no samples")
    return rows


def differences(expected, actual):
    """Check the test inputs as well as the reported state, regardless of row order."""
    for key, wanted in expected.items():
        case, time_ms, motor = key
        location = f"{case} at {time_ms} ms, motor {motor}"
        if key not in actual:
            yield f"{location}: missing sample"
            continue
        for field, target, seen in zip((*INPUTS, "state"), wanted, actual[key]):
            if target != seen:
                yield f"{location}: {field} expected {target}, observed {seen}"
    for key in actual.keys() - expected.keys():
        yield f"Unexpected sample: {' / '.join(key)}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="CSV containing actual_state for each sample")
    args = parser.parse_args()
    try:
        expected = read_rows(REFERENCE, "expected_state")
        actual = read_rows(args.trace, "actual_state")
    except (OSError, ValueError, csv.Error) as exc:
        print(exc, file=sys.stderr)
        return 2

    issues = list(differences(expected, actual))
    if issues:
        for message in issues[:10]:
            print(message, file=sys.stderr)
        print(f"{len(issues)} differences found", file=sys.stderr)
        return 1

    cases = len({key[0] for key in expected})
    print(f"{cases} cases matched across {len(expected)} samples")
    return 0


if __name__ == "__main__":
    sys.exit(main())
