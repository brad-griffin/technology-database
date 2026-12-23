"""Snapshot a technology database build, or compare two snapshots.

A snapshot records, for every file in a build's output folder, its size, its
sha256, and (for CSV files) its row count. The workbook's own bytes change on
every save (zip timestamps), so it is fingerprinted by its cell values instead,
sheet by sheet, when openpyxl is installed.

Usage:
    python tools/snapshot_outputs.py OUTPUT_DIR --label baseline_b1854d7c
        writes tests/snapshot/baseline_b1854d7c.json
    python tools/snapshot_outputs.py OUTPUT_DIR --out some/path.json --extra build-log.txt
    python tools/snapshot_outputs.py --compare A.json B.json
        lists files added, removed, and changed; exits 1 if anything differs

Standard library only, apart from the optional openpyxl.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKIP_SUFFIXES = {".pkl"}  # the extraction cache is not an output
SKIP_PREFIXES = ("~$",)  # Excel lock files

csv.field_size_limit(sys.maxsize if sys.maxsize < 2**31 else 2**31 - 1)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def csv_rows(path: Path) -> int:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return max(sum(1 for _ in csv.reader(f)) - 1, 0)


def workbook_fingerprint(path: Path) -> dict | None:
    try:
        import openpyxl
    except ImportError:
        return None
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheets = {}
    for ws in wb.worksheets:
        h = hashlib.sha256()
        rows = 0
        for row in ws.iter_rows(values_only=True):
            rows += 1
            h.update(repr(row).encode("utf-8"))
        sheets[ws.title] = {"rows": rows, "sha256": h.hexdigest()}
    wb.close()
    return sheets


def snapshot(out_dir: Path, extras: list[Path]) -> dict:
    files = {}
    for path in sorted(p for p in out_dir.rglob("*") if p.is_file()):
        if path.suffix in SKIP_SUFFIXES or path.name.startswith(SKIP_PREFIXES):
            continue
        rel = path.relative_to(out_dir).as_posix()
        entry = {"bytes": path.stat().st_size}
        if path.suffix == ".xlsx":
            sheets = workbook_fingerprint(path)
            if sheets is None:
                entry["note"] = "openpyxl not installed: workbook not fingerprinted"
            else:
                entry["sheets"] = sheets
                entry["content-sha256"] = hashlib.sha256(
                    json.dumps(sheets, sort_keys=True).encode()
                ).hexdigest()
        else:
            entry["sha256"] = sha256_file(path)
            if path.suffix == ".csv":
                entry["rows"] = csv_rows(path)
        files[rel] = entry
    for path in extras:
        files[f"extra:{path.name}"] = {"bytes": path.stat().st_size, "sha256": sha256_file(path)}
    return {
        "output-dir": str(out_dir),
        "taken": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": files,
    }


def fingerprint(entry: dict) -> str | None:
    return entry.get("content-sha256") or entry.get("sha256")


def compare(a_path: Path, b_path: Path) -> int:
    a = json.loads(a_path.read_text(encoding="utf-8"))["files"]
    b = json.loads(b_path.read_text(encoding="utf-8"))["files"]
    added = sorted(set(b) - set(a))
    removed = sorted(set(a) - set(b))
    changed = []
    for name in sorted(set(a) & set(b)):
        fa, fb = fingerprint(a[name]), fingerprint(b[name])
        if fa is None or fb is None:
            if a[name].get("bytes") != b[name].get("bytes"):
                changed.append((name, "size differs (no content fingerprint)"))
            continue
        if fa != fb:
            detail = ""
            if "rows" in a[name] and "rows" in b[name]:
                detail = f"rows {a[name]['rows']} -> {b[name]['rows']}"
            if "sheets" in a[name] and "sheets" in b[name]:
                diff = [s for s in set(a[name]["sheets"]) | set(b[name]["sheets"])
                        if a[name]["sheets"].get(s) != b[name]["sheets"].get(s)]
                detail = "sheets differ: " + ", ".join(sorted(diff))
            changed.append((name, detail))
    for name in added:
        print(f"added    {name}")
    for name in removed:
        print(f"removed  {name}")
    for name, detail in changed:
        print(f"changed  {name}  {detail}".rstrip())
    same = len(set(a) & set(b)) - len(changed)
    print(f"\n{same} same, {len(changed)} changed, {len(added)} added, {len(removed)} removed")
    return 1 if (added or removed or changed) else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("output_dir", nargs="?", type=Path, help="the build's output folder")
    parser.add_argument("--label", help="snapshot name: writes tests/snapshot/<label>.json")
    parser.add_argument("--out", type=Path, help="snapshot path (instead of --label)")
    parser.add_argument("--extra", type=Path, action="append", default=[],
                        help="another file to include, e.g. build-log.txt (repeatable)")
    parser.add_argument("--compare", nargs=2, type=Path, metavar=("A", "B"),
                        help="compare two snapshot files")
    args = parser.parse_args()

    if args.compare:
        return compare(*args.compare)
    if not args.output_dir or not (args.label or args.out):
        parser.error("give OUTPUT_DIR and --label or --out, or use --compare A B")
    out = args.out or REPO / "tests" / "snapshot" / f"{args.label}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    snap = snapshot(args.output_dir.resolve(), args.extra)
    out.write_text(json.dumps(snap, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(snap['files'])} files -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
