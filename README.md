# Industrial technology database

A database of the technologies that can provide each industrial end use, summarised
from published sources, built first for the CIMS model and meant for any model. Each
technology is an **archetype**: an option a model chooses between, such as a
fuel-fired boiler, a dry precalciner kiln or a blast furnace with top-gas recycling.
The technologies the sources describe are **examples** of those archetypes. The
database summarises what the examples say about each archetype. It does not
reproduce every source's detail.

This repository holds the build, the hand-edited records, the docs, and the review
work. The extractions are a separate FRDR deposit. CIMS (EMRG-SFU/cims) reads the
released outputs through its own adapter and tracks none of these files.

## Three layers

| Layer | What it holds | Where |
| - | - | - |
| 1. Extractions | Each source as reported, one long CSV per source, with the script that made it where a source needed one. Never edited to fit the database. | `data/extracted/`: the FRDR deposit, authored here, not in git |
| 2. Examples | One row per technology as a source presents it, and the archetype it is an example of. Its facts sit beside it, converted to the archetype's basis. | `data/config/source-example.csv` (the mapping); `data/processed/example-*.csv` (the facts) |
| 3. Archetypes | The vocabulary, the hierarchy nodes each archetype serves, and one summarised value set per archetype and parameter. | `data/config/archetype*.csv`; `data/processed/archetype-*.csv` |

The Excel workbook, `data/processed/technology-database.xlsx`, is the wide view: one
row per archetype, blank ones included, banded by family.
[`src/technology_database/docs/outputs.md`](src/technology_database/docs/outputs.md)
says what each output CSV is for.

## Setup and build

```
uv sync --extra extraction --extra dev
uv run techdb build              # everything; fails on any broken rule
uv run techdb build --check      # the checks only
uv run techdb check-manifest     # the source manifest against the disk and the database
```

The build needs the deposit in `data/extracted/`. Until it is on FRDR, it is the local
authoring copy; afterwards, fetch the pinned version. The currency tables come from
the shared [deflator-exchange](https://github.com/EMRG-SFU/deflator-exchange) package.

## Where to make changes

| Change | Where |
| - | - |
| The build, the checks, the extraction tools, the docs | `src/technology_database/` |
| Records: archetypes, the source-to-archetype mapping, fill rules, reference tables, vocabulary, hierarchy | `data/config/` |
| A new or corrected extraction, and the script that makes it | `data/extracted/<publisher>/`, then a new FRDR deposit version |
| Reviews, review packages, source intake, the archive, `cims/` | Here |

A new source:

1. Put the document in `primary-sources/`.
2. Extract it into `data/extracted/<publisher>/` with `techdb register-source` and the
   input template (`src/technology_database/extraction/input_template.py`).
3. Build and map the new examples in `data/config/source-example.csv`.
4. Deposit the new extractions on FRDR as a new version.

## Where things are

| Folder | Contents | In git |
| - | - | - |
| `src/technology_database/` | The package: the build (`build.py`, `pipeline/`), the extraction tools, `paths.py`, the `techdb` command, and the docs (`docs/`). | yes |
| `data/config/` | The hand-edited records. | yes |
| `data/extracted/` | Layer 1, the FRDR deposit: the source manifest (`source-details_*.csv`, with each source's licence), `background-register.csv` and `background-no-data-extracted/` (the documents read that held no usable figures), the currency downloads (`currency/`), the extraction vocabulary, every extraction CSV in its publisher folder, and the script that made it where a source needed one. | no (FRDR) |
| `data/processed/` | The build outputs and the workbook. | no |
| `primary-sources/` | The source documents (PDFs, workbooks, saved pages, bulk downloads) in the same publisher folders as the extractions; `to-process/` is the intake inbox. Too large for git, and not on FRDR. | no |
| `source-intake/` | The intake lists: `to-get.csv` (documents still to obtain) and `unavailable.csv` (those that cannot be had). | yes |
| `tools/`, `tests/` | The output snapshot and table-comparison tools, and the baseline snapshots. | yes |
| `reviews/` | Dated review files behind each decision; `sanity-checks/` holds each sanity-check run and the running issue list. Dated scripts there read the paths of their day. | yes |
| `review-packages/` | The scripts that build the external review packages (the packages themselves are not tracked). | scripts only |
| `cims/` | What the database work asks of CIMS or changes in it. See [cims/README.md](cims/README.md). | yes |
| `archive/` | The decision records behind the earlier design, superseded scripts and snapshots, intake records, and commit-ID maps for the history rewrites. Git holds the state before the 2026-09-23 restructure at tag `pre-archetype-restructure`. | yes |
