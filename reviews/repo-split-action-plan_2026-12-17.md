# Technology database: repo split, standard outputs, and use by other models

Action plan, written 2026-12-17 and revised 2026-12-18 to match Brad's rulings (section 6.1). Nothing in this plan is done yet. A review session wrote it without changing any code, record, or git state.

**What Brad asked for**

1. The technology database repo holds all the code that processes the extracted source data. The extractions sit in a data repository on FRDR.
2. The processed archetype files follow a standard format, so other modelling teams can build a pipeline on them without help from the CIMS team.
3. The processing is simpler and treats like things alike.
4. Models with less technology detail than CIMS (EC-PRO, E3MC, and EC-MSMR, for example) can still use the database, for example through a lifecycle cost of service.

**What the review read**

- Code: `C:\_dev\cims\industrial-hierarchy\src\CIMS\data_processing\technology_database\` (branch `industrial-hierarchy`, last commit 2026-12-15, 19,242 lines), plus the CIMS adapter modules `src/CIMS/data_processing/utils/techdb_export.py` and `techdb_steam.py`.
- Records: `data/config/technology-database/` (7 top-level files, 5 in `fill/`, 67 in `reference/`, and 7 in `vocabulary/`).
- Outputs: `data/processed/technology-database/` (build of 2026-12-15: 591 archetypes, 12,410 examples, and 12,446 rows in `archetype-parameter.csv`).
- Docs: `docs/decisions.md`, `design.md`, `outputs.md`, and `pipeline.md`; the tech_data `README.md`; and the project summaries.
- tech_data at `2dc836c` on `use-cims-package`; history at `97a29cf` (the last commit that held the build).

Short paths in this plan: `pipeline/` is the package's `pipeline/` folder, `records/` is `data/config/technology-database/`, and `output/` is `data/processed/technology-database/`. Line numbers are those of `industrial-hierarchy` at `6519ea74`.

---

## 0. Summary of recommendations

1. **The database and CIMS each stand alone.** The build, its records, and its docs move back to tech_data (this reverses plan D6 of 2026-11-20; decision B1). CIMS keeps only an adapter that reads a released data package. No technology database file stays tracked in the CIMS repo.
2. **The coupling to CIMS is thin, so the move is cheap.** The build imports CIMS in three places: `pipeline/common.py:8` and `extraction/paths.py:17` (paths), and `pipeline/currency.py:43-48` (the deflator_exchange builder). Everything else is standard-library Python.
3. **Each repo keeps its own hierarchy (B2).** The database keeps its own definitive service hierarchy, which starts as a renamed copy of today's `cims-hierarchy.csv`. The CIMS hierarchy moves to CIMS, and the CIMS adapter maps database services to CIMS nodes.
4. **The currency builder becomes a small shared package (B3)** in its own repo under the EMRG GitHub organization. CIMS and the database each install it at a pinned tag.
5. **Data lives on FRDR, not in git (B5).** Two FRDR records serve the database: the extraction deposit (extractions, `_meta` files, side tables, extraction scripts, currency downloads, the background register, and the manifest) and the versioned processed releases. The build fetches a pinned deposit version by API into a git-ignored folder. Source documents stay local and unversioned.
6. **Publish each build as a versioned data package**: the long tables that exist today, a `datapackage.json` schema, controlled vocabularies, a rename log, a build stamp, and the xlsx workbook as the only wide view (B8). A validator runs on every build.
7. **Keep CIMS conventions out of the core tables.** The main one: `archetype-parameter.csv` today carries electricity net of the machine-drive split (`pipeline/machine_drive.py:235`). The standard table carries gross electricity, with the split in its own table (B7).
8. **CIMS reads a pinned release folder** fetched from FRDR (a small pointer file in CIMS names the version, DOI, and checksum; it holds no database data), with a local-path override for development.
9. **Refactor in small steps behind a regression harness.** No test suite exists today. Build a byte-level snapshot of the outputs first; most refactors must reproduce it exactly.
10. **Add a parameterised cost-of-service tool** and five derived tables for models without technology detail: cost of service by component, route (chain) costs, cost and abatement curves by service, input coefficients, and Canadian stock weights. The tool reuses the levelized-cost code the fill already has (`pipeline/fill.py:2127-2295`).
11. **Order of work:** baseline snapshot, shared currency package, move (no behaviour change), CIMS cut-over, data package, FRDR deposit and fetch, refactors, then the derived tables.

---

## 1. Repo split

### 1.1 What crosses the line today

| Crossing | Where | What it is | Fix |
| - | - | - | - |
| CIMS paths | `pipeline/common.py:8-24`; `extraction/paths.py:17-24` | `ROOT`, `DATA`, `RAW`, `PRIMARY`, `RECORDS`, and `OUTPUT` come from `CIMS.data_processing.common.paths` (`TECHDB_EXTRACTED`, `TECHDB_RECORDS`, `TECHDB_OUTPUT`, `PRIMARY_SOURCES`) | tech_data gets its own `paths.py` (section 1.5) |
| Currency builder | `pipeline/currency.py:43-48` | Tries `CIMS...source.deflator_exchange`, then falls back to a local copy that no longer exists in CIMS | The shared currency package (section 1.4) |
| Absolute imports | `extraction/check_manifest.py:30`, `check_names.py:33`, `register_source.py:19` | `from CIMS.data_processing.technology_database.extraction.paths import ...` | Relative imports in the new package |
| Hierarchy | `pipeline/common.py:24`; `pipeline/hierarchy.py` | `records/cims-hierarchy.csv` is the only hierarchy file the build reads. CIMS has no second copy of the full hierarchy; `data/config/model-structure/hierarchy-node.csv` (98 rows) covers only the sectors already built on it | Split into two (section 1.3): the database's own `service-hierarchy.csv` in tech_data, and the CIMS hierarchy in CIMS, joined by a mapping in the CIMS adapter |
| CIMS export tables written by the build | `pipeline/sector_cop.py`, `pipeline/sector_size.py`, `pipeline/views.py` (`cims-hierarchy_technology.csv`) | Outputs that exist only for the CIMS export | Move to the CIMS adapter (section 1.2) |
| CIMS adapter reads records, not outputs | `utils/techdb_export.py:62-83` | Reads `records/archetype-service.csv`, `records/reference/process-heat-efficiency.csv`, `records/carrier-map.csv`, and `conversion-factor.csv` (through `bands.factor_value`) | Publish what it needs in the data package; `carrier-map.csv` moves to CIMS |
| CIMS pipeline runs the build | `process_source_data.py:24-26, 69-101` | `TECHDB_BUILD` is a stage of the CIMS source pipeline; `--use-existing-technology-database` skips it | Replace the stage with a fetch-and-verify step |
| tech_data scripts import CIMS | `review-packages/scripts/package_map.py`, `sector_facts.py`; `cims/comparison/build_cims_review.py`, `compare_ccs_addon.py`, `compare_cims_archetypes.py` | They take records and outputs through the CIMS package | Point them at the local package. The `cims/comparison/` scripts may keep an optional CIMS import, since comparison with CIMS inputs is their purpose |
| tech_data `pyproject.toml` | `[tool.uv.sources] CIMS = { path = "../cims/techdb-into-cims" }` | A stale path: that worktree's branch merged through PR #641 and was deleted on GitHub | Drop the CIMS dependency; add the currency package at a pinned tag |

Nothing else crosses. The build uses no pandas outside the currency builder and the marimo input template, and no CIMS model code.

### 1.2 Module-by-module assignment

"Core" is generic processing from extractions to archetype values. "Service structure" is processing that depends on the hierarchy's node structure but changes archetype values, so it must stay with the database. "Presentation" writes views and reports. "CIMS adapter" turns standard outputs into CIMS inputs.

| Module (lines) | Layer | Home | Note |
| - | - | - | - |
| `build.py` (1,096) | orchestration | tech_data | Split per section 3 (R2) |
| `pipeline/common.py` (80) | core | tech_data | Remove the CIMS import |
| `pipeline/hierarchy.py` (66), `records.py` (119) | core | tech_data | |
| `pipeline/extract.py` (1,069), `facts.py` (210), `examples.py` (50) | core | tech_data | Loader lists move to a table (R3) |
| `pipeline/whole_plant.py` (88), `assembly.py` (183), `correction.py` (174), `midden_carriers.py` (84) | core | tech_data | |
| `pipeline/checks.py` (330) | core | tech_data | |
| `pipeline/normalise.py` (1,666), `convert.py` (262), `heating.py` (216), `bridge.py` (164), `currency.py` (122) | core | tech_data | |
| `pipeline/net_sec.py` (117), `feedstock.py` (170), `gwp.py` (78), `capture_energy.py` (119), `ukerc_saving.py` (182), `roll_up.py` (99) | core | tech_data | |
| `pipeline/summarise.py` (245), `carriers.py` (559), `capture_share.py` (187), `fuel_choice.py` (405) | core | tech_data | |
| `pipeline/fill.py` (3,779) | core | tech_data | Split per R8; levelized cost becomes a shared module (section 4) |
| `pipeline/roll_in.py` (166), `carbon_balance.py` (304), `emission_reporting.py` (147), `heat_produced.py` (144), `levelized_check.py` (74), `capacity_unit.py` (92) | core | tech_data | |
| `pipeline/supplied_heat.py` (192), `capital_share.py` (61), `service_request.py` (69), `chain_validation.py` (132) | service structure | tech_data | The node-footing rules of 2026-11-05. Values depend on them |
| `pipeline/machine_drive.py` (286) | service structure | tech_data | Keeps computing the split. The core energy table shows electricity before the split; the split goes in its own table (B7) |
| `pipeline/sector_cop.py` (63) | CIMS adapter | CIMS | "Heat-pump COPs by sector for the export to CIMS". The lift fit (`reference/heat-pump-cop.csv`) stays in tech_data and is published, so any model can compute a COP for its own source temperature |
| `pipeline/sector_size.py` (60) | CIMS adapter | CIMS | "Sector sizes for the export to CIMS". Needs `reference-size.csv` and `scale-exponent.csv`, which the package publishes |
| `pipeline/views.py` (542) | presentation | tech_data | The `cims-hierarchy_technology.csv` writer becomes the generic `service-technology.csv` (section 2.3) |
| `pipeline/bands.py` (434), `placement.py` (54), `workbook.py` (449) | presentation | tech_data | |
| `pipeline/sources.py` (353), `reports.py` (260), `factor_use.py` (77) | presentation | tech_data | |
| `extraction/register_source.py`, `input_template.py`, `input-template.css`, `check_manifest.py`, `check_names.py`, `paths.py`, `.marimo.toml` | extraction tools | tech_data | |
| `docs/decisions.md`, `design.md`, `outputs.md`, `pipeline.md`, `README.md` | docs | tech_data | `design.md` section 10 ("The CIMS YAML layer") moves to a CIMS adapter doc |
| `utils/techdb_export.py` (315), `utils/techdb_steam.py` (658) | CIMS adapter | CIMS (already there) | Change their inputs to the data package |
| `process_source_data.py`, `common/paths.py` (`TECHDB_*`), `pyproject.toml` (`technology-database` extra) | CIMS pipeline | CIMS | Edit at cut-over (phase 3) |

### 1.3 Record tables

All records move to tech_data except the CIMS hierarchy and three tables that exist only for the CIMS export:

| Record | Home | Reason |
| - | - | - |
| `archetype.csv`, `archetype-service.csv`, `source-example.csv`, `family.csv`, `hierarchy-annotation.csv` | tech_data | The database itself |
| `cims-hierarchy.csv` | Splits in two (B2). tech_data keeps a renamed copy, `service-hierarchy.csv`, as the database's own definitive hierarchy. The original moves to CIMS as CIMS's definitive hierarchy (for example `data/config/model-structure/cims-hierarchy.csv`) | Each repo stands alone. The two start identical and may then differ on purpose |
| `service_cims-node.csv` (new) | CIMS | The adapter's mapping from database service to CIMS node, one-to-one at the start |
| `fill/*` (5 files), `vocabulary/*` (7 files) | tech_data | |
| `reference/*` (64 of 67 files) | tech_data | Includes `service-request.csv`, `machine-drive-share.csv`, `machine-drive-request.csv`, `supplied-heat.csv`, `capital-share.csv`, `chain-validation.csv`, `process-heat-efficiency.csv`, `reference-size.csv`, `scale-exponent.csv`, `heat-pump-cop.csv`, and `energy-price.csv` |
| `carrier-map.csv` | CIMS | Maps each carrier to a CIMS fuel node (`CIMS.CAN.{R}.Electricity`). Only `techdb_export.py` reads it |
| `reference/sector-size.csv` | CIMS | "Applies only in the export to CIMS" (its own text) |
| `reference/sector-heat-pump-source.csv` | CIMS | Waste-heat source temperature by CIMS sector steam node |

`config/model-parameter/fuel-variant.csv`, `industrial-base-year-share.csv`, and `config/model-structure/hierarchy-node.csv` are already CIMS records and stay there.

No other technology database file stays tracked in CIMS: not the records, not the extractions under `data/extracted/technology-database/`, and not the outputs or release files.

**Hierarchy (B2, ruled 2026-12-18: option 2).**

- The database keeps its own definitive service hierarchy, `records/service-hierarchy.csv`. It starts as a copy of today's `cims-hierarchy.csv` under a generic name, with the same paths, so no archetype link changes. From then on database work (new nodes for unserved services, splits such as the mining extraction split) changes this file only. This supersedes the 2026-10-02 ruling that the CIMS hierarchy is the database's definitive list.
- The service-structure rules (supplied heat, capital shares, bought intermediates, and the machine-drive split; B15) are written against the database hierarchy. Service requests name database services at both ends.
- CIMS keeps its hierarchy as its own definitive file. The CIMS adapter holds `service_cims-node.csv` (`service`, `cims-node`, `share`, `note`), one-to-one at the start. Where a CIMS node is finer than a database service, the adapter applies a share; where it is coarser, several services map to one node.
- The adapter translates both ends of every service request through the mapping, and fails on any CIMS node with no service, any service or archetype with no CIMS node (unless the mapping marks it `no-cims-node`), and any request whose either end is unmapped. That report replaces `cims/hierarchy-change-requests.md`: a hierarchy change in either repo shows up as an unmapped row.
- A CIMS hierarchy change now needs only a CIMS commit and a mapping row. A database hierarchy change needs a new release and, where CIMS uses the service, a mapping row.

### 1.4 Currency builder (B3, ruled 2026-12-18: shared package)

Standing rule: GDP deflator, deflate then exchange. The builder is `src/CIMS/data_processing/source/deflator_exchange/deflator_exchange.py` (693 lines; needs pandas and CIMS `paths`). The database calls three things: `build_deflator_table(raw_dir=)`, `build_exchange_table(raw_dir=)`, and `_write` (`pipeline/currency.py:50-56`). CIMS needs the same builder for its other data preparation.

- A new repo under the EMRG GitHub organization holds the builder as a small installable package. Names (approved 2026-12-18): repo `deflator-exchange`, import name `deflator_exchange`.
- The package takes the raw-download folder and the output folder as arguments; it knows no CIMS or database paths. It keeps the OECD forecast extension and the `raw_dir` argument (CIMS commit be3c7fc).
- Its tests include the byte-for-byte parity test of 2026-11-06: build both tables from a fixed set of raw downloads and compare them with committed fixture tables.
- CIMS and tech_data each depend on it at a pinned git tag (`deflator-exchange @ git+https://github.com/EMRG-SFU/deflator-exchange@v0.1.0`). Each FRDR deposit keeps its own raw currency downloads, so each project still rebuilds from its own deposit.
- Move it with its history: `git filter-repo --path src/CIMS/data_processing/source/deflator_exchange/` in a scratch clone of CIMS, then push to the new repo. CIMS switches to the package in its own pull request, before or with the phase 3 cut-over.
- The CEEDC package can use it later.

### 1.5 Target layout and packaging for tech_data

```
tech_data/
  pyproject.toml                    package "technology-database", import name technology_database
  README.md  CHANGELOG.md  CITATION.cff  LICENSE
  src/technology_database/
    __init__.py                     __version__
    cli.py                          the `techdb` command
    paths.py                        data roots; TECHDB_DATA_ROOT overrides
    build.py                        orchestrator only
    pipeline/                       the stages (split further in section 3)
    extraction/                     register_source, input_template, check_manifest, check_names
    package/                        schema.py, validate.py, release.py, diff.py   (section 2)
    derive/                         costing.py, cost_of_service.py, curves.py, coefficients.py, stock.py   (section 4)
    docs/                           decisions.md, design.md, outputs.md, pipeline.md, data-package.md
  schema/                           table schemas and vocabularies the validator reads
  tests/                            snapshot, unit, and parity tests
  data/
    deposit.toml                    pinned FRDR deposit: version, DOI, manifest sha256 (committed)
    extracted/                      the FRDR deposit, fetched or being authored (git-ignored)
    config/                         the hand-edited records, incl. service-hierarchy.csv
    processed/                      build outputs (git-ignored)
    release/                        packaged releases (git-ignored)
  primary-sources/  source-intake/  reviews/  review-packages/  cims/  archive/    as today
```

Notes:

- Folder names follow the CIMS phase-3 layer names (`extracted`, `config`, `processed`) without the inner `technology-database` folder, since the repo holds nothing else (B6). `data/raw_data/technology_database/` leaves git, and its history, in task 1.6, and comes back as the git-ignored `data/extracted/`.
- Python files and packages use underscores; data files use kebab-snake names. `.gitattributes` stays as it is. Build outputs stay UTF-8 with a byte-order mark and LF line ends (`common.write` already does both).
- `pyproject.toml`: `requires-python = ">=3.11"`; dependencies `deflator-exchange` (pinned git tag; brings pandas) and `openpyxl` (workbook); extras `extraction = ["pdfplumber", "marimo"]` and `dev = ["pytest", "frictionless"]`; `[project.scripts] techdb = "technology_database.cli:main"`; `[tool.setuptools.packages.find] where = ["src"]`. Remove `[tool.uv] package = false` and the CIMS source.
- `techdb` subcommands: `build` (flags as today: `--check`, `--record-keys`, `--quantified-only`, `--save-extract`, `--load-extract`), `validate`, `fetch`, `deposit-manifest`, `release`, `diff`, `cost-of-service`, `check-manifest`, `check-names`, and `register-source`. `python -m technology_database.build` keeps working.
- `paths.py`: repo root from the file's location; `TECHDB_DATA_ROOT` overrides `data/`; `TECHDB_EXTRACTED` overrides only the extractions (so a fetched deposit can sit anywhere).

### 1.6 How CIMS consumes the database (B4)

- Each release is a version of its own FRDR record (B5). CIMS commits only a small pointer, `data/config/techdb-release.toml`: the release version, its DOI, and the zip's sha256. The pointer holds no database data.
- A new CIMS stage, `CIMS.data_processing.source.technology_database.fetch`, downloads and verifies the release into the git-ignored `data/processed/technology-database/`. The adapter reads that folder and writes the release version into the calibration outputs.
- **Development override.** `TECHDB_RELEASE_DIR` (or a `local-path` key in an untracked `techdb-release.local.toml`) points the adapter at `C:\_dev\tech_data\data\processed\`, so archetype work can run end to end before a release. The adapter prints which source it used and refuses to write calibration outputs from an unreleased build unless a flag allows it.
- Day-to-day work uses the override, so CIMS never waits on a formal release.

What the CIMS adapter reads after the cut-over (all from the package): `archetype.csv`, `archetype-parameter.csv`, `archetype-request.csv` (today's `archetype-service-request.csv`), `archetype-alternative-carrier.csv`, `archetype-flow.csv`, `service.csv`, `service-technology.csv`, `archetype-service.csv`, and `reference/conversion-factor.csv`, `reference-size.csv`, `scale-exponent.csv`, and `heat-pump-cop.csv`. It reads the CIMS hierarchy, `service_cims-node.csv`, `carrier-map.csv`, `sector-size.csv`, `sector-heat-pump-source.csv`, and `fuel-variant.csv` from CIMS's own config.

### 1.7 FRDR deposit and fetch (B5)

Rule: the database rebuilds from the code repo plus the FRDR extraction deposit alone. Extractions work the same way as CIMS activity and other data:

- Source documents stay local (`primary-sources/`) and are never versioned.
- Extractions are made from them by hand, by Claude, or by a small script. The extractions, their `_meta` files, side tables, the per-source scripts, the currency downloads, the background register, and the manifest are versioned on FRDR and fetched by API. They are not tracked in git.
- The database deposit and the CIMS data are separate FRDR records. Processed releases are a third record (section 1.6).

Steps:

1. `techdb deposit-manifest` writes `deposit-manifest.csv` inside the deposit folder: one row per file with relative path, bytes, and sha256. It fails on any file the licence review marks as not depositable (the Beer Canada backgrounder is the known case: listed, not deposited).
2. Brad uploads the folder to FRDR and publishes a version. `data/deposit.toml` in tech_data (committed) records the version, DOI, and the manifest's sha256.
3. `techdb fetch [--version X]` downloads that version into `data/extracted/` (or `TECHDB_EXTRACTED`) and checks every sha256 against the manifest. If FRDR needs a login to download, `fetch` prints the steps and only verifies a folder the user downloaded. FRDR's API terms and curation time are set aside for now (2026-12-18).
4. The build prints the deposit version and manifest hash, and writes both to `build-info.json` (section 2.6). It warns when the local folder differs from the pinned deposit.
5. **Authoring.** New or corrected extractions are made in the local `data/extracted/` and built against. `techdb deposit-diff` lists files added, removed, and changed against the pinned version, which replaces reviewing them as git diffs. When a batch is ready, Brad deposits a new version and updates `deposit.toml`.
6. A test, "rebuild from the deposit", runs `fetch` into an empty folder, then `build --check`, to prove the rule. Run it on Windows at each deposit; it needs the network.

**The public repo's history holds the extractions.** `brad-griffin/technology-database` is public, and its git history tracks about 2,860 extraction files, including figures from 122 copyrighted sources. Removing them from tracking does not remove them from history, so the history gets purged (ruled 2026-12-18; task 1.6). The purge runs early, before the CIMS history merges in, so the repo stops publishing extracted figures as soon as possible and the merge lands on the rewritten history. After it, the repo tracks code, docs, records, reviews, and source-intake lists only.

**Loader lists must leave the code before the first deposit.** `pipeline/extract.py:32-618` names every extraction file in three Python lists (`TEMPLATE_FILES`, `ETSAP_BRIEFS`, and `BRIEF_SHAPE`, about 575 lines). A new deposit version would then need a code change to load a new source. Move the lists into the deposit (refactor R3) before the first deposit.

### 1.8 Moving the history

The build left tech_data in `a8aba0e` ("Move the package and records to CIMS") and entered CIMS in `e73419a5` ("bring in tech_data's package and records (97a29cf)"). Since then 37 CIMS commits on `industrial-hierarchy` touch the code or the records, several of them mixed with CIMS sector work (for example `a8701c67`, "Coal mining on the hierarchy").

Recommended method, on Windows (the VM cannot run git in the worktrees and its disk is full):

1. `git clone --no-local C:/_dev/cims/staging C:/_dev/_scratch/cims-techdb-history` and check out `industrial-hierarchy`, the baseline under B13, after the short freeze on record edits.
2. `pip install git-filter-repo`, then in the scratch clone:
   `git filter-repo --path src/CIMS/data_processing/technology_database/ --path data/technology_database/ --path data/config/technology-database/ --path-rename src/CIMS/data_processing/technology_database/:src/technology_database/ --path-rename data/technology_database/:data/config/ --path-rename data/config/technology-database/:data/config/`
   The two data paths cover the layout before and after CIMS phase 3.
3. In tech_data, on a new branch `bring-build-home`: `git remote add cims-history ../_scratch/cims-techdb-history`, `git fetch cims-history`, then `git merge --allow-unrelated-histories cims-history/<branch>`. The merge message names the CIMS commit range (`e73419a5..<tip>`).
4. Check: the tree under `src/technology_database/` and `data/config/` equals the CIMS folders byte for byte (`diff -r`), and `git log -- src/technology_database/pipeline/fill.py` lists both the CIMS-era commits and the tech_data commits from before `a8aba0e` (the path is the same on both sides of the merge). `git blame` will stop at the CIMS import commit for lines written before 2026-11-20; the older blame stays reachable at `97a29cf`. Joining the two lines of history with `git replace --graft` is possible but not worth the conflicts it creates.
5. Remove the scratch clone and the remote.

Fallback, if filter-repo gives trouble: copy the files in one commit whose message lists the 37 CIMS commits (`git log --format='%h %ad %s' -- <paths>`). Blame is lost for 2026-11-20 to the move date, but nothing else is.

In CIMS, the removal is one commit on a branch off the same tip: delete `src/CIMS/data_processing/technology_database/` (a short note in the adapter's doc points to tech_data), delete the moved records and `data/extracted/technology-database/`, move `cims-hierarchy.csv` to CIMS's own config, and add the adapter changes of phase 3. Afterwards `git ls-files | grep -i -e techdb -e technology` lists only the adapter code, its doc, `techdb-release.toml`, `service_cims-node.csv`, and the three CIMS-export tables.

---

## 2. Standard output format

### 2.1 What fits already, and what changes

| Today | Verdict | Change |
| - | - | - |
| Long tables: `archetype-parameter.csv` (one row per archetype, parameter, and target, with `central`, `low`, `high`, `p25`, `p75`, `n`, `grade`, `method`, `rule-id`, `inputs`, `sources`, and `examples`) | Fits. This is the right canonical table | Add `target-kind`; state types and keys in a schema |
| `unfilled/` copies, so every check runs with and without the fills | Fits | Keep |
| `example*.csv` trace every pooled value to source rows | Fits | Keep as the provenance layer |
| `archetype-application.csv` (archetype by node, patterns expanded) | Fits | Rename to `archetype-service.csv` and add the product override and factor columns the CIMS exporter now reads from the records |
| `hierarchy-stamp.csv`, `currency-conversion.csv`, `conversion-factor-use.csv`, `source-list.csv` (with licence) | Fits | Keep |
| UTF-8 with a byte-order mark, LF line ends | Fits | Declare `encoding: utf-8-sig` in the schema |
| `target` holds a carrier, a gas, a stream, a component (`host-plant`, `ccs-add-on`), a method (`calculated`, `calculated-incl-energy`), or `as-sourced` | Hard for an outside pipeline to read | Add `target-kind`, from a vocabulary |
| Electricity in `archetype-parameter.csv` is net of the machine-drive split (`machine_drive.py:235`); the split sits in `archetype-service-request.csv` as `electricity-equivalent` | A user who sums carriers under-counts electricity unless they know the CIMS convention | Gross electricity in the core table; the split in its own table; the CIMS adapter subtracts it (B7) |
| Grades: parameters use `sourced, identity, estimated, proxy, guess` plus the `not-applicable` marker (`fill.py:49`); `archetype-service-request.csv` also carries `judgement` (87 rows, from `service_request.py:30`) beside `guess` (576 rows); `machine_drive.py:88` knows `converted` | Two words for one grade | `judgement` becomes the only word (B9); `guess` is renamed everywhere |
| Carriers used in `archetype-parameter.csv` but absent from `vocabulary/carrier.csv`: `bioliquid`, `charcoal`, `ethanol`, `feedstock`, `fuel`, `heat`, and `process-off-gas` | The vocabulary is not closed | Complete `carrier.csv`; the validator then enforces it |
| Units are strings such as `2025_CAD/t-per-yr`, `GJ/1000-m3`, and `t/Mlm-h` (51 distinct) | Consistent but undocumented | Publish `vocabulary/unit.csv`, parsed |
| Column names: kebab-case in most tables, `source_id` in `reference-source-list.csv` and the manifest | Mixed | Outputs use kebab-case throughout; the manifest keeps its names (it is extraction-layer and in the deposit) |
| File names with `cims` in them (`cims-hierarchy.csv`, `cims-hierarchy_technology.csv`); `coverage.csv` speaks of "CIMS cells" | Reads as CIMS-only | The database's own hierarchy and generic names (`service.csv`, `service-technology.csv`); the CIMS adapter writes any CIMS-named copies it needs |
| The wide view exists only in the workbook (ruling 2026-11-06: wide CSVs dropped) | Fits (B8, 2026-12-18) | CSV files stay long; the xlsx workbook stays the only wide view |
| Contract tables and diagnostics share one folder (40 files) | Unclear what is stable | Split into `tables/`, `reference/`, `vocabulary/`, `provenance/`, and `diagnostics/` |
| No schema, no version inside the outputs, no changelog | Missing | Sections 2.6 and 2.7 |
| The CIMS exporter reads records (`archetype-service.csv`, `process-heat-efficiency.csv`) | Records are not a contract | Publish what it needs |
| List cells (`sources`, `examples`, `carriers`) use `; ` | Fine | Declare the delimiter in the schema's field descriptions |
| Numbers print at six significant digits; 327 centrals use exponent form (`1.5975e+06`) | Valid | Declare `number` type; no change |

### 2.2 Package layout

One folder per release, zipped and published as a version of the releases record on FRDR (B5):

```
technology-database_v0.3.0/
  datapackage.json        Frictionless Data Package descriptor: every table's path, fields, types, units, keys, and enums
  README.md               how to read the package; the bases (2025 CAD, HHV, gross input, per unit of product)
  CHANGELOG.md            release notes
  build-info.json         version, git commit, deposit version and manifest hash, hierarchy hash, build time, discount rate, price year
  LICENSE  CITATION.cff
  tables/                 the contract
    archetype.csv
    archetype-parameter.csv
    archetype-secondary-parameter.csv
    archetype-alternative-carrier.csv
    archetype-flow.csv
    archetype-request.csv
    archetype-service.csv
    service.csv
    service-technology.csv
    ccs-variant.csv
    unfilled/archetype-parameter.csv, unfilled/archetype-secondary-parameter.csv
  derived/                section 4
    cost-of-service.csv, route-cost-of-service.csv, service-cost-curve.csv,
    input-coefficient.csv, stock-weight.csv, service-average.csv, option-spread.csv
  vocabulary/
    parameter.csv, target-kind.csv, carrier.csv, species.csv, grade.csv, method.csv, unit.csv,
    family.csv, archetype-type.csv, commodity.csv, heat-tier.csv
  reference/
    energy-price.csv, emission-factor.csv, conversion-factor.csv, currency-conversion.csv,
    reference-size.csv, scale-exponent.csv, heat-pump-cop.csv, installation-factor.csv
  mapping/
    family_naics.csv, family_isic.csv, archetype-rename.csv, service-rename.csv
  provenance/
    example.csv, example-parameter.csv, example-flow.csv, example-constraint.csv,
    source.csv, reference-source.csv
  diagnostics/            not part of the contract; may change in any release
    coverage.csv, fill-backtest.csv, carbon-balance-check.csv, chain-validation.csv, levelized-check.csv,
    carrier-check.csv, set-aside-*.csv, ccs-addon-*.csv, conversion-factor-use.csv, mapping-review.md, citation-review.md
  technology-database.xlsx   the only wide view
```

`provenance/` is 38 MB of the package. Each FRDR release version holds two zips: the full package, and a "core" zip without `provenance/` and `diagnostics/`. The GitHub tag links to the release's DOI and carries no data.

### 2.3 Tables, keys, and types

| Table | One row per | Primary key | Foreign keys | Change from today |
| - | - | - | - | - |
| `archetype.csv` | archetype | `archetype` | `family`, `type`, `host` → `archetype` | Add `host` (from `fill/host-archetype.csv`), `status`, `year-available`, `year-unavailable`, `capacity-unit`, and `reference-size`. Keep `applies-to` out (it is `archetype-service.csv`) |
| `archetype-parameter.csv` | archetype, parameter, target | those three | `archetype`, `parameter`, `target-kind`, `unit`, `grade`, `method`; `target` → `carrier` or `species` by kind | Add `target-kind`. No column removed, so the CIMS adapter keeps working |
| `archetype-secondary-parameter.csv` | same | same | same | Same |
| `archetype-alternative-carrier.csv` | archetype, carrier, relation | those three | `archetype`, `carrier` | None |
| `archetype-flow.csv` | archetype, direction, commodity | those three | `archetype`, `commodity` | None |
| `archetype-request.csv` | archetype, request, service, at-service | those four | `archetype`, `service` | Today's `archetype-service-request.csv`; `node` becomes `service`, `at-node` becomes `at-service`; one grade vocabulary; add `request-kind` (intermediate, co2-to-capture, abatement, machine-drive, zero, negative) |
| `archetype-service.csv` | archetype, service | both | `archetype`, `service` | Today's `archetype-application.csv`, plus `product`, `product-unit`, and `factor` (resolved to a number) from the records |
| `service.csv` | service (node of the database hierarchy) | `service` | `sector`, `family` | From `records/service-hierarchy.csv` (B2; starts as today's `cims-hierarchy.csv`), plus `parent`, `sector`, `leaf` (yes or no), `label`, `service-unit`, `heat-process-tier`, and `annotation` from `hierarchy-annotation.csv` |
| `service-technology.csv` | service, archetype | both | | Today's `cims-hierarchy_technology.csv` |

`target-kind` values: `none` (blank target), `carrier`, `species`, `stream` (efficiency by output stream), `component` (`host-plant`, `ccs-add-on`), `calculation` (`calculated`, `calculated-incl-energy`), `cost-basis` (`brownfield`, `first-of-a-kind`), and `as-sourced`. The build derives it from the parameter and target with one function, and fails on a pair it cannot classify.

Field rules the schema states for every value table:

- `central`, `low`, `high`, `p25`, and `p75` are numbers; blank means none. `low` and `high` are the full range of the pooled examples or the fill's range; `p25` and `p75` appear only where the central is a pooled median of four or more examples.
- `grade` is required. `not-applicable` is a marker: the cell deliberately has no value.
- `unit` must be in `vocabulary/unit.csv`. Money is 2025 CAD; energy is GJ on HHV and gross input; every intensive value is per unit of the archetype's product (`product-unit` in `archetype.csv`) unless the unit says otherwise.
- A capture variant's values are all-in (host plus add-on), with the parts in `archetype-secondary-parameter.csv` (`host-plant`, `ccs-add-on`) and in `ccs-variant.csv`. Emissions come as `emissions-gross-fossil`, `emissions-gross-biogenic`, `emissions-captured` (with `-fossil` and `-biogenic` parts), and `emissions-net`.

### 2.4 Vocabularies

| Vocabulary | Source today | Columns to publish |
| - | - | - |
| `parameter.csv` | `records/vocabulary/parameter.csv` (49 rows) | As is, plus `allowed-target-kind`; rename `cims-parameter` to a row in `mapping/` |
| `carrier.csv` | `records/vocabulary/carrier.csv` (35 names only) | `carrier`, `label`, `class` (fossil, biogenic, electricity, heat, nuclear, renewable, other), `combustible`, `has-heating-value`, `counts-as-fuel`, `co2-factor-id`, and `price-carrier`. This table also replaces six hard-coded sets in the code (R4) |
| `species.csv` | `gwp.py`, `co2e-species.csv` | `species`, `label`, `gwp-ar5-100` |
| `grade.csv` | `fill.GRADES` | `grade`, `rank`, `definition`, `example`. The lowest grade is `judgement` (B9) |
| `method.csv` | `fill/fill-rule.csv` (81 rules) | `method`, `rule-id`, `grade`, `definition` |
| `unit.csv` | new, generated from the units the build writes | `unit`, `dimension`, `numerator`, `denominator`, `currency-year`, `note` |
| `family.csv`, `archetype-type.csv`, `commodity.csv`, `heat-tier.csv` | records | As is |

The build fails if a table uses a term its vocabulary lacks.

### 2.5 Stable identifiers

- **Archetype**: the key (`kiln_dry-precalciner`). Keys have changed in bulk several times (naming reviews of 2026-10-05 and 2026-10-09, merges, and retirements), so every release carries `mapping/archetype-rename.csv`: `release`, `old-archetype`, `new-archetype` (blank when retired), `change` (renamed, merged, split, retired, added), and `reason`. Seed it from `docs/decisions.md` and from a diff of `archetype.csv` across the tags `v0.0`, `v0.1`, and today. From then on `techdb release` refuses to package if an archetype disappeared without a row.
- **Service**: the hierarchy branch path (`<sector>.cement-and-lime.product.clinker...`). `mapping/service-rename.csv` records renames the same way (the four sector renames of 2026-11-04 are the first rows).
- **Example**: `example-id`. The standing rule (never rename an example id in `source-example.csv`) stays.
- **Record**: `record-id`, pinned by `records/reference/record-key.csv`.
- **Source**: `source-id` (`author_year_NNN`).
- **Rule**: `rule-id`.

### 2.6 Versions and release notes

- Semantic versions on the data package, the same number as the Python package: MAJOR when a contract table loses or renames a column, or an identifier scheme changes; MINOR when archetypes, services, sources, or values change; PATCH for documentation and diagnostics. Tags stay `vX.Y.Z` (`v0.0` and `v0.1` exist; `pyproject.toml` says 0.2.0).
- `build-info.json` in every build: `version`, `git-commit`, `git-dirty`, `deposit-version`, `deposit-manifest-sha256`, `hierarchy-sha256`, `built` (UTC), `python`, `reference-discount-rate`, and `price-year`.
- `techdb diff <old> <new>` writes the release notes' data section: archetypes added, removed, and renamed; services added and removed; cells whose central moved more than 5%; grade changes; and schema changes. `CHANGELOG.md` gets that summary plus a hand-written paragraph.
- `techdb release` runs build, validate, diff against the last tag, then zips. It refuses a dirty tree.

### 2.7 Validation on every build

1. `package/schema.py` holds the table definitions (fields, types, required, enums by vocabulary, primary and foreign keys) and writes `datapackage.json` from them, so the schema and the checker cannot drift.
2. `package/validate.py` (standard library only) checks every contract table against the schema at the end of each build: header equals the schema; types parse; required cells are filled; enum cells are in their vocabulary; primary keys are unique; foreign keys resolve; `low <= central <= high`; and identities hold (`emissions-net` = gross fossil + gross biogenic - captured; carriers sum to the total; annual output = capacity x capacity factor). A failure stops the build, like `checks.run` and `checks.summaries` do now.
3. In development and before a release, `frictionless validate datapackage.json` cross-checks the hand-written validator (a `dev` extra, not a build dependency).
4. The snapshot test of section 3.1 guards values.

### 2.8 Hierarchy links, expressed generically

- The package's own classification is `service` (a node of the database's own hierarchy, B2) and `family`. `archetype-service.csv` is the generic link.
- The package carries no CIMS mapping. The CIMS adapter keeps `service_cims-node.csv` in CIMS (section 1.3), the same way any other model keeps its own mapping.
- `mapping/family_naics.csv` and `mapping/family_isic.csv` come from the `naics-2017` and `isic-rev4` columns of `records/family.csv`, which are only partly filled today. Complete them, and add service-level rows where a family spans several NAICS codes (for example mining). These two files are what an outside model keys on: NAICS for E3MC and EC-PRO sectors, and ISIC for GTAP-based sectors in EC-MSMR.
- The guide for outside users documents the layout for a model's own mapping (`service` or `family`, `<model>-sector`, `share`, `note`), which that team keeps in its own repo.

---

## 3. Simplification and refactoring

### 3.1 First, a regression harness

No test folder exists for the database in either repo. Every refactor below needs a way to show that outputs did not move. Build it before anything else (phase 1):

- `tools/snapshot_outputs.py`: for each CSV in `output/`, the row count and sha256; written to `tests/snapshot/<label>.json`. `--compare A B` lists the files that differ.
- `tools/compare_tables.py`: for two builds, joins each contract table on its primary key and reports added and removed keys, text cells that differ, and numeric cells that differ by more than a relative tolerance (default 1e-9). This is the "tolerance" check below.
- The build log (the stage counts printed to the screen) is saved as `build-log.txt` and diffed too. Many rulings show up first as a changed count.
- Unit tests for the pure functions: `convert.intensive`, `convert.extensive`, `heating.kind`, `currency.factors`, `summarise.summarise` (median of three or more, else top-ranked; projections rank below current figures), `fill.crf`, and `fill._levelized`.

"Identical" below means the snapshot matches byte for byte. "Tolerance" means `compare_tables.py` shows only differences Brad has seen and accepted.

### 3.2 Findings, ranked by value against risk

| # | Finding | Where | Proposal | Value | Risk | Check |
| - | - | - | - | - | - | - |
| R1 | CIMS imports | `pipeline/common.py:8-24`; `extraction/paths.py:17-24`; `currency.py:43-48`; `check_manifest.py:30`; `check_names.py:33`; `register_source.py:19` | Own `paths.py`; the shared currency package; relative imports | High (needed for the move) | Low | Identical |
| R2 | `build.main` is one 837-line function (`build.py:69-905`). Lines 476-905 assemble workbook sheets and legend notes. Lines 348-403 recompute CO2-eq. Pipeline logic also lives below it: `tidy_ranges` (906), `carrier_parents` (943), and `emission_identity` (980-1096) | `build.py` | `build.py` keeps only the stage list and the flags. New modules: `pipeline/sheets.py` (workbook assembly), `pipeline/emissions.py` (see R6), `pipeline/outputs.py` (the `write(OUTPUT / ...)` calls and their column lists, lines 45-66 and 260-460) | High | Low | Identical |
| R3 | The list of extraction files is code: `TEMPLATE_FILES`, `ETSAP_BRIEFS`, and `BRIEF_SHAPE` (`extract.py:32-618`, about 575 lines). Record ids are numbered in load order (`extract.py:31`) | `pipeline/extract.py`; `extraction/register_source.py` (writes "the loader line") | A table in the deposit, `extraction-loader.csv` (`load-order`, `file-stem`, `source-id`, `shape`: template, brief, ukerc, bataille, ipcc, or iea-guide; `data-region`). `extract.load()` (1003-1015) reads it in `load-order`. `register_source` appends a row instead of editing Python | High (a new deposit needs no code change) | Low: order is preserved, and `record-key.csv` plus the snapshot prove the ids did not move | Identical |
| R4 | Carrier classes are hard-coded six times and disagree. `fill.py:56-57` (`FOSSIL`), `fill.py:806-810` (`NOT_FUEL`, `NON_COMBUSTIBLE`, `BIOGENIC`, `BIOGENIC_ALL`), `carbon_balance.py:35-37` (`BIOGENIC`, `NO_CARBON`), `carriers.py:60-62`, `fuel_choice.py:39-41`, and `heating.py:56-57`. Example: `carbon_balance.BIOGENIC` includes `ethanol`, `bioliquid`, and `charcoal`; `fill.BIOGENIC` does not. `NO_HV` includes `district-heat` and `hydrogen-as-feed` in `fuel_choice.py` but not in `heating.py` | Those files; `records/vocabulary/carrier.csv` | Put the attributes in `carrier.csv` (section 2.4) and load them once in `pipeline/vocab.py` | High (one treatment of each carrier; closes the vocabulary) | Medium: unifying the sets may change the biogenic CO2 or combustion CO2 on a few archetypes (those burning charcoal, bioliquid, or ethanol) | Tolerance; list every changed cell for Brad before accepting |
| R5 | Grades are ranked in seven places: `fill.py:49, 62` (`GRADES`, `worst`), `machine_drive.py:88-91` (adds `converted`), `service_request.py:30` (uses `judgement`), `emission_reporting.py:38-45`, `fuel_choice.py:73`, `convert.py:105-109` (conversion classes), and `fill.py:508` | Those files | One `pipeline/grades.py`: the order, `worst()`, and the marker. `judgement` is the only word for the lowest grade (B9) | Medium | Low, but wide: renaming `guess` to `judgement` changes about 3,100 parameter cells, the workbook, `fill-judgement.csv` references, and the review-package scripts | Identical except the renamed grade; run it as its own commit |
| R6 | Emissions are closed in five places, in an order that only the comments explain: fill rules (`m_co2e_from_species`, `fill.py:1006`; `m_fuel_emission_factor`, 320; `m_biogenic_emission_factor`, 411; `m_zero_if_no_fossil`, 813), post rules (`pm_ccs_emissions`, 1978; `pm_co2e_consistency`, 2474), `fill._emission_fixes` (3300-3541), then in `build.py`: `carbon_balance.apply_fixes` (342), `emission_identity` (351, defined 980-1096), a third CO2-eq pass (355-403), and `emission_reporting.report` (428) | `fill.py`; `build.py`; `carbon_balance.py`; `emission_reporting.py` | One stage, `pipeline/emissions.py`, run after the fill, with the order written down: (1) combustion CO2 from the carriers, (2) biogenic CO2, (3) capture on variants, (4) the recorded fixes, (5) total = combustion + process - captured, (6) CO2-eq from the gases, once, and (7) the reporting names. Steps 1 to 3 can stay fill rules if the calculated levelized cost needs none of them (it does not read emissions today) | High (clarity; one CO2-eq rule) | Medium to high: order matters | Tolerance; expect no change if the order is kept; do it as two steps (move, then merge the three CO2-eq passes) |
| R7 | `normalise.normalise` is one 935-line function (`normalise.py:314-1248`): about 20 passes over the facts, with the conversion itself in one 450-line loop body (526-978) and closures that share local state (`heat_per_power` 444, `hp_for` 472, `own_capacity` 487) | `pipeline/normalise.py` | Split into named passes held in an ordered list: classify (317-434), convert (526-978, itself split by parameter class: per-capacity, per-output, per-product, percent, extensive), source-specific (below), exclusions (1080-1160), additive rows (1185-1208), and repeats (1209-1248). Shared state moves to a small context object | High | Medium | Identical |
| R8 | UKERC-specific rules sit inside generic passes: specific emissions relabelled (`normalise.py:376-384`), scope-2 emissions screened (979-1003), and derived per-GJ rows (1056-1070); also `UKTM_ADD_ON` (`extract.py:29`), `whole_plant.py`, and `ukerc_saving.py` | Those files | A `pipeline/source_rules/` folder with one module per source family (`ukerc.py`, `midden.py`), each exposing the same hooks (`after_extract`, `before_convert`, `after_convert`). The generic passes call the hooks | Medium | Medium | Identical |
| R9 | `fill.py` is 3,779 lines with clear seams | `pipeline/fill.py` | A `pipeline/fill/` package: `identities.py` (the `m_*` methods, 209-1180), `estimators.py` (the `e_*` methods and back-test, 1182-1525), `variants.py` (host size and the capture add-on: 1552-2125), `costing.py` (2127-2295; moves to `derive/costing.py`, see section 4), `size.py` (2296-2473 and 3733-3779), `fixes.py` (3271-3732), and `engine.py` (rule loading, scope, phases, `apply`, and coverage: 2709-3270) | High | Low if done as pure moves | Identical |
| R10 | The fill's run order is implicit: `_run_rules` runs six times (`fill.py:3193, 3201, 3203, 3211, 3214, 3218`) between judgments, carrier sums, `fuel_choice.apply` (three stages: 3189, 3196, 3205), and four fix functions. `fill-rule.csv` runs "in file order, then the judgements, then the rules again" (`docs/pipeline.md`) | `fill.apply` (3179-3229) | First, document: a table of the phases in `docs/pipeline.md` and an idempotence check (run the main phase once more at the end; the build fails if a cell changes). Later, give each rule a `phase` and `after` column in `fill-rule.csv` so order comes from the records, not the file position | Medium | High for the second step | Step one: identical. Step two: tolerance, and only if Brad wants it |
| R11 | Archetype names in code. `normalise.py:138` (`HEAT_PUMP_SPLIT`), `:178` (`CAPTURE_RATE_NOT_CO2`), `:311` (`HEAT_AS_STEAM`); `fill.py:361` (steam reformers and reactors), `:606-607` (`EFF_MAX` by equipment), `:1699` (`REFERENCE_CAPTURE`); `roll_in.py:22` (`DUAL_EXTRA`); `roll_up.py:60-61` (`ARCHETYPE_TARGETS`); `checks.py:270-273` (heat-pump ceiling and its exemptions); `machine_drive.py:77-80` (`PARTS`, `DEFAULT_EFF`), `:158` (`motor_induction-standard`); `capture_share.py:106` and `fuel_choice.py:346` (`capture-unit_amine`, `boiler_fuel-fired`); `sector_cop.py:20` | Those files | Flags in the records. Most fit as columns in `archetype.csv` (`dual-output`, `heat-as-steam`, `capture-rate-not-co2`) or `equipment-class.csv` (`efficiency-max`). The reference archetypes (amine capture unit, fuel-fired boiler, standard motor, and the three motor systems) go in one small table, `reference/reference-archetype.csv` (`role`, `archetype`) | Medium (rulings become visible in records) | Low | Identical |
| R12 | Source ids and aliases in code: `sources.py:33-60, 131-168` (`ALIAS`, `OVERRIDE`, `SUPERSEDED`, `STRUCTURAL`, `MERGED`, `RENAMED`) | `pipeline/sources.py` | `reference/source-alias.csv` | Low | Low | Identical |
| R13 | The same constants and helpers repeat: annual-output factors (`fill.py:571` `OUTPUT_K`, `fill.py:3733` `SIZE_FACTOR`, `bands.py:158, 220-223`, and `normalise.py:58`); `_quantile` (`fill.py:1215` and `summarise.py:120`, two different bodies for the same quantile); `SEC = "specific-energy-consumption"` in 12 modules; capacity and annual output are tied together in five functions (`fill.m_capacity_output` 574, `pm_cf_from_output` 2296, `pm_capacity_from_output` 2332, `_size_closure` 3736, and `bands._restate_capacity` 162) | Those files | `pipeline/constants.py` and `pipeline/stats.py`; one `capacity_to_annual_output(unit, capacity, cf)` function | Low to medium | Low. `summarise.py:121-123` warns that a different order of operations moves the sixth digit, so keep its body | Identical |
| R14 | Meaning is read from free-text notes with regular expressions: `normalise.py:108-146` (`HEAT_DENOMINATED`, `FUEL_INPUT`, `MVR`, `REFURB`, `CASE`), `heating.py:45-49`, `levelized_check.py:21-36` (basis tags; already wrong once, see the 2026-11-24 decision), and `reports.py:16` | Those files | For new extractions, the input template writes explicit columns (`heating-value`, `per-basis`, `species`). For loaded ones, a build report lists each row a pattern classified, so a wrong match is seen. Do not rewrite the 550 extractions | Medium | Low (reporting only) | Identical |
| R15 | The build reads back a file it just wrote (`build.py:466-468`, `archetype-application.csv` for the sector COPs), and `hierarchy.py:27` compares against the last build's output on disk | `build.py`; `hierarchy.py` | Pass the rows in memory. Keep the last-build comparison but read the previous `build-info.json` | Low | Low | Identical |
| R16 | Progress and findings print to the screen in long f-strings (`build.py` throughout); counts are not kept | `build.py` | A small `Report` object collects stage counts and warnings; print it and write `diagnostics/build-report.json`. The snapshot then covers the counts | Medium | Low | The printed text stays identical |
| R17 | `--save-extract` and `--load-extract` pickle the extraction load to get under a three-minute limit (`build.py:82-97`) | `build.py` | Keep. After R3, key the cache on the deposit manifest hash so a stale cache cannot load | Low | Low | Identical |
| R18 | CIMS wording in generic code: `fill.CIMS_CELLS` (`fill.py:3231`), "the CIMS cells" in `coverage.csv`, and `cims-parameter` in `parameter.csv` | Those files | "Core cells"; the CIMS column moves to `mapping/` | Low | Low | Identical values; headers change |

### 3.3 Order

1. R1, with the move (phase 2).
2. R3, before the first FRDR deposit (phase 5).
3. R2, R9, R12, R13, R15, R17, and R18: pure moves, any time after the move. Do R2 and R9 early, since every later change is easier to review in small files.
4. R5 and R11: small, visible changes to records and vocabularies. Do them with the data package (phase 4).
5. R7 and R8: after the pure moves.
6. R4 and R6: last, each alone, with a tolerance comparison and a list of changed cells for Brad.
7. R10 step one with R9; step two only on request.
8. R14 and R16: when convenient.

One refactor per commit. Each commit message names the check that passed.

---

## 4. Use by models with less technology detail

### 4.1 What the three ECCC models can take

Public documentation is thin for all three, so each row states what is documented and what is assumed. Sources are in section 8.

| Model | What public sources say | What it could take from the database | Assumptions |
| - | - | - | - |
| **E3MC** (ENERGY 2020 plus a macroeconomic model) | ENERGY 2020 simulates energy supply, demand, and prices by sector and region. Its demand sectors index energy by end use, fuel or technology, and industry. It separates device efficiency (a furnace or boiler) from process efficiency (the production capital), each on a curve that trades capital cost against efficiency. The marginal cost of using a fuel is the device capital charge times the device capital cost, plus device O&M, plus the fuel price over the device efficiency. Fuel shares come from an allocation on those marginal costs with non-price factors. A 2021 survey of Canadian models counts 79 explicit technologies in E3MC | By industry, end use, and fuel: device capital cost per unit of capacity, O&M as a share of capital, efficiency, and lifetime (the heat-supply, machine-drive, and space-conditioning families map directly). Points for the efficiency curves: each base archetype against its `_efficiency-moderate` and `_efficiency-strong` variants. Process energy per unit of output by industry, from the stock-weighted service averages. Process emissions per unit of output | The documentation found is the copy Systematic Solutions filed with the California Air Resources Board; ECCC's version, moved to Julia in 2025, may differ. ECCC's industry list is not public; map through NAICS |
| **EC-PRO** (provincial CGE) | A multi-region, multi-sector CGE model of Canada with each province and territory as a region, built on input-output tables, with energy use, combustion emissions, and process emissions. A 2023 workshop report describes up to 50 industries, recursive dynamics, abatement by fuel switching, efficiency gains, and backstop technologies, CCS and DAC on cost curves, and calibration to E3MC and Statistics Canada data. The 2021 survey says it combines related technologies into aggregate production functions | For each industry and alternative route: input coefficients per unit of output (capital, O&M, energy by fuel, feedstock, and process emissions) and the cost markup over the incumbent, which is how a backstop technology enters a CGE model. Abatement cost curves by sector (CAD per t against t abated per unit of output). CCS cost and capture share by host. Cost spread across options, to inform substitution elasticities | The nesting, elasticities, and industry list are not public. The database gives no labour split of O&M |
| **EC-MSMR** (global CGE) | ECCC's international CGE model, with Canada as one region; multi-sector, multi-region, recursive-dynamic, on input-output tables; backstop fuel substitution, hydrogen as a substitute for fossil fuels, and some options entered as exogenous marginal abatement cost curves | The same as EC-PRO, as national averages by GTAP-style sector (through the ISIC mapping) | The sector list is not public. Regional prices do not apply |

Common needs, then: (1) one cost per unit of service with its parts kept apart, so the user can reprice; (2) costs for a whole product route, not a process unit; (3) options ranked into a curve; (4) coefficients per unit of output; (5) a defensible average over the Canadian stock; and (6) a mapping from services to NAICS and ISIC.

### 4.2 The cost of service

Per unit of the archetype's product, in 2025 CAD:

```
cost of service = (capex x CRF(r, lifetime) + fixed O&M) / capacity factor      capital and fixed O&M
                + variable O&M
                + sum over carriers (energy use x price)                         energy
                + sum over feedstocks (feedstock use x price)                    feedstock
                + sum over requests (quantity x cost of the supplying service)   bought intermediates
                + carbon price x priced emissions                                carbon
                + transport-and-storage price x CO2 captured                     CO2 handling
```

This is the fill's existing calculation (`fill._levelized`, `fill.py:2131-2159`, and `pm_levelized_energy`, 2190-2293), plus the last three lines. Rules to keep from the existing code and rulings:

- The reference rate is 8% real; `CRF = r / (1 - (1 + r)^-n)`.
- The low and high band varies the costs and prices at the central lifetime and capacity factor (S119).
- Energy is the set of carriers that adds up to the archetype's total (`_adding_carriers`); `heat` is priced only where no fuel or steam beside it supplies the duty (S143); feedstock is priced too (ruling 2026-10-13).
- Steam, heat, and hydrogen take a derived price: the cost of service of the archetype that `energy-price.csv` names (`derived-from`, `derived-per`). The tool recomputes derived prices under the user's prices, so regional gas prices flow into steam.
- Internal carriers (by-product gases, black liquor, and waste heat) cost 0.
- A capture variant is all-in (host plus add-on), so its capture request adds no cost. The tool adds only CO2 transport and storage, at a user price (default 0, stated in the output), because the database's costs exclude transport (ruling 6 of 2026-10-13).

New rules (B12, ruled as recommended):

- **Carbon.** Priced emissions = `emissions-gross-fossil` (CO2-eq) minus `emissions-captured-fossil`. Options: a credit for captured biogenic CO2 at the same price (default off), and a coverage share between 0 and 1 for users who want an average cost under output-based pricing (default 1: the marginal price on all emissions). Scope 1 only; electricity carries no emissions here.
- **Bought intermediates** (reduced iron, oxygen, anodes, acid, and clinker in `archetype-request.csv`): priced at the cost of service of the reference supplier at that service: the stock-weighted average where `stock-weight.csv` has one, else the archetype flagged as the Canadian incumbent. Resolve in passes, as the derived prices do now, and stop with an error on a cycle.
- **Machine-drive requests** add no cost, since the energy table carries gross electricity (B7).

### 4.3 The tool

`techdb cost-of-service --package <dir> --scenario <file> --out <dir>`

It reads only a released data package, so an outside team can run it without the records or the build. Standard library only.

`scenario.toml`:

```toml
name = "reference-2025"
discount-rate = 0.08            # real
economic-life-cap = ""          # years; blank uses each archetype's lifetime
region = "canada"               # a label, and the key into the price table
year = 2025                     # a label; all money stays in 2025 CAD
energy-prices = ""              # CSV: carrier, region, price, low, high (CAD per GJ, HHV); blank uses reference/energy-price.csv
carbon-price = 0                # CAD per t CO2-eq
carbon-coverage = 1.0
biogenic-capture-credit = false
co2-transport-storage = 0       # CAD per t CO2 captured
weights = "stock"               # stock, equal, or least-cost, for service averages
include-types = ["conventional", "alternative", "prospective"]   # reference archetypes are for route checks only
min-trl = 1
```

Shipped scenarios: `reference-2025` (must reproduce the build's `cost-levelized` rows exactly) and one example per province built from the CER Energy Future end-use prices already in the deposit (`gov-can/cer_2026_end-use-prices.csv`: natural gas, oil, and electricity by province; other carriers fall back to the national reference price, and the output says so).

### 4.4 Derived tables (the minimal set)

| Table | One row per | Columns | Built from |
| - | - | - | - |
| `cost-of-service.csv` | scenario, archetype, service, component | `component` (capital, fixed-om, variable-om, energy, feedstock, request, carbon, co2-handling, total-non-energy, total), `item` (carrier or service), `quantity`, `quantity-unit`, `price`, `cost`, `cost-low`, `cost-high`, `unit`, `grade` | `archetype-parameter.csv`, `archetype-request.csv`, prices |
| `route-cost-of-service.csv` | scenario, route, component | The same columns, per unit of the route's final product, plus `route-step` and `step-quantity` | The chains in `records/reference/chain-validation.csv` (the unit chain for each reference whole plant, with quantities per unit of product), extended in a new record, `reference/route.csv`, to each sector's final product (cement from clinker, steel from iron, paper from pulp). Each route is checked against its reference whole-plant archetype, as `chain-validation.csv` does now |
| `service-cost-curve.csv` | scenario, service (or heat tier), archetype | `rank`, `cost`, `emissions-net` (t CO2-eq per unit), `energy-total`, `electricity-share`, `is-reference`, `abatement-cost` = (cost - reference cost) / (reference emissions - emissions), `abatement-per-unit`, `type`, `trl`, `year-available`, `max-share` (where `example-constraint.csv` gives one), `grade` | `cost-of-service.csv`; heat is grouped by the annotations `heat-low-temp`, `heat-medium-temp`, and `heat-high-temp` |
| `input-coefficient.csv` | scenario, level (archetype, route, or service average), id, input | `input-kind` (capital-stock, capital-service, fixed-om, variable-om, energy, feedstock, material, request, process-emission, combustion-emission), `item`, `quantity`, `unit`, `value` (CAD per unit of output), `value-share` | `archetype-parameter.csv`, `archetype-flow.csv` (materials), prices. Capital stock per unit of annual output = capex / capacity factor |
| `stock-weight.csv` | service, archetype, region, year | `weight`, `basis` (capacity, output, or count), `coverage` (share of the service's Canadian capacity the roster covers), `source-id`, `grade`, `note` | Section 4.5 |

Two companions come out of the same run: `service-average.csv` (the weighted mean of `cost-of-service.csv` and `input-coefficient.csv` by service, and by service and carrier class, which is the device-level view E3MC uses), and, later, `option-spread.csv` (by service: number of options; lowest, median, and highest cost; the ratio of electric to fossil options; and for each base and efficiency-variant pair, the added capital per GJ saved each year). The spread table gives cost ranges a modeller can fit a substitution elasticity or a logit variance to. It does not give elasticities, and the documentation must say so.

### 4.5 Weights

Use Canadian stock, not CIMS model shares (the database never takes values from CIMS inputs).

| Source in the deposit | Services covered | Weight basis |
| - | - | - |
| GEM trackers, `other-reports/gem/*_canada-stock.csv` (columns `archetype`, `facility`, `status`, `value`, `unit`, `operating-share`, `share-group`) | Iron and steel, cement, chemicals, coal mines, gas and oil pipelines, and LNG | Operating capacity by archetype |
| AER, BCER, and Petrinex statistics (`gov-can/aer`, `bcer`, `petrinex`) | Oil sands, conventional oil, and gas processing | Output by scheme or facility type |
| GHGRP facility table (`eccc_2026_003`) with MSAPR unit counts | Boilers by sector (counts only) | Count, as a weak proxy |
| GCCA and NRCan fuel mix (already behind `fuel-choice.csv`) | Cement kiln fuels | Already inside the kiln archetype's carriers |

Fallback where no roster exists (pulp and paper, refining units, most heat supply, machine drive, and light industry): weight 1 on the archetype the records flag as the Canadian incumbent (type `conventional`, and the fuel that `fuel-choice.csv` calls Canadian-typical), graded `judgement`, with `coverage` blank. The table must show the basis of every weight, so a user can replace it. Decision B11 covers the base year (2024, the GEM utilization year; ruled as recommended) and adds no new sources in the first version.

### 4.6 What must be true first

- The levelized-cost code moves out of the fill into `derive/costing.py` as pure functions of an archetype's values and a scenario; the fill's `lc-calculated` and `lc-calculated-incl-energy` rules call it with the reference scenario. Check: identical.
- An emission factor table by carrier is published (`reference/emission-factor.csv`, from the `cf-ef-co2-*` rows of `conversion-factor.csv`), so users can recompute combustion CO2 if they change a fuel.
- Task 4.4 (gross electricity, B7) is done.
- `family_naics.csv` and `family_isic.csv` are complete.

---

## 5. Phased action plan

Sizes are working sessions: S is under half a day, M is up to two days, and L is two to five days. Git commands that touch a CIMS worktree run on Windows (the VM cannot run git there, and its disk is full). Full builds run on Windows too. Brad pushes.

### Phase 0. Decisions (done 2026-12-18)

Brad ruled on B1 to B16 (section 6.1), approved the currency package's name, and ruled to purge the extractions from the public history (task 1.6). FRDR's API terms and curation time are set aside for now.

### Phase 1. Baseline and regression harness (M; needs B13)

| Task | Files | Acceptance |
| - | - | - |
| 1.1 Commit or stash the open work in tech_data (`cims/hierarchy-change-requests.md`, `background-register.csv`, and the untracked `source-intake/` files) | tech_data working tree | `git status` is clean apart from `.scratch/` |
| 1.2 Copy the current extractions into the baseline CIMS worktree and run a full build there, twice | CIMS `data/extracted/technology-database/`, `data/processed/technology-database/` | The build passes all checks; the two runs give the same snapshot (proves the build is deterministic) |
| 1.3 Write `tools/snapshot_outputs.py` and `tools/compare_tables.py`; save the snapshot, a copy of the outputs, and `build-log.txt` | tech_data `tools/`, `tests/snapshot/baseline_<cims-sha>.json`; outputs copied to `C:\_dev\_scratch\techdb-baseline\` (not in git) | `--compare` of the snapshot with itself reports nothing |
| 1.4 Snapshot what CIMS makes from the database: the sector files that `techdb_export.py` and `techdb_steam.py` write (light industrial, coal mining, mining, and the six steam sectors) | CIMS `data/model/sector/` hashes, saved beside the baseline | A list of files and hashes |
| 1.5 Check the workbook: `technology-database.xlsx` in `industrial-hierarchy` is 7,868 bytes after the 2026-12-15 build, which looks like a failed write | CIMS output folder | The workbook opens with all seven sheets |
| 1.6 Purge the public history (on Windows, after 1.1). (a) Copy `data/raw_data/technology_database/` to `C:\_dev\_scratch\techdb-extracted-backup\` and check the copy's file count and hashes; `git filter-repo` removes purged paths from the working tree too. (b) In a fresh clone: `git filter-repo --invert-paths` with the paths that ever held extractions (`data/raw-data/`, `database/raw-data/`, `data/raw_data/`, `archive/superseded-raw-data/`, `archive/intake-records/excluded-extractions/`), the build outputs that repeat extracted figures (`data/harmonized/`, `database/harmonized/output/`, `data/processed_data/`), the committed review packages (`review-packages/review-package_*`, scripts kept), and `source-intake/background-no-data-extracted/` (it moves into the deposit beside `background-register.csv`; `to-get.csv` and `unavailable.csv` stay tracked). `compare/cims-model-inputs/`, `cims/comparison/`, and other CIMS references stay (ruled 2026-12-18). No file name in the history mentions Navius. (c) Force-push all branches and tags; re-clone on every machine; add a rename table to `docs/commit-id-map_<date>.md`. (d) Restore the backup at `data/raw_data/technology_database/`, now git-ignored (task 2.2 moves it to `data/extracted/`). (e) Ask GitHub Support to remove the two pull-request refs (`refs/pull/1` and `refs/pull/2`, which still point at old commits) and clear cached views of the removed commits. The path list is `.scratch/purge-paths.txt` | tech_data history, `.gitignore` | `git log --all --name-only` lists none of the purged paths; the backup matches the restored folder; the build still runs |

### Phase 1b. Shared currency package (S to M; can run beside phase 1)

| Task | Files | Acceptance |
| - | - | - |
| 1b.1 Brad creates `EMRG-SFU/deflator-exchange` | | |
| 1b.2 Move `deflator_exchange.py` there with its history (`git filter-repo` in a scratch CIMS clone, on Windows); make it a package that takes the raw and output folders as arguments; add the parity test with fixture tables; tag `v0.1.0` | new repo | The two tables match the 2026-11-06 fixtures byte for byte |
| 1b.3 CIMS pull request: depend on the tag and delete its copy of the builder | CIMS `pyproject.toml`, `source/deflator_exchange/` | CIMS's currency tables are identical |

### Phase 2. Bring the build home, with no change in behaviour (L; needs phases 1 and 1b)

| Task | Files | Acceptance |
| - | - | - |
| 2.1 Branch `bring-build-home` off `use-cims-package`; merge the filtered CIMS history (section 1.8) | tech_data `src/technology_database/`, `data/config/` | `diff -r` against the CIMS folders shows no difference; `git log --follow` reaches the old history |
| 2.2 Move the data layers: the extractions already sit in the git-ignored `data/extracted/` (task 1.6); records to `data/config/`; outputs to `data/processed/` (git-ignored) | tech_data `data/`, `.gitignore` | `check_names.py` and `check_manifest.py` pass with the new roots |
| 2.3 Add `src/technology_database/paths.py`; switch `pipeline/common.py`, `extraction/paths.py`, `check_manifest.py`, `check_names.py`, and `register_source.py` to it (R1) | Those files | No `CIMS` import remains (`grep -rn "CIMS\." src/` shows only prose) |
| 2.4 Depend on the shared currency package (phase 1b); simplify `currency._builder` to call it | `currency.py:43-56`; `pyproject.toml` | The two currency tables match the baseline byte for byte |
| 2.5 Packaging: new `pyproject.toml`, `cli.py`, `__init__.py` with the version; delete the stale `src/technology_database/**/__pycache__` folders (on Windows) | `pyproject.toml`, `uv.lock` | `uv sync` works without CIMS; `techdb build --check` passes |
| 2.6 Point `review-packages/scripts/package_map.py`, `sector_facts.py`, and the `cims/comparison/` scripts at the local package | Those files | `build_review_docs.py` runs on one sector |
| 2.7 Full build in tech_data on Windows; compare with the baseline | `data/processed/` | Identical, except cells that print a path (`hierarchy-stamp.csv` `file`, and path text in `mapping-review.md` and `vocabulary.md`); list them in the commit message |
| 2.8 Update `README.md`, `docs/pipeline.md` (short paths and commands), `docs/decisions.md` (rows for each 2026-12-18 ruling: the build returns to tech_data, superseding D6; the database's own hierarchy, superseding the 2026-10-02 ruling; the shared currency package; data on FRDR, not git), the deposit `README.md`, and `CLAUDE.local.md`; repoint every mention of `source-intake/background-no-data-extracted/` to its new home in the deposit (`data/raw_data/technology_database/background-no-data-extracted/`, moved in task 1.6) | Docs | A new reader can build from the README alone |
| 2.9 Tag `v0.2.0` | | |

### Phase 3. CIMS cut-over (M to L; needs phases 1b and 2)

| Task | Files | Acceptance |
| - | - | - |
| 3.1 `techdb release --minimal`: zip the outputs with `build-info.json` and a sha256 into `data/release/` (the full package and the first FRDR release come in phase 4) | tech_data `package/release.py` | The zip rebuilds the same snapshot when unpacked |
| 3.2 CIMS branch off the baseline tip: add `source/technology_database/fetch.py` and the pointer `data/config/techdb-release.toml`; honour `TECHDB_RELEASE_DIR`; until the first FRDR release, run from the override | CIMS `src/CIMS/data_processing/source/`, `common/paths.py` (drop `TECHDB_EXTRACTED`) | The adapter reads the release folder and prints its version |
| 3.3 Hierarchy split (B2): move `cims-hierarchy.csv` into CIMS's own config; add `service_cims-node.csv` (one-to-one); make the adapter translate every node and both ends of every request through the mapping, with the coverage check; in tech_data, rename `records/cims-hierarchy.csv` to `records/service-hierarchy.csv` (paths unchanged) | CIMS `utils/techdb_export.py`, `techdb_steam.py`, config; tech_data `pipeline/common.py`, `hierarchy.py` | The coverage check reports nothing unmapped; the sector files of task 1.4 are identical; the tech_data build is identical apart from the file name in `hierarchy-stamp.csv` |
| 3.4 Move `sector_cop.py` and `sector_size.py` into a CIMS module (`utils/techdb_sector.py`); keep `carrier-map.csv`, `sector-size.csv`, and `sector-heat-pump-source.csv` in CIMS; change `techdb_export.py:62-83` to read package tables, not records | CIMS `utils/`, config | `archetype-sector-cop.csv` and `archetype-sector-size.csv` match the baseline |
| 3.5 Replace the `TECHDB_BUILD` stage in `process_source_data.py:24-26, 69-101` with the fetch stage; drop `--use-existing-technology-database`; trim the `technology-database` extra in `pyproject.toml` | Those files | `process_source_data` runs through |
| 3.6 Delete `src/CIMS/data_processing/technology_database/`, the moved records, and `data/extracted/technology-database/`; git-ignore `data/processed/technology-database/`; move `design.md` section 10 into `data_processing/docs/technology-database-adapter.md` | CIMS | The sector files of task 1.4 are identical; `git ls-files` shows no technology database file beyond the adapter, its doc, the pointer, the mapping, and the three CIMS-export tables |
| 3.7 Open the pull request; tell Jillian how it sits against the phase 2 and phase 3 reorganization requests; after it merges, merge it into each worktree that still holds the old build (`data-processing-calibration`, `phase-2_paths`, `phase-3_data-layout`, and `energy-prices_sourced-data`) | CIMS | No worktree can run the old in-CIMS build by accident |
| 3.8 tech_data stops writing the two sector tables | tech_data `build.py:437, 466-468` | They are gone from `data/processed/` |

### Phase 4. The data package and the first release (L; needs phase 2)

| Task | Files | Acceptance |
| - | - | - |
| 4.1 `package/schema.py` and the generated `datapackage.json` | tech_data `src/technology_database/package/`, `schema/` | Every contract table of section 2.3 has fields, types, keys, and enums |
| 4.2 Vocabularies: complete `carrier.csv` (attributes; add `bioliquid`, `charcoal`, `ethanol`, `feedstock`, `fuel`, `heat`, and `process-off-gas`), add `species.csv`, `grade.csv`, `target-kind.csv`, and the generated `unit.csv`; one grade module (R5), renaming `guess` to `judgement` in its own commit; archetype flags (R11) | `data/config/vocabulary/`, `pipeline/grades.py`, `pipeline/vocab.py`, workbook, `review-packages/scripts/` | The build fails on an unknown term; outputs identical apart from the renamed grade |
| 4.3 Table changes: `target-kind`; the new `archetype.csv` columns; `archetype-service.csv`, `service.csv`, `service-technology.csv`, and `archetype-request.csv`; folders per section 2.2 | `pipeline/views.py`, `pipeline/outputs.py`, `pipeline/service_request.py` | `compare_tables.py` shows only the planned changes |
| 4.4 Gross electricity in the core table, if B7 says so: `machine_drive.apply` returns the split without changing `psum`; the workbook's energy-requests sheet subtracts it for display | `pipeline/machine_drive.py:135-277`, `build.py:411, 539-640` | The carriers of each archetype sum to its total with no request added; the workbook is unchanged |
| 4.5 Workbook as the only wide view (B8): no wide CSV; the readme sheet points outside users to the long tables | `pipeline/workbook.py` | No wide CSV in the package |
| 4.6 `package/validate.py` as the last build stage | | A deliberately broken table stops the build (a test) |
| 4.7 `build-info.json`, `techdb diff`, `techdb release`, `CHANGELOG.md`, and the two rename logs seeded from the tags | `package/`, `mapping/` | `techdb diff v0.1 HEAD` lists the renames the decisions log records |
| 4.8 `docs/data-package.md` (from `outputs.md`), a README for outside users, `LICENSE`, and `CITATION.cff` | Docs | A reader who has never seen CIMS can load the package from the README |
| 4.9 Update the CIMS adapter and the review-package scripts to the new names | CIMS `utils/techdb_*.py`; `review-packages/scripts/` | CIMS sector files identical to task 1.4; the adapter now subtracts the machine-drive split itself (B7) |
| 4.10 Publish `v0.3.0` as the first version of the FRDR releases record (licence check as in task 5.2); point `techdb-release.toml` in CIMS at it | FRDR; CIMS pointer | CIMS `fetch` downloads and verifies it; sector files identical to 4.9 |

### Phase 5. FRDR deposit and fetch (M, plus Brad's deposit; needs phase 2)

| Task | Files | Acceptance |
| - | - | - |
| 5.1 Loader table (R3): `extraction-loader.csv` in the deposit; `extract.load()` reads it; `register_source` appends to it | `pipeline/extract.py:32-618, 1003-1015`; `extraction/register_source.py` | Identical; `record-key.csv` unchanged |
| 5.2 `techdb deposit-manifest`; rerun the licence review on today's manifest (634 sources; the 2026-11-06 review covered 602); the command fails on a file the review excludes | `data/extracted/deposit-manifest.csv`; `reviews/frdr-licence-review_<date>.csv` | Every file is classed; excluded files are absent from the manifest |
| 5.3 Update the deposit `README.md` (it still says the build reads the deposit in CIMS) | `data/extracted/README.md` | |
| 5.4 Brad deposits on FRDR and publishes; record the DOI, version, and manifest hash in `data/deposit.toml` | | |
| 5.5 `techdb fetch` and `techdb deposit-diff`; the rebuild-from-deposit test | `cli.py`, `package/fetch.py`, `tests/` | A fetch into an empty folder, then `techdb build`, gives the release snapshot |

### Phase 6. Refactors (L in total; needs phase 2; can run beside phases 4 and 5)

In the order of section 3.3: R2 and R9 (with R10 step one); R12, R13, R15, R17, and R18; R7 and R8; R4; R6; then R14 and R16. One commit each. Acceptance for each: the check named in section 3.2, recorded in the commit message. For R4 and R6, Brad sees the list of changed cells before the commit.

### Phase 7. Derived tables and the cost-of-service tool (L; needs phase 4, B11, and B12)

| Task | Files | Acceptance |
| - | - | - |
| 7.1 Move the levelized-cost code to `derive/costing.py`; the fill calls it | `pipeline/fill.py:2127-2295` | Identical |
| 7.2 Publish `reference/emission-factor.csv` and `reference/energy-price.csv` in the package; build the provincial price examples from the CER file | `derive/`, `data/config/reference/` | |
| 7.3 `techdb cost-of-service` and `cost-of-service.csv` | `derive/cost_of_service.py`, `cli.py` | With `reference-2025`, `total-non-energy` and `total` equal the build's `cost-levelized` rows (`calculated` and `calculated-incl-energy`) for all 587 and 563 archetypes |
| 7.4 Routes: `reference/route.csv` from `chain-validation.csv`, extended to final products; `route-cost-of-service.csv` | `data/config/reference/route.csv`; `derive/routes.py` | Each route with a reference whole plant matches `chain-validation.csv`'s ratio |
| 7.5 `stock-weight.csv` from the GEM rosters and regulator statistics, with the fallback rule; `service-average.csv` | `derive/stock.py` | Weights sum to 1 by service, region, and year; every weight names its basis |
| 7.6 `service-cost-curve.csv`, `input-coefficient.csv`, and, later, `option-spread.csv` | `derive/curves.py`, `derive/coefficients.py` | Spot checks by hand on cement (clinker kilns) and on low-temperature heat |
| 7.7 Complete `family_naics.csv` and `family_isic.csv` | `data/config/family.csv` | Every family and every sector-level service has a code |
| 7.8 A guide, `docs/using-the-database-in-other-models.md`, with two worked examples: a cost of service for cement by province, and heat by temperature tier as coefficients for a production function | Docs | |

### Phase 8. Close out (S)

Tag the release (B14). Check that `docs/decisions.md` has a row for each ruling of section 6.1. Update `cims-industrial-heat-database_chat-summary.md` and `cims_shared-context.md` (the repository layout section and the "merges don't update git-ignored data" rule change). Remove the scratch clone and the baseline copy.

---

## 6. Decisions for Brad

The table shows the options as proposed on 2026-12-17. Section 6.1 records the rulings.

| # | Decision | Options | Recommendation |
| - | - | - | - |
| B1 | Reverse plan D6 (2026-11-20): where do the build and the hand-edited records live? | (a) Both return to tech_data; CIMS keeps an adapter. (b) Code returns, records stay in CIMS. (c) No change | (a). The rule "rebuildable from the code repo plus the FRDR deposit alone" needs the records beside the code |
| B2 | Who owns `cims-hierarchy.csv`? | (a) tech_data owns it; CIMS reads the released copy. (b) CIMS owns it; tech_data vendors a stamped snapshot. (c) A shared package | (a). It stays the definitive CIMS hierarchy; CIMS proposes changes by pull request |
| B3 | Currency builder | (a) Vendored copy with a parity test. (b) tech_data owns it and CIMS imports it. (c) A small shared package | (a) now; (c) if the CEEDC package needs it |
| B4 | How CIMS takes the database | (a) Pinned release files, with a local-path override. (b) Git dependency and a build inside CIMS. (c) Release CSVs committed in CIMS | (a) |
| B5 | After the deposit, do the extractions stay tracked in tech_data's git? | (a) Yes, as the authoring copy. (b) No; fetch from FRDR | (a) |
| B6 | Data folder names in tech_data | (a) `data/extracted/`, `data/config/`, `data/processed/`. (b) Keep `data/raw_data/technology_database/` and add `data/technology_database/` as before the move. (c) Mirror CIMS exactly, with the inner `technology-database` folder | (a) |
| B7 | Electricity in the standard tables | (a) Gross electricity in `archetype-parameter.csv`; the machine-drive split in its own table; the CIMS adapter and the workbook's energy-requests sheet subtract it. (b) As now: net electricity, with the split in the requests table | (a). The 2026-11-27 ruling (the requests are a split of the archetype's electricity, not an addition) stands either way; (a) changes only where the subtraction happens |
| B8 | A wide CSV in the package (reverses "wide CSVs dropped", 2026-11-06) | (a) One file, `archetype-wide.csv`, central values only. (b) Workbook only, as now | (a) |
| B9 | One word for the lowest grade | (a) `guess` (3,112 parameter rows, the workbook, and the review packages use it). (b) `judgement` (87 service-request rows and `fill-judgement.csv` use it) | (a), unless you prefer the other word; either way one word |
| B10 | Where releases are published, under what licence, and is the repo public? | Hosts: FRDR dataset with a DOI; GitHub release; shared folder. Licences: CC BY 4.0 for the data and MIT for the code (CIMS is MIT), or others | FRDR for tagged releases plus GitHub release assets; CC BY 4.0 and MIT, after the FRDR curators or the SFU library confirm that tables of figures drawn from all-rights-reserved sources can carry CC BY |
| B11 | Stock weights | Base year; sources beyond GEM and the regulators; the fallback where no roster exists | 2024; add nothing new in the first version; fallback = the Canadian incumbent at weight 1, graded `guess` and labelled |
| B12 | Carbon and CO2 handling in the cost tool | Biogenic capture credit on or off by default; coverage share; a default transport-and-storage price | Credit off; coverage 1; transport and storage 0 and stated. All three are scenario settings |
| B13 | Timing and baseline | (a) Freeze record edits for a day or two, take the `industrial-hierarchy` tip as the baseline, and run phases 1 to 3 at once. (b) Wait until `industrial-hierarchy` and the reorganization requests merge. (c) Move now from `data-processing-calibration` and port the later commits by hand | (a), with the CIMS removal as a pull request onto `industrial-hierarchy` |
| B14 | Version numbers | `v0.2.0` at the move; `v0.3.0` for the first data package; `v1.0.0` when an outside user has loaded it and the schema is declared stable | As listed |
| B15 | Do the node-footing rules (supplied heat as steam requests, capital shares, bought intermediates, and the machine-drive split) stay in the database build? | (a) Yes: archetype values depend on them. (b) Move them to the CIMS adapter and publish "unit as sourced" values | (a). Models without that structure use the route tables and the reference whole-plant archetypes |
| B16 | How to move the history | (a) `git filter-repo` and a merge of unrelated histories. (b) One copy commit that lists the 37 CIMS commits | (a), with (b) as the fallback |

### 6.1 Brad's rulings (2026-12-18)

These rulings replace the recommendations in the table above where they differ. Sections 0 to 5 and 7 were revised on 2026-12-18 to match them.

- **Principle:** the technology database and CIMS each stand alone as far as possible. No technology database files are tracked in the CIMS repo, including records, outputs, and pinned release copies.
- **B2 (option 2, 2026-12-18):** the CIMS hierarchy stays in CIMS. The database keeps its own definitive service hierarchy, which starts as a renamed copy of today's `cims-hierarchy.csv`. The CIMS adapter holds the mapping from database services to CIMS nodes, starting one-to-one. The adapter fails on any unmapped CIMS node or archetype, and that check replaces `cims/hierarchy-change-requests.md`. Service requests are written in database terms, and the adapter translates both ends. This supersedes the 2026-10-02 ruling that the CIMS hierarchy is the database's definitive list. Option A in section 1.3 is withdrawn.
- **B3 (c, confirmed 2026-12-18):** the currency builder becomes a small shared package in its own repo under the EMRG GitHub organization. CIMS and the database each install it at a pinned tag. Each FRDR deposit keeps its own raw currency downloads. The byte-for-byte parity test moves into the package.
- **B5 (changed):** extractions work the same way as CIMS activity and other data. Source documents stay local and unversioned. Extractions and their scripts live on FRDR, where they are versioned and fetched by API. They are not tracked in git. The database code processes them into the standard outputs (section 2.2). The CIMS adapter points at a technology database release folder. The database deposit and the CIMS data are separate FRDR records. Confirmed (2026-12-18): versioned processed releases live only on FRDR, as their own record, separate from the extraction deposit. Each version cites the code tag and the deposit version it was built from. GitHub tags point to the release's DOI and carry no data assets. The extraction deposit stays on FRDR, so the database can still be rebuilt from the code and FRDR alone. Before phase 5, check with FRDR how long curation takes and whether its API allows downloads of a given version without a login. The repo is public as `brad-griffin/technology-database` (renamed back from `cims_technology-database` on 2026-12-22). Phase 5 needs a fetch step with a pinned deposit version and a git-ignored local cache. Ruled 2026-12-18: purge the extractions from the public history (task 1.6); FRDR's API terms and curation time are set aside for now; the currency package is `EMRG-SFU/deflator-exchange`.
- **B8 (b):** CSV files stay in long format. The wide format exists only in the xlsx workbook, so drop `archetype-wide.csv` from sections 2 and 4.5.
- **B9 (b):** `judgement` becomes the only word for the lowest grade. Rename `guess` everywhere: about 3,112 parameter rows, the workbook, the review-package scripts, and the code (`fill.py`, `fuel_choice.py`, `machine_drive.py`, and the others in R5).
- **B1, B4, B6, B7, and B10 to B16:** as recommended. B4 applies without any release files in CIMS: CIMS tracks only a pointer (version, DOI, and checksum) and fetches the release into a git-ignored folder; an untracked override points at a local build; calibration outputs record the version used.

---

## 7. Risks

| Risk | Why | Mitigation |
| - | - | - |
| Edits land in both repos during the move | `industrial-hierarchy` changed records and CIMS sector code in the same commits on 2026-12-14 and 2026-12-15 | The freeze in B13; phases 1 to 3 in one sitting; the `diff -r` check in task 2.1 |
| A worktree keeps running the old in-CIMS build | At least six worktrees carry a copy of the build (`industrial-hierarchy`, `data-processing-calibration`, `phase-2_paths`, `phase-3_data-layout`, `energy-prices_sourced-data`, and `techdb-into-cims`), and merges do not update git-ignored data | Task 3.6; the adapter prints the release version it used |
| Calibration results shift | The steam and hierarchy sectors read `data/processed/technology-database/` | Task 1.4 before and after; pin the release a calibration used in its outputs |
| The two hierarchies drift apart without anyone noticing | Each repo now changes its own hierarchy (B2) | The adapter's coverage check fails on any unmapped node, service, or request end |
| A release or deposit cannot be downloaded | FRDR's API terms are not verified (set aside 2026-12-18) | `fetch` falls back to verifying a folder downloaded by hand |
| Extractions in the public repo's history | The repo is public and its history tracks about 2,860 extraction files from sources that include 122 copyrighted ones | Task 1.6, early; a backup before the purge, since filter-repo also deletes the working copies |
| Licensing on FRDR and in releases | 122 sources are copyright with no open licence; the `provenance/` tables repeat extracted figures; Navius material may inform a pipeline but no Navius file or value goes in a repo | Rerun the licence review (task 5.2); ship the "core" zip without `provenance/` where a host needs it; confirm no value in the outputs comes from a Navius file |
| A refactor moves values | R4 and R6 change shared rules | The snapshot; tolerance comparison; Brad sees changed cells |
| Derived tables invite false precision | Stock rosters cover only some sectors; routes need new records; O&M has no labour split | Every weight and route names its basis and grade; the guide states the limits |
| Review-package scripts break | They read `archetype.csv`, `archetype-parameter.csv`, `column-legend.csv`, and workbook sheets by name | Task 4.9; keep those four names |
| Builds time out or fill the disk in the VM | A full build runs close to three minutes on the shared folder, and the VM disk is at 100% | Run full builds and all git work on Windows; in the VM use `--save-extract` and `--load-extract` only for checks |
| Windows line ends or encodings creep in | New code writes JSON, TOML, and CSV | Write through `common.write` or with `newline="\n"`; `.gitattributes` already covers `.json`, `.toml`, and `.csv` |

---

## 8. Notes for the session that executes this

- Reach the files through the device shell: `$HOME/mnt/tech_data` (writable; deleting is off) and `$HOME/mnt/cims` (read-only). Brad runs git in the CIMS worktrees and pushes.
- Found on the way, and worth fixing in passing:
  - tech_data `src/technology_database/` holds only stale `__pycache__` folders.
  - tech_data `pyproject.toml` points at `../cims/techdb-into-cims`, while the README names `data-processing-calibration`.
  - `output/techdb-extract.pkl` (26 MB) sits among the outputs; keep it out of releases.
  - `build --record-keys` writes `reference/record-key.csv` with CRLF line ends on Windows (seen 2026-12-22), unlike every other file the build writes; route it through `common.write` or `newline="\n"`.
  - `docs/outputs.md` omits five files the build writes: `archetype-sector-cop.csv`, `archetype-sector-size.csv`, `carbon-balance-check.csv`, `levelized-check.csv`, and `vocabulary.md`.
- After each phase, add a dated note to the project (`claude/`) and update the summary.

### Sources for section 4.1

- Environment and Climate Change Canada. Greenhouse gas and air pollutant emissions projections, 2025 (E3MC and ENERGY 2020): https://www.canada.ca/en/environment-climate-change/services/climate-change/greenhouse-gas-emissions/projections/2025-report.html
- Environment and Climate Change Canada. Cost-benefit analysis framework for an output-based pricing system (EC-PRO and EC-MSMR): https://www.canada.ca/en/environment-climate-change/services/climate-change/pricing-pollution-how-it-will-work/output-based-pricing-system/cost-benefit-analysis-framework-regulations.html
- Energy Modelling Hub. ECCC net-zero modelling workshop report, September 2023 (EC-PRO version 2, EC-MSMR): https://cme-emh.ca/wp-content/uploads/2024/01/EMH_ECCC_Net_Zero_Modelling_Workshop_Setp2023-final.pdf
- Systematic Solutions, Inc. ENERGY 2020 documentation, volume 3, demand sector code description (California Air Resources Board copy): https://ww2.arb.ca.gov/sites/default/files/classic/cc/scopingplan/economics-sp/models/v3_demand_sector_code_description.pdf
- How do energy-economy models compare? A survey of model developers and users in Canada. Sustainability 13(11), 5789 (2021): https://www.mdpi.com/2071-1050/13/11/5789

Only the first 100,000 characters of the ECCC projections page, the ENERGY 2020 volume, and the workshop report were read; the model annexes further down those documents may add detail.
