# Full sanity check, 27 November 2026

Review only: I changed no record, code, or build output. The scripts and their outputs are in this folder; `findings.csv` holds the 35 findings (one row per root cause).

**What I checked:** the build of 28 November 05:46 UTC in `C:\_dev\cims\techdb-into-cims` (545 archetypes, 10,370 parameter rows, 1,043 service requests, 1,295 node links), against `docs/design.md`, `docs/decisions.md`, the records, and the 198 ruled items in `sanity-check-list.csv`.

**One caution first:** the build is older than the machine-drive records. `machine-drive-request.csv`, `machine-drive-share.csv`, and `pipeline/machine_drive.py` were saved at 06:35 UTC, 49 minutes after the build, so another session was editing them while I worked. Every machine-drive number below describes the 05:46 build (F004).

## Counts

| Category | High | Medium | Low | Total |
| - | - | - | - | - |
| consistency | 3 | 4 | 3 | 10 |
| rule-breach | 2 | 3 | 1 | 6 |
| variant | 0 | 4 | 1 | 5 |
| integrity | 0 | 1 | 2 | 3 |
| balance | 0 | 2 | 1 | 3 |
| docs | 0 | 2 | 1 | 3 |
| benchmark | 0 | 1 | 2 | 3 |
| bounds | 0 | 0 | 2 | 2 |
| **Total** | **5** | **17** | **13** | **35** |

Eleven findings need a ruling from Brad; 24 are fixes that follow from rules already made.

## What came out clean

- **Keys:** every archetype, example, node, and source key resolves. The only two source ids missing from `source-list.csv` are reference sources, which is by design.
- **Unconnected archetypes:** 43 serve no node, all typed reference or component, each with a note.
- **Size:** capacity x capacity factor = annual output on all 529 archetypes that have the three.
- **Levelized cost:** my recalculation at 8% real matches all 534 calculated values to within 1%.
- **Capture variants:** all 28 take their host's capacity, capacity factor, output, and lifetime; net total + captured = host gross on 23 of 24 fossil cases (the other is 0.7% off).
- **Efficient variants:** none uses more energy than its host; no strong variant uses more than its moderate sibling.
- **Heat pumps:** all 19 sector COPs sit at 44% to 56% of the Carnot limit for their lift.
- **Circular requests:** none.
- **Workbook:** on the 442 archetypes whose sheet unit equals the CSV unit, capex, fixed and variable O&M, lifetime, capacity factor, output, energy, and levelized cost all match the CSVs.
- **Rulings spot-checked and applied:** precalciner capex 333 CAD per t/yr, blast-furnace life 20 years, coal methanol 2.89 t/t, light-industry boiler 5 MW (capex x 1.62), heat-pump COPs 2.05 and 1.39, electric boiler 286 degC, kiln co-firing of coal and petcoke.
- **Benchmarks in range:** gas boiler 81.9% (HHV), clinker 4.05 GJ/t in total (about 3.7 thermal), blast furnace 14.3 GJ/t hot metal, aluminium cell 50.8 GJ/t of electricity, combined cycle 53.8%, methane reformer about 9.0 kg CO2 per kg hydrogen.

## Machine drive: split or on top?

**The build splits; it does not add on top.** `pipeline/machine_drive.py` takes the motor share out of each ruled archetype's electricity, lowers that electricity row by the same amount, and leaves the total unchanged.

- 206 archetypes carry 904 requests. On every one, carriers + the requests' electricity = the total, to within 0.5%.
- Each request is the electricity taken x the typical system's efficiency (pumps and fans 40%, compressed air 6.4%) or the motor's (90.6% for materials handling and processing), so the serving archetype uses the same electricity back. No energy is double counted in the totals.
- The calculated levelized cost with energy still prices the split-out electricity once, at the electricity price.
- A capture variant takes its host's absolute split, so the capture plant's own electricity stays with it.
- The share split out runs from 8% to 87% of an archetype's electricity (median 56%).

Four problems sit around the split, though:

1. **Electrolysis and electric heat are split as if they were motors** (F003). CO2-to-methanol sends 21.6 of 37.1 GJ/t to the machine-drive nodes, and electrolytic ammonia 23.1 of 39.7 GJ/t in the build.
2. **Chain validation was not updated** (F007): it now shows chains with 20% to 30% of their reference plant's electricity.
3. **The three system nodes mix bases** (F002): fuel-driven drives on shaft work compete with systems on useful output.
4. **Request grades are fixed at estimated** (F020), even where the electricity is a guess.

The notes conflict as reported: the project summary says 'on top', and the code and `machine-drive-request.csv` say 'split, not on top'. The design docs say nothing either way (F019).

## Top issues

