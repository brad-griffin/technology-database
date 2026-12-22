# Source intake, 2026-12-22

The 17 documents in `source-intake/` are processed. Two are extracted and registered, and the rest are background. The mappings and factor updates are applied (see Rulings).

## What happened to each document

| Document | Result |
| - | - |
| Tanzer et al. 2020, bioenergy with CCS in steel | Extracted: `tanzer_2020_001`, 4 technologies |
| Tanzer 2022, dissertation | Extracted: `tanzer_2022_001`, 8 technologies |
| Tanzer et al. 2021, review | Background: pooled literature cost ranges (kept in `_benchmark.csv`); Chapter 3 of the dissertation |
| Tanzer and Ramirez 2019 | Background: conceptual; Chapter 2 of the dissertation |
| StatCan 57-003-X, November 2026 | Reference source `can-statcan_2026_002`; energy contents 2005-2025 in `_factors.csv` |
| StatCan 25-10-0027, 36-10-0478, 36-10-0711 | Background: CIMS activity data |
| NRCan CEUD industrial tables (9 workbooks) | Background: used for the light-industrial service ratios |

The documents moved to `primary-sources/peer-reviewed/`, `primary-sources/gov-can/statcan/`, and `primary-sources/background-no-data-extracted/` under repo names. `background-register.csv` has the new names, and `source-details_files.csv` maps the two Tanzer originals.

## What was loaded from Tanzer, and what was not

Most of Tanzer's inputs come from other studies. Following design.md, figures from a document already held, or that another source already carries, are in `_other-values` only: IEAGHG 2013, IEAGHG 2017-02, Gardarsdottir 2019, Voldsund 2019, Ho 2013 (through IEAGHG 2018), and ULCORED (through MIDDEN).

Problems found in the sources:

- **Charcoal yield (2020, Table 7):** 1.52 t of wood per t of charcoal cannot supply the carbon in the charcoal and the kiln gas; about 2.5 t is needed. Not loaded.
- **Maize-ethanol steam (dissertation p.112):** printed as 6219.7 GJ/t; it is MJ/t.
- **CO2 captured at the cement plant (p.207):** 619 kg/t cement conflicts with 907 kg/t stored (p.205). Not used.

## Rulings (Brad, 2026-12-22), applied the same day

Brad approved the mappings, asked for a digester conversion factor, and ruled to adopt the latest StatCan energy contents, confirmed with ECCC. The records, the loader line, and `docs/decisions.md` in `C:\_dev\cims\industrial-hierarchy` are changed and the database is rebuilt there (not committed). This is before the repo-split baseline build (task 1.2), so the baseline should be taken from a commit that includes it.

### Mappings

10 of 12 examples are mapped. Maize ethanol and DRI pellets are `(none)`, because each would distort its archetype. See `mapping-proposals_2026-12-22.csv`.

**Digester factor:** `cf-biogas-mass-tanzer`, 33.3 GJ (HHV) per t of biogas, low 19.6. Tanzer prints 60% methane without saying whether it is by mass or volume. Its own balance settles it: 1.72 t of biogas per t of biomethane gives 1.00 t of methane by mass but only 0.59 t by volume, and the same 1.72 t reproduces its printed heat and electricity. Real biogas at 60% by volume holds about 19.6 GJ/t, so Tanzer's energy use per GJ may be low. The archetype's central value would be the same on either basis; only its low would differ.

### Energy contents and the ECCC check

ECCC's petroleum coke and still gas CO2 factors come from industry data reported through CEEDC (NIR 2026 Annex 6, p.531-534), so they do not rest on StatCan's older energy contents. ECCC's CH4 and N2O factors are IPCC defaults times an energy content, so they show what ECCC used.

| Fuel | StatCan 2022 | StatCan 2026 | ECCC evidence | Used | Factor (t CO2/GJ) |
| - | - | - | - | - | - |
| Petroleum coke, refineries (MJ/L) | 46.35 | 39.56 | about 39-41, from N2O | StatCan 2026 | 0.0716 to 0.0839 |
| Petroleum coke, upgraders (MJ/L) | 40.57 | 33.83 | about 31-33, from N2O | StatCan 2026 | low 0.0666 to 0.0799 |
| Still gas, refineries (MJ/m3) | 36.08 | 38.25 | about 36-37, from CH4: not confirmed | StatCan 2026, as ruled | 0.0496 to 0.0468 (high kept at 0.0496) |
| Motor gasoline (MJ/L) | 35.00 | 33.45 | 34.69 (Clean Fuel Regulations, Schedule 2) | ECCC | 0.0659 to 0.0665 |
| Imported bituminous coal (GJ/t) | 29.82 | 29.82 | | unchanged | 0.0889 |

- **Gasoline:** StatCan's 33.45 equals 89% ECCC gasoline (34.69) and 11% ethanol (23.419), so it is blended pump gasoline. ECCC's 2,307 g/L is for the fossil fuel.
- **Coal range:** StatCan's new Canadian bituminous value (28.37 GJ/t) would give 78 kg/GJ, too low for bituminous coal, so the range is unchanged.
- **Contrary evidence:** ECCC's Clean Electricity Regulations, Schedule 3 (not in force) still list petroleum coke at 46.4 and 40.6, per tonne, which match the 2022 StatCan figures.
- **Still open:** the CEEDC 2024 energy contents for petroleum coke and still gas, sent to ECCC on 2 October 2025, are the exact match for ECCC's factors.

### Effect of the full build (against the build before these changes)

| Archetype | Net CO2 or energy use |
| - | - |
| Precalciner kiln | 0.792 to 0.809 t CO2/t clinker (+2.1%) |
| Legacy kiln | 0.818 to 0.838 t CO2/t clinker (+2.4%) |
| Refinery fired heater | 0.0657 to 0.0633 t CO2/GJ (-3.7%) |
| Gasoline-propane engine | +0.9% net CO2 |
| Anaerobic digester | 0.083 to 0.074 GJ/GJ (-10%) |
| Shaft-furnace direct reduction | 10.88 to 11.04 GJ/t (+1.5%) |

## Follow-ups

- **To get:** added IEAGHG 2017 HYCO (high: ammonia, urea, and methanol with capture), Lockwood Greene 2000, and Bauer et al. 2013.
- **GDP table:** the CIMS copy of 36-10-0711 is not the same release as the one processed here (file dated 2026-11-05).

Checks: `check_manifest` and `check_names` pass, and the rebuilt database passes every build check. Nothing is committed.
