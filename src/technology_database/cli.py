"""The techdb command: one entry point for the build and the extraction tools.

    techdb build [--check] [--record-keys] [--quantified-only] [--save-extract PATH] [--load-extract PATH]
    techdb check-manifest
    techdb check-names
    techdb register-source SPEC.json
    techdb release --minimal [--allow-dirty]

Each command runs the module that `python -m technology_database.<module>` runs,
with the same arguments.
"""
from __future__ import annotations

import runpy
import sys

COMMANDS = {
    "build": "technology_database.build",
    "check-manifest": "technology_database.extraction.check_manifest",
    "check-names": "technology_database.extraction.check_names",
    "register-source": "technology_database.extraction.register_source",
    "release": "technology_database.package.release",
}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        print(__doc__.strip())
        sys.exit(0 if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help") else 2)
    module = COMMANDS[sys.argv[1]]
    sys.argv = [f"techdb {sys.argv[1]}", *sys.argv[2:]]
    runpy.run_module(module, run_name="__main__", alter_sys=True)


if __name__ == "__main__":
    main()