1. **SAGD and cyclic-steam capacity factors (F001, high).** SAGD's capacity factor is 13.1% (sourced: 86.75%) because the build pairs the sources' 4.95 million m3/yr capacity with Petrinex's 647,700 m3/yr median output. Its levelized cost is 982 CAD/m3 against 52 to 138 for its neighbours. Cyclic steam is at 30.1% and 397 CAD/m3.
2. **Mixed bases on the pumps, fans, and compressed-air nodes (F002, high).** 28 nodes hold systems per GJ of useful output (compressed air 15.6 GJ/GJ) beside turbine and engine drives per GJ of shaft work (1.54 to 3.36 GJ/GJ).
3. **Machine-drive split on electrolysis and electric heat (F003, high).** Fourteen archetypes, listed in the finding.
4. **Build older than the machine-drive records (F004, high).** Three archetypes are split in the build but ruled `none` now.
5. **Self-concentrating kilns on three emissions bases (F005, high).** The oxy-fuel lime kiln shows a gross 1.038 t CO2/t while asking the capture node to take 0.934; its capture-variant neighbour shows a net 0.109.
6. **Missing core cells on the system archetypes (F006, medium).** The three `-low` systems have no capex or fixed O&M, and all 12 have no capacity or annual output.
7. **Chains that disagree with their reference plant (F008, medium).** Conversion refinery 1.4 to 1.5 on every metric; hydrogen DRI-EAF emissions 3.24 and fixed O&M 2.24; kraft pulp energy 1.84.
8. **FCC emissions (F009, medium).** Combustion CO2 of 0.147 t/m3 against 0.014 from its fuels; total 0.273 is 21 times the carbon balance.
9. **Thirteen open carbon-balance flags (F010, medium),** including chlor-alkali cells with combustion CO2 and no fuel.
10. **Variants worse or implausibly better than hosts (F011 to F014, medium).** Strong blast furnace emits 1.204 against the host's 1.159; moderate coke oven lost its 0.33 t of process CO2; strong distillation costs 0.42 times its host and uses 0.58 times the energy.
11. **A capture variant with no capture (F015, medium).** `steam-turbine_back-pressure_ccs-diffuse` equals its host.
12. **Biogenic capture handled two ways (F016, medium).**
13. **Heat bands wider than the rulings (F017, medium).** `solar-collector` still serves low and medium.
14. **Carriers that do not add up on five archetypes (F023, medium).** The amine capture unit's carriers sum to 8.29 GJ/t against a total of 4.16.
15. **Kraft lime kiln capex (F027, medium, moderate confidence).** 1,446 CAD per t/yr, about 10 times the other lime kilns, with fixed O&M at 0.2% of it.

## Decisions for Brad

1. **F002:** take the fuel-driven drives off the pumps, fans, and compressed-air nodes, or restate them as systems?
2. **F003:** which electricity-heavy archetypes are `none` for the machine-drive split, and should a partial split be allowed?
3. **F006:** should the `-low` systems carry the typical system's capex, and what reference size do the systems take?
4. **F008:** which chain gaps are acceptable, and should the capital shares be refitted?
5. **F009:** is FCC coke burn process CO2, and which total stands?
6. **F010:** rule the 13 carbon-balance flags (chlor-alkali, geothermal, top-gas recycling, methane pyrolysis).
7. **F015:** give the back-pressure turbine variant a biogenic capture add-on, or retire it?
8. **F016:** may a net total go negative when biogenic CO2 is captured?
9. **F024:** which product stands on the natural-gas distribution, lime, evaporator, and primary-upgrading nodes?
10. **F029:** retype the 23 hostless efficient variants as alternative?
11. **F034:** add a dilute-stream premium to the smelter capture variant?

## Checks I could not run

- **A rebuild or the pipeline's own checks:** this was review only, and the records were changing during the review.
- **Git history:** git does not work from the device shell, so I could not compare the build with the last commit.
- **Source documents:** I did not reopen PDFs, so benchmark findings (F027, F034, F035) rest on my own reference values and carry moderate confidence.
- **Full workbook reconciliation:** the heat-supply rows repeat by band with band adjustments, and 100 or so archetypes show display units, so I compared only the 442 like-for-like rows.
- **Example level:** I checked pooling on a sample only (`example-parameter.csv` is 30 MB); I did not test 'a figure printed twice pools once' across all 12,000 examples.
- **CIMS export:** I did not inspect the YAML layer, so I cannot say how CIMS treats the capture requests in F005.
- **Flows:** I did not reconcile `archetype-flow.csv` against the parameters, because the docs say they pool separately.

## Files

| File | What it does |
| - | - |
| `findings.csv` | The 35 findings |
| `make_findings.py` | Writes `findings.csv` |
| `common_paths.py` | Paths and loaders |
| `check_01_integrity.py` | Keys, orphans, sources, example counts |
| `check_02_bounds.py` | Bounds, ordering, size identity, carrier sums |
| `check_03_machine_drive.py` | The split reconciliation |
| `check_04_grades_levelized.py` | Grade propagation, levelized-cost recalculation |
| `check_05_emissions_variants.py` | Combustion CO2 against fuel, totals against parts |
| `check_06_variants.py` | Capture and efficient variants against hosts |
| `check_07_nodes.py` | Node products, sibling spreads, request providers, cycles |
| `check_08_workbook.py` | Workbook against the CSVs |
| `check_09_misc.py` | Levelized energy part, filled against unfilled, capture requests |
| `out_*.csv` | Intermediate tables the scripts write |
