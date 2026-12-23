"""Compare two technology database builds table by table.

Each CSV is joined on its key columns. The report lists keys added and
removed, and cells that differ: text cells that are not equal, and numeric
cells whose relative difference exceeds the tolerance. A table whose key is not
unique (or has no key listed) is compared as a set of whole rows.

Usage:
    python tools/compare_tables.py BUILD_A BUILD_B
    python tools/compare_tables.py BUILD_A BUILD_B --rel-tol 1e-6 --details diff.csv
    python tools/compare_tables.py BUILD_A BUILD_B --only archetype-parameter.csv
    python tools/compare_tables.py MODEL_A MODEL_B --value-col Value
        (CIMS model files: key on every column except Value, compare Value within tolerance)

Exits 0 when nothing differs beyond the tolerance, 1 otherwise.
Standard library only.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from collections import Counter
from pathlib import Path

csv.field_size_limit(sys.maxsize if sys.maxsize < 2**31 else 2**31 - 1)

# Key columns per table, relative to the output folder. Keep in step with the
# data package schema (repo-split plan, section 2.3) once it exists.
KEYS = {
    "archetype.csv": ["archetype"],
    "archetype-parameter.csv": ["archetype", "parameter", "target"],
    "archetype-secondary-parameter.csv": ["archetype", "parameter", "target"],
    "unfilled/archetype-parameter.csv": ["archetype", "parameter", "target"],
    "unfilled/archetype-secondary-parameter.csv": ["archetype", "parameter", "target"],
    "archetype-alternative-carrier.csv": ["archetype", "carrier", "relation"],
    "archetype-flow.csv": ["archetype", "direction", "commodity", "unit"],
    "archetype-application.csv": ["archetype", "node"],
    "archetype-service-request.csv": ["archetype", "request", "node", "at-node"],
    "archetype-service-unit.csv": ["branch", "archetype"],
    "archetype-sector-cop.csv": ["branch", "archetype"],
    "archetype-sector-size.csv": ["branch", "archetype"],
    "carbon-balance-check.csv": ["archetype"],
    "carrier-check.csv": ["archetype", "carrier"],
    "ccs-variant.csv": ["archetype", "parameter"],
    "ccs-addon-cost.csv": ["archetype", "record-id"],
    "ccs-addon-energy.csv": ["archetype", "record-id", "target"],
    "chain-validation.csv": ["chain-id", "metric", "target"],
    "cims-hierarchy.csv": ["branch"],
    "cims-hierarchy_technology.csv": ["branch", "technology"],
    "column-legend.csv": ["sheet", "column"],
    "conversion-factor-use.csv": ["factor-id"],
    "coverage.csv": ["archetype"],
    "currency-conversion.csv": ["from-currency", "to-currency"],
    "currency/currency_deflator.csv": ["Context", "Year"],
    "currency/currency_exchange.csv": ["Context", "Year"],
    "example.csv": ["example-id"],
    "example-parameter.csv": ["record-id"],
    "example-flow.csv": ["record-id"],
    "example-constraint.csv": ["record-id"],
    "fill-backtest.csv": ["rule-id", "archetype", "parameter"],
    "hierarchy-stamp.csv": ["file"],
    "levelized-check.csv": ["archetype", "example-id", "source-locator"],
    "reference-source-list.csv": ["source_id"],
    "set-aside-efficiency.csv": ["archetype", "record-id"],
    "set-aside-host-cost.csv": ["archetype", "record-id"],
    "source-list.csv": ["source-id"],
}


def read(path: Path) -> tuple[list[str], list[dict]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        return list(reader.fieldnames or []), rows


def as_number(text: str) -> float | None:
    try:
        x = float(text)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def cells_differ(a: str, b: str, rel_tol: float, abs_tol: float) -> bool:
    if a == b:
        return False
    xa, xb = as_number(a), as_number(b)
    if xa is None or xb is None:
        return True
    return not math.isclose(xa, xb, rel_tol=rel_tol, abs_tol=abs_tol)


def compare_table(name, a_path, b_path, rel_tol, abs_tol, details, show, value_cols=()):
    cols_a, rows_a = read(a_path)
    cols_b, rows_b = read(b_path)
    notes = []
    if cols_a != cols_b:
        gone = [c for c in cols_a if c not in cols_b]
        new = [c for c in cols_b if c not in cols_a]
        notes.append(f"columns: removed {gone or '-'}, added {new or '-'}"
                     + ("" if gone or new else " (order changed)"))
    common = [c for c in cols_a if c in cols_b]
    key = KEYS.get(name)
    if key is None and value_cols and any(c in cols_a for c in value_cols):
        key = [c for c in cols_a if c in cols_b and c not in value_cols]
    keyed = bool(key) and all(k in cols_a and k in cols_b for k in key)
    if keyed:
        ka = [tuple(r[k] for k in key) for r in rows_a]
        kb = [tuple(r[k] for k in key) for r in rows_b]
        keyed = len(set(ka)) == len(ka) and len(set(kb)) == len(kb)
        if not keyed:
            notes.append(f"key {key} not unique: compared as whole rows")

    if not keyed:
        ca = Counter(tuple(r.get(c, "") for c in common) for r in rows_a)
        cb = Counter(tuple(r.get(c, "") for c in common) for r in rows_b)
        only_a, only_b = sum((ca - cb).values()), sum((cb - ca).values())
        for label, extra in (("A", ca - cb), ("B", cb - ca)):
            for row in list(extra)[:show]:
                print(f"    only in {label}: {dict(zip(common, row))}")
                if details is not None:
                    details.writerow([name, "(whole row)", f"only in {label}", "|".join(row), ""])
        differs = bool(only_a or only_b or cols_a != cols_b)
        summary = f"rows only in A {only_a}, only in B {only_b}"
        if not differs:
            summary += " (same rows, different order)"
        return differs, summary, notes

    index_a = {tuple(r[k] for k in key): r for r in rows_a}
    index_b = {tuple(r[k] for k in key): r for r in rows_b}
    added = [k for k in index_b if k not in index_a]
    removed = [k for k in index_a if k not in index_b]
    cell_diffs = Counter()
    shown = 0
    for k, ra in index_a.items():
        rb = index_b.get(k)
        if rb is None:
            continue
        for c in common:
            if c in key:
                continue
            if cells_differ(ra.get(c, ""), rb.get(c, ""), rel_tol, abs_tol):
                cell_diffs[c] += 1
                if details is not None:
                    details.writerow([name, "|".join(k), c, ra.get(c, ""), rb.get(c, "")])
                if shown < show:
                    print(f"    {'|'.join(k)}  {c}: {ra.get(c, '')!r} -> {rb.get(c, '')!r}")
                    shown += 1
    for k in added:
        if details is not None:
            details.writerow([name, "|".join(k), "(row)", "", "added"])
    for k in removed:
        if details is not None:
            details.writerow([name, "|".join(k), "(row)", "removed", ""])
    total = sum(cell_diffs.values())
    by_col = ", ".join(f"{c} {n}" for c, n in cell_diffs.most_common(6))
    summary = f"keys added {len(added)}, removed {len(removed)}, cells differ {total}"
    if by_col:
        summary += f" ({by_col})"
    differs = bool(added or removed or total or cols_a != cols_b)
    return differs, summary, notes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("build_a", type=Path)
    parser.add_argument("build_b", type=Path)
    parser.add_argument("--rel-tol", type=float, default=1e-9, help="relative tolerance (default 1e-9)")
    parser.add_argument("--abs-tol", type=float, default=0.0, help="absolute tolerance (default 0)")
    parser.add_argument("--details", type=Path, help="write every differing cell to this CSV")
    parser.add_argument("--only", action="append", default=[], help="compare only this table (repeatable)")
    parser.add_argument("--show", type=int, default=5, help="differing cells to print per table (default 5)")
    parser.add_argument("--value-col", action="append", default=[],
                        help="for tables with no listed key, key on every other column (repeatable)")
    args = parser.parse_args()

    names_a = {p.relative_to(args.build_a).as_posix() for p in args.build_a.rglob("*.csv")}
    names_b = {p.relative_to(args.build_b).as_posix() for p in args.build_b.rglob("*.csv")}
    if args.only:
        names_a &= set(args.only)
        names_b &= set(args.only)

    details_file = writer = None
    if args.details:
        details_file = args.details.open("w", encoding="utf-8-sig", newline="")
        writer = csv.writer(details_file, lineterminator="\n")
        writer.writerow(["table", "key", "column", "a", "b"])

    any_diff = False
    for name in sorted(names_a - names_b):
        print(f"only in A  {name}")
        any_diff = True
    for name in sorted(names_b - names_a):
        print(f"only in B  {name}")
        any_diff = True
    same = 0
    for name in sorted(names_a & names_b):
        a_path, b_path = args.build_a / name, args.build_b / name
        if a_path.read_bytes() == b_path.read_bytes():
            same += 1
            continue
        print(f"{name}")
        differs, summary, notes = compare_table(
            name, a_path, b_path, args.rel_tol, args.abs_tol, writer, args.show, args.value_col)
        for note in notes:
            print(f"  note: {note}")
        print(f"  {summary}" + ("" if differs else "  (within tolerance)"))
        any_diff |= differs
    if details_file:
        details_file.close()
    print(f"\n{same} tables identical byte for byte; "
          f"{'differences found' if any_diff else 'no differences beyond the tolerance'}")
    return 1 if any_diff else 0


if __name__ == "__main__":
    sys.exit(main())
