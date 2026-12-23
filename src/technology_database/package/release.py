"""Package a build's outputs as a release.

    techdb release [--minimal] [--allow-dirty] [--out DIR]

Writes data/release/technology-database_v<version>.zip, holding every file in
data/processed/ (not the extraction cache, techdb-extract.pkl) and build-info.json,
and beside it the zip's sha256 in a .sha256 file. A model reads the release by
unzipping it into a folder; CIMS's adapter does this in its fetch stage.

--minimal is the phase-3 release: the outputs as the build writes them. The data
package (schema, vocabularies, rename logs) comes later (repo-split plan section 2).
The command refuses a working tree with uncommitted changes, so every release
names a commit; --allow-dirty is for trying it out.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version

from ..paths import OUTPUT, RAW, RELEASE, ROOT

SKIP = {"techdb-extract.pkl"}


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def build_info() -> dict:
    try:
        v = version("technology-database")
    except PackageNotFoundError:
        v = "unknown"
    stamp = OUTPUT / "hierarchy-stamp.csv"
    manifest = RAW / "source-details_files.csv"
    return {
        "name": "technology-database",
        "version": v,
        "git-commit": _git("rev-parse", "HEAD"),
        "git-dirty": bool(_git("status", "--porcelain", "--untracked-files=no")),
        "deposit-version": "local authoring copy (no FRDR deposit yet)",
        "deposit-manifest-sha256": _sha256(manifest) if manifest.exists() else "",
        "hierarchy-stamp-sha256": _sha256(stamp) if stamp.exists() else "",
        "built": datetime.fromtimestamp((OUTPUT / "archetype-parameter.csv").stat().st_mtime, timezone.utc)
                 .isoformat(timespec="seconds"),
        "released": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "python": sys.version.split()[0],
        "money": "2025 CAD",
        "energy": "GJ, HHV, gross input",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="techdb release", description=__doc__.splitlines()[0])
    parser.add_argument("--minimal", action="store_true", help="the outputs as the build writes them (phase 3)")
    parser.add_argument("--allow-dirty", action="store_true", help="release from a working tree with changes")
    parser.add_argument("--out", default=str(RELEASE), help=f"folder for the zip (default {RELEASE})")
    args = parser.parse_args(argv)
    if not args.minimal:
        parser.error("only --minimal exists so far; the data package comes with phase 4")
    if not (OUTPUT / "archetype-parameter.csv").exists():
        parser.error(f"no build in {OUTPUT}: run techdb build first")

    info = build_info()
    if info["git-dirty"] and not args.allow_dirty:
        print("the working tree has uncommitted changes: commit them, rebuild, then release "
              "(or pass --allow-dirty to try it out)")
        return 1
    from pathlib import Path
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    zpath = out / f"technology-database_v{info['version']}.zip"
    files = sorted(p for p in OUTPUT.rglob("*") if p.is_file() and p.name not in SKIP and not p.name.startswith("~$"))
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(OUTPUT).as_posix())
        z.writestr("build-info.json", json.dumps(info, indent=1) + "\n")
    digest = _sha256(zpath)
    (out / (zpath.name + ".sha256")).write_text(f"{digest}  {zpath.name}\n", encoding="utf-8", newline="\n")
    print(f"{zpath} ({len(files)} files + build-info.json)\nsha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
