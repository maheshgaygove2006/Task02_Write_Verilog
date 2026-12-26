"""Check an input CSV against the specification. Missing or invalid values are rejected, never replaced."""
import csv, sys

FIELDS = ["case_id", "reset", "enable", "input_a", "input_b", "expected_output"]

def check(path):
    errors, rows = [], []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            return [], [f"header mismatch: {reader.fieldnames}"]
        for line, row in enumerate(reader, start=2):
            bad = [f"line {line} {row['case_id']}: {k} is {'missing' if not row[k] else 'not 0/1: ' + row[k]}"
                   for k in FIELDS[1:] if row[k] not in ("0", "1")]
            if bad:
                errors += bad
                continue
            r, e, a, b, x = (int(row[k]) for k in FIELDS[1:])
            y = int((not r) and e and a and b)
            if y != x:
                errors.append(f"line {line} {row['case_id']}: expected_output={x}, specification gives {y}")
            rows.append([row["case_id"], r, e, a, b, y])
    if not rows and not errors:
        errors.append("no data rows")
    return rows, errors

if __name__ == "__main__":
    rows, errors = check(sys.argv[1])
    if errors:
        print("REJECTED"); print("\n".join(errors)); sys.exit(1)
    if len({tuple(r[1:5]) for r in rows}) != 16:
        print("REJECTED\nnot all 16 input combinations are covered"); sys.exit(1)
    print(f"ACCEPTED rows={len(rows)} combinations=16 mismatches=0")
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["case_id", "reset", "enable", "input_a", "input_b", "y_after_clock_edge"])
            w.writerows(rows)
