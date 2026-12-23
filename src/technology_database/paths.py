"""Where the technology database's files are.

The repository root is found from this file's location (src/technology_database/),
so every command works from any folder:

    ROOT      the repository root
    DATA      data/ (TECHDB_DATA_ROOT overrides)
    RAW       data/extracted/: the extractions, their scripts, and the manifest; the
              FRDR deposit, git-ignored (TECHDB_EXTRACTED overrides, for a deposit
              fetched elsewhere)
    RECORDS   data/config/: the hand-edited records
    OUTPUT    data/processed/: what the build writes, git-ignored
    RELEASE   data/release/: packaged releases, git-ignored
    PRIMARY   primary-sources/: the source documents (local only; may be absent)
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get("TECHDB_DATA_ROOT", ROOT / "data"))
RAW = Path(os.environ.get("TECHDB_EXTRACTED", DATA / "extracted"))
RECORDS = DATA / "config"
OUTPUT = DATA / "processed"
RELEASE = DATA / "release"
PRIMARY = ROOT / "primary-sources"
