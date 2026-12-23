# technology_database

The build of the industrial technology database: archetypes of the technologies that can
serve each industrial end use in CIMS, summarised from published sources. The rules are in
[docs/design.md](docs/design.md), the build and how to add a source in
[docs/pipeline.md](docs/pipeline.md), and every decision in [docs/decisions.md](docs/decisions.md).

This repository (brad-griffin/technology-database) is the package's home: change the code and
the records here. CIMS reads the released outputs through its own adapter.

```
techdb build              # everything; fails on any broken rule
techdb build --check      # the checks only
techdb check-manifest     # the source manifest against the disk and the database
techdb check-names        # names in the extraction layer against the naming rule
```

`python -m technology_database.build` works too. The data folders come from
[`paths.py`](paths.py), found from the package's own location, so the working directory does
not matter; `TECHDB_DATA_ROOT` and `TECHDB_EXTRACTED` override them.

| Folder (from the repo root) | Edited by | Contents |
| - | - | - |
| `data/extracted/` | extraction | Layer 1, the FRDR deposit: the source manifest (`source-details_*.csv`), the background register and `background-no-data-extracted/`, the currency downloads, and every extraction CSV in publisher folders, with the scripts that made them. Not in git: authored here, versioned on FRDR. |
| `data/config/` | hand | The records: `archetype.csv`, `archetype-service.csv`, `source-example.csv`, `family.csv`, `hierarchy-annotation.csv`, the service hierarchy (`service-hierarchy.csv`), `fill/`, `reference/` and `vocabulary/`. |
| `data/processed/` | the build | The example and archetype tables, the reviews, `unfilled/`, `vocabulary.md` and the workbook. Not in git. Never edit these: the build rewrites them. [docs/outputs.md](docs/outputs.md) says what each file is for. |
| `primary-sources/` | hand | The source documents, in the same publisher folders as the extractions. Local only; the build and the checks work without it. |

| Code | What it is |
| - | - |
| `build.py`, `pipeline/` | The build, stage by stage (docs/pipeline.md). |
| `extraction/check_manifest.py` | The source manifest against the disk and the database. |
| `extraction/check_names.py` | The names in the extraction layer against the naming rule. |
| `extraction/register_source.py` | Registers one extracted source in the manifest and the records. |
| `extraction/input_template.py` | A marimo app for entering a source's values in the extraction format. |
| `paths.py` | Where the extractions, documents, records, and outputs are. |
| `cli.py` | The `techdb` command. |

The scripts written for single sources (workbooks, bulk downloads, PDF tables) are not in the
package: each sits beside its CSVs in `data/extracted/<publisher>/`, so it
goes to FRDR with them, and reads its document from the same folder under `primary-sources/`.

To change what an example is an example of, edit its row in
`data/config/source-example.csv`. For everything else, see the *How to*
section of the pipeline doc.
