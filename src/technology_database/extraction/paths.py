"""Where the technology database's files are, for the extraction scripts.

The folders come from technology_database/paths.py:

    RAW       data/extracted/: the extractions and the manifest (FRDR)
    PRIMARY   primary-sources/: the source documents (local only; may be absent)
    RECORDS   data/config/: the hand-edited records
    OUTPUT    data/processed/: what the build writes

The scripts written for single sources sit beside their extractions (and so in the
FRDR deposit); each reads its document from the same folder under PRIMARY.
"""
from __future__ import annotations

from ..paths import DATA, OUTPUT, PRIMARY, RAW, RECORDS, ROOT  # noqa: F401
