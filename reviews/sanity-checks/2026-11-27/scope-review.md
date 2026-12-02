# Electricity scope review, 2026-11-27

Brad chose option 1: each process archetype's electricity measures one scope, and the machine-drive service requests (pumps, fans and blowers, compressed air, materials handling, and materials processing) are then split out of it (Brad's later ruling; see the machine-drive section). This review puts each archetype's electricity sources on that one scope where a source states what it covers.

**State:** the record changes are in the CIMS worktree `techdb-into-cims` (branch techdb-sector-cop). Brad's build of 2026-11-30 (10:38) passes all checks, and the review packages were rebuilt from it. Brad commits.

## The scope rule

An archetype's electricity covers the unit and the equipment dedicated to it: its drives, its own fans and pumps, and its blowers. It leaves out:
- other process steps that have their own archetype, such as casting, rolling, bleaching, washing and screening, finish grinding, or the dryer section;
- oxygen production, because these archetypes request oxygen from `air-separation-unit`: the electric arc furnace, the basic oxygen furnace, the blast furnaces, smelting reduction, and the oxy-fuel glass furnaces;
- site-wide services.

It counts the electricity the unit uses, whether bought or made on site.

For cement kilns the scope is the **clinker line** (raw-meal preparation to the cooler and clinker silo, fuel grinding included), as for the capex rebase of S175. CSI-ECRA (2017, p.12) apportions a dry-process plant's electricity: raw material extraction 2%, raw material preparation 25%, clinker production 25%, fuel grinding 3%, cement grinding 43%, and packing and loading 3%. So:
- the clinker line is 53% of a quarry-to-cement plant;
- it is 53/98 of a plant figure without the quarry;
- it is 53/28 of a kiln-line figure (fuel preparation, kiln, fans, and cooler).

## How the candidates were found

- `scope_screen.py` lists the process archetypes whose example electricity values spread by 2.5 times or more. That flagged 56 of 186 archetypes.
- I read every value's note in those 56 pools. For seven sources, I also read the document: Otto 2017, Hu 2009, Draxler 2021, Worrell 2008 (glass), NRCan 2008, IEAGHG 2008, and CSI-ECRA 2017.
- Most of the spread is real: different products, feeds, or technologies within one archetype (polymers, hydroprocessing, glass types, urea processes). Those pools are unchanged.

## What changed

`scope-changes.csv` lists every row. In summary:

| Change | Rows | Where |
| - | - | - |
| Excluded: wider scope with no split, or another unit's figure | 20 | `reference/excluded-row.csv` |
| Rebased to the archetype's scope with the source's own split, or the CSI-ECRA cement split | 19 (sc-236 to sc-254) | `reference/source-correction.csv` |
| New conversion factors behind the rebases (6 same-source, 3 ratio) | 9 | `reference/conversion-factor.csv` |
| Remapped: Suhr 2015 Table 7.11, whole paper machines, from `paper-machine` to `paper-machine_with-dryer-section` | 8 examples | `source-example.csv` |

By sector:
- **Iron and steel.**
  - Electric arc furnace: Golder 2021 is excluded (it covers the furnace and caster together). Stubbles 2000 loses its 100 kWh of auxiliary services, and Otto 2017 loses its N2 and O2 provision.
  - Basic oxygen furnace: three exclusions. Norgate covers the furnace and casting, Stubbles' figure is the ladle furnace's, and Remus includes oxygen production.
  - Blast furnace: Otto 2017 is put on net power, without N2 and O2.
  - Top-gas-recycling blast furnace: both Otto 2017 rows are excluded (they include N2, O2, and VPSA, or capture, with no split).
  - Smelting reduction: Hu 2009 is excluded (it includes coking, and its oxygen is either inside the electricity or missing).
  - Reheating furnace: Rehfeldt 2024 is excluded (it covers all rolling steps).
- **Cement.**
  - Seven PCA plant figures are rebased × 0.53.
  - IEAGHG 2008, Voldsund 2019, and Gardarsdottir 2019 are rebased × 53/98.
  - Martin 1999 (two rows) and Worrell 2013 kiln-line figures are rebased × 53/28.
- **Pulp and paper.**
  - NRCan 2008's chemical pulping area is excluded from both digesters. That area takes in the digester, brown-stock washer, screening, and decker, plus oxygen delignification where a mill has it (App. A, p.43).
  - Oxygen delignification: IEAGHG 2016 and Francis 2002 are rebased to oxygen delignification alone (58/135 and 75/175), because bleaching is `reactor_ecf-bleaching`.
  - Suhr's whole paper machines are remapped, and the row whose drives include the dryer section is excluded.
  - Suhr's tissue stock preparation without pumps and agitators is excluded.
- **Chemicals.** IEA 2013's electrolytic ammonia had its synthesis loop and its hydrogen, compression, and ASU steps on two rows of one example. They are now one whole-plant row.
- **Other.**
  - Brinkmann's whole waste-water plant is excluded from the membrane bioreactor; its MBR-only row stays.
  - JRC 2007's whole brick installation is excluded from the tunnel kiln.
  - Three MIDDEN glass-fibre and glass-wool production cards are excluded from the oxy-fuel furnace's electricity.
  - Alcoa 2022's purchased-only alumina electricity is excluded.

## Estimated effect

`scope-effect-estimate.csv` gives simple medians of the example values before and after. The build's summary weights examples its own way, so the rebuild will differ somewhat.

| Archetype | Median before (GJ/t) | After |
| - | - | - |
| kiln_dry-precalciner | 0.397 | 0.265 |
| kiln_legacy | 0.347 | 0.252 |
| digester_continuous-kraft | 0.340 | 0.157 |
| digester_sulphite | 2.06 | 1.26 |
| reactor_oxygen-delignification | 0.486 | 0.216 |
| paper-machine | 1.12 | 0.857 |
| furnace_reheating | 0.047 | 0.025 |
| blast-furnace_top-gas-recycling | 0.780 | 0.307 (one example left) |
| kiln_tunnel-roller | 0.235 | 0.200 |
| refinery_alumina | 0.780 | 0.891 |

The arc furnace, basic oxygen furnace, blast furnace, smelting reduction, oxy-fuel furnace, and electrolytic ammonia move by 6% or less.

## For Brad: cases the sources don't settle

1. **Values that probably include oxygen, but the source doesn't say.**
   - Draxler 2021 HIsarna, 0.5 MWh/t: the reactor runs fully on oxygen, and the capex excludes the oxygen plant.
   - Worrell 2008 oxy-fuel glass furnaces, 0.7 MMBtu/t: that is 0.4 MMBtu/t above the regenerative furnace, about the electricity for 0.285 t of oxygen.
   - Excluding them would follow the rule, but it rests on inference.
2. **UKERC stage values for cooking.** Martin 2000 (via UKERC) gives 1.46 GJ/t for kraft and 2.06 for sulphite. These are probably pulping-area figures, like NRCan's, but the note doesn't say.
3. **Cement values that state no scope.**
   - Rehfeldt 2024 (0.50 GJ/t) and Rootzén 2017 (0.54) are probably whole plant.
   - NEDO 2008, Gielen 1997, Saygin 2012, and Rehfeldt 2018 (0.10 to 0.16) are probably kiln line.
   - These are left as printed, so the pool still mixes scopes a little.
4. **kiln_dry-precalciner_ccs-diffuse.** IEAGHG 2008's whole-plant capture case includes finish grinding. The ruling of 2026-10-05 kept these MIXED rows for the capture, not for grinding.
5. **mine_open-pit-oil-sands.** All three AER values are purchased electricity only; on-site cogeneration sits in the gas figures. The pool understates electricity, by far the most for Fort Hills (0.0014 GJ/m3).
6. **reactor_haber-bosch-loop.** The DEA figure leaves out the air separation unit, while Armijo includes it. No archetype requests nitrogen, so the ASU-inclusive scope looks right, and DEA's figure would need its ASU added or would be excluded.
7. **Pulp mill lime kiln.** Suhr and NRCan include causticizing, which has no archetype of its own. That is left in.
8. **Drive choice, not scope.** Refinery fluid catalytic cracking and fluid coking mix air blowers driven by steam turbines (low electricity) with electric-driven ones (Gary 2007, DOE 1998: up to 60 times more electricity). This is the same kind of question as fuel choice: which drive is most likely, with the other as an alternative.
9. **Fans inside units.** A kiln's own fans now stay in the kiln, so the sector's fan share from the DOE footprints must leave out fans already inside units, as materials processing leaves out the sector machines. The share table will need that adjustment.

## To finish

From the CIMS worktree:

```
uv run python -m CIMS.data_processing.technology_database.build --record-keys
```

This builds everything. On the way, it adds keys for the 39 newly named records to `reference/record-key.csv`, which the build guard needs. Then rerun `check_manifest.py` and `check_names.py`, and rebuild the review packages.

## Round 2 (Brad 2026-11-27): judgement restatements, warnings, and the three centrals

Brad asked me to fix the three centrals that still rested on a wrong-scope example and to clear the build warnings. He also asked me to settle the open cases by judgement, rejecting as few sources as possible, and to restore set-aside values where a split can be judged.

The changes went to the CIMS worktree (branch techdb-sector-cop, not committed):
- `reference/source-correction.csv`, sc-255 to sc-303;
- `reference/excluded-row.csv`;
- `reference/conversion-factor.csv` (7 factors);
- `reference/central-choice.csv`, `reference/pair-saving.csv`, `reference/emission-fix.csv`, and `archetype.csv`;
- `pipeline/fill.py` and `build.py`.

### The three centrals
- **digester_sulphite:** Martin 2000's whole-process figure is excluded. A central choice sets electricity at 0.591 GJ/t: Jacobs 2006's sulfite cooking, 149 kWh per short ton. The low is Suhr's 0.464.
- **kiln_legacy:** the kiln-line values are restated to the clinker line (below), including Rehfeldt 2018, whose share sets the central. No central choice is needed.
- **pulper_recycled-fibre:** unchanged. The new 1.33 GJ/t sits at the pool median (34 examples) and matches Jacobs' old corrugated containers (372 kWh/t), the main Canadian grade. The earlier 1.08 was the low outlier.

### Restored by judgement (5 of the 20 set aside)

| Record | Restatement |
| - | - |
| Golder 2021, EAF | less the caster's electricity (0.063 GJ/t, caster_continuous central) |
| Norgate and Langberg 2009, BOF | less the caster's electricity |
| Otto 2017, top-gas-recycling BF | less 0.30 t O2 × Otto's 0.745 GJ/t O2 (N2 left in) |
| NRCan 2008, kraft digester (2 rows) | × 0.552, Jacobs 2006's cooking share of cooking plus screening and cleaning |

The other 15 stay set aside, for these reasons:
- Remus's BOF figure is too small to hold its oxygen (subtracting it goes negative).
- Hu's COREX includes coking.
- Otto's capture case has no split for its scrubbing.
- Stubbles' row is the ladle furnace's.
- Rehfeldt 2024 covers all rolling.
- The MIDDEN glass-fibre cards include fiberizing.
- JRC's brick figure covers the whole installation.
- Suhr's two pulp rows have no split.
- Brinkmann's MBR-only row already carries that example.
- NRCan's sulphite area has no sulphite split.
- Alcoa's self-generated power isn't printed in the document we hold.
- IEA 2013's loop row is folded into its whole-plant row.

### Open cases settled by judgement
- **Oxygen.**
  - Draxler 2021 HIsarna: less 0.71 t O2 × 1.386 GJ/t, giving 0.82 GJ/t.
  - Worrell 2008 oxy-fuel glass: less 0.285 t O2 × 1.386 GJ/t, giving 0.42 GJ/t.
  - The 1.386 is air-separation-unit's central.
- **Martin 2000 kraft:** × 0.552, giving 0.81 GJ/t.
- **Cement values with no stated scope.**
  - Rehfeldt 2024 and Rootzén 2017 are whole-plant size: × 0.53.
  - NEDO 2008, Saygin 2012, Rehfeldt 2018 (both kilns), and Gielen 1997 are kiln-line size: × 53/28.
- **kiln_dry-precalciner_ccs-diffuse.** Finish grinding and packing (45/98 of the host plant) come out of the three Voldsund 2019 cases and IEAGHG 2008's. The capture electricity stays.
- **mine_open-pit-oil-sands.**
  - Electricity is now each mine's plant use from AER ST39 2024: Kearl 0.0950, Fort Hills 0.0908, Muskeg River and Jackpine 0.0953, and Aurora 0.0517 MWh/m3.
  - The gross gas loses the cogeneration fuel charged to power by output share (generated ÷ 0.74, combustion-turbine_chp's overall efficiency), so the mine keeps the recovered heat. Gas falls 6 to 27%.
  - CERI 2017's purchased-only zero is excluded, because it prints no plant use.
- **reactor_haber-bosch-loop:** DEA plus IEA 2013's nitrogen supply, 0.41 GJ/t NH3, giving 1.61 GJ/t.
- **Drive choice.**
  - Fluid coking: Meyers 1997's two figures add the air blower on an electric drive (its brake horsepower over a 95% motor), giving 0.27 to 0.28 GJ/m3. That matches DOE 1998's electric-drive basis.
  - The FCC pool is already on electric drives, so it is unchanged.
- **Lime kiln causticizing:** left in, because causticizing has no archetype of its own.
- **Fans inside units:** stays a design note for the machine-drive share table.

### Build warnings
- **Heat tiers.**
  - boiler_electric: Agora 2021's and Rehfeldt 2024's 500 °C maxima are excluded. They describe superheated resistance boilers, which S193 treats as separate equipment.
  - solar-collector: the output tier is now low-temp; medium-temp, to cover Stückrath's 204 °C compound-parabolic collector. It still serves only the low band (S191).
- **Carrier check (fermenter_lignocellulosic-enzymatic):** DEA's and Humbird's biomass energy rows are excluded. The biomass is the plant's feed, which feedstock-consumption already carries (efficiency-fix.csv).
- **Sum disagreement (distillation-column_heat-integrated):** Premkumar and Rangaiah's six dividing-wall columns are now same-source pairs against their conventional trains, as S07 does for DOE. The variant's steam and total now come from savings on the base column, on one scope.
- **Combustion CO2.**
  - The check now adds back CO2 an archetype captures itself, which clears kiln_calcium-looping.
  - It no longer lists archetypes with an emission-fix ruling (reactor_hydrotreating-lipids, and now reactor_gas-to-liquids: combustion = ETSAP's plant total).
  - It skips conflicts the parts rule then replaces (direct-heater_fuel-fired, kiln_tunnel-roller).
- **2035_USD:** MPP 2023's 18 levelized costs take the publication year, 2023, as its other costs do. The source states no price year.
- **Not changed:** the basis backfill list (1,245 rows), the two unpriced carriers (feedstock, unnamed fuel), and the CCS add-on notes. These are standing backlogs, not new warnings.

### To finish

```
uv run --extra data-processing python -m CIMS.data_processing.technology_database.build --record-keys
```

This adds keys for the newly named records and builds.

### Round 2 build (Brad, 2026-11-27 14:13): results
The build, with 56 record keys added, passes all checks. The carrier check, the sum disagreement, the heat tiers, and the combustion CO2 lists are all empty.

Electricity centrals in GJ/t (mines in GJ/m3):

| Archetype | Before | After | Note |
| - | - | - | - |
| kiln_legacy | 0.173 | 0.316 | Rehfeldt 2018 share on the clinker line |
| digester_sulphite | 2.06 | 0.591 | central choice |
| digester_continuous-kraft | 0.165 | 0.296 | NRCan modern share at the cooking scope, close to Jacobs' 80-90 kWh/ton cooking |
| mine_open-pit-oil-sands | 0.232 | 0.314 | gas 2.48 to 2.13, total 2.71 to 2.45 |

Other results:
- distillation-column_heat-integrated has total = steam = 2.45 GJ/t on the base column's scope, against the base's 3.90.
- The boiler_electric output temperature high is 350 °C.
- reactor_gas-to-liquids combustion CO2 is 0.0257, equal to ETSAP's total.

The 2035_USD line came only from the 18 superseded MPP originals, whose replacements pool in 2023 USD. `currency.factors` now skips superseded rows, so the line will be gone from the next build.

These centrals did not move, because their share example is unchanged:
- the arc furnace, basic oxygen furnace, blast furnaces, smelting reduction, and oxy-fuel furnace;
- the Haber-Bosch loop (MIDDEN 3.24) and fluid coking (DOE 0.679);
- the pulper (1.33).
The restated values change their pools, not their centrals.

## Energy delivered to the unit (Brad 2026-11-27)

The rule is that every GJ appears once. An archetype's energy is either a fuel or electricity it uses directly, or steam, heat, or (later) a machine-drive service it buys from another node, never both. The workbook now shows it that way (`build.py`, `pipeline/workbook.py`):

- **Archetypes sheet.** The all-carrier total displays as `energy-delivered`: direct fuels and electricity plus requested steam and heat, as delivered energy. The CSVs keep the name `specific-energy-consumption`.
  - Machine-drive requests, once added, count at the electricity a typical system uses to deliver them. That is the electricity taken out of the archetype's own figure, so the total doesn't change when the split is made.
  - Intermediates (oxygen, hydrogen, clinker, CO2 to capture) are not counted; their energy is on their own archetypes.
- **Energy-requests sheet.** It keeps only the fuels and electricity the unit uses directly.
- **Service-requests sheet.** Steam and heat move here as the first columns, with their grades and outside-factor flags carried over.
- **Readme.** It states the once-only rule, and says never to add the steam node's own fuel and losses to a process archetype's energy.

The review packages picked this up in the rebuild of 2026-11-27 (below).

## Emissions, fuels, waste heat, and sheet layout (Brad, 2026-11-27)

Brad asked for eight changes to the sheets and two follow-ups. All are in the CIMS worktree, and the build of 15:44 passes all checks.

### Emissions on one basis
- **CO2-eq = the species.** The CO2-eq columns on the archetypes sheet (combustion, process, total) are now the species on the emissions-produced sheet at AR5 100-year GWPs, for every archetype.
  - `id-co2e-from-species-*` now fills a CO2-eq from CO2 alone.
  - `id-co2e-consistency` writes the CO2 where only a CO2-eq is held (the CO2-eq less the other gases, read as CO2, estimated), and writes a total row for a gas the total takes from its parts.
  - A last pass in `build.py` writes the CO2-eq for species written after the fill (carbon-balance fixes, capture variants): 9 cells. The build line "CO2-eq against the species" now reads 0.
- **A common fuel where only total fuel is given** (`reference/fuel-choice.csv`, judgement): natural gas for the prebaked-anode smelter, zinc electrowinning, potash flotation, the waterless paper machine, the cold rolling mill, aromatics extraction, and the bath-tuyere smelter (a zero fuel); the Canadian kiln mix for the fluidized-bed kiln.
- **Combustion CO2 for every archetype** (`reference/emission-fix.csv`):
  - the autothermal reformer: combustion from its fired-heater gas, process = total less combustion;
  - the coal-to-ammonia gasifier: combustion = total less process;
  - the other coal gasifiers: a new action, `split-share`, splits the total by a judged process share (0.85 for methanol, Fischer-Tropsch, and methanation, from the methanol capture variant; 1.0 for coal and petroleum coke, whose capture variant captures it all);
  - 37 archetypes that burn no fossil fuel at the unit (biomass, hydrogen, bought steam or heat, electric): combustion CO2 = 0.
  - The "no fossil fuel" rule no longer stops at an unnamed fuel row beside named non-fossil fuels, or at a zero fuel.

### Energy produced
- **CHP electricity** = 1 / heat-to-power ratio where no source gives it.
- **heat-rejected** (new column): all the heat a unit rejects. From its energy balance for energy-conversion archetypes, from its thermal efficiency for the 20 process archetypes in `process-heat-efficiency.csv`, and otherwise from a share judged for 30 equipment classes. Not written where the heat-waste tier is not-applicable.
- **waste-heat**: the part worth recovering, heat-rejected × a recoverable share judged by heat-waste tier (high 0.6, medium 0.45, low 0.2; the mean of the tiers listed). Sourced waste heat is kept.
- Both judgements are in `reference/waste-heat-judgement.csv`. The build wrote 225 heat-rejected values, 218 waste-heat values, and 1 CHP electricity value (`pipeline/heat_produced.py`), shaded by grade.

### Sheet layout
- energy-requests: fuel first after product, not-stated last; columns named by carrier alone.
- feedstock-requests: columns named by carrier alone.
- emissions-produced: totals first (CO2, then the other gases); columns named by type and species (`total_co2`).
- energy-produced: heat, steam, hot-water, waste-heat, and heat-rejected first, then the other energy alphabetically.
- The sheet keeps the name energy-produced: steam and heat are services when requested and energy when produced. The readme says so.
- The CSVs keep the full column names; the readme explains the short ones.

### Review packages
Rebuilt on 2026-11-27 from this build: all 14 packages, their Word documents, and the three zips (the 25 Nov zips are in `review-packages/2026-11-25/`). The slicer now finds readme rows by their text, strips the prefixes in the column legend, and describes the new sheets. The methodology summary covers energy-delivered, the once-only rule, the CO2-eq identity, the named fuels, and waste heat. The aluminum sector note no longer says PFCs are kept only by species.

### Response to Navius
`response_navius_2026-11-25.xlsx` (revised 2026-11-27): the energy-demand answer now describes energy-delivered, steam and heat as service requests, and the planned machine-drive requests; the heat-pump answer notes the recoverable waste heat on the energy-produced sheet.

## Machine-drive requests (Brad 2026-11-27)

Brad ruled: a split of each archetype's electricity, not on top, with the electricity scope confirmed for every archetype it applies to. Built in `pipeline/machine_drive.py`; the build of 16:42 passes all checks.

- **Shares** (`reference/machine-drive-share.csv`, doe_2021_001, MECS 2018 footprints): machine-drive electricity over process electricity, and the components (pumps, fans, compressed air, materials handling, materials processing with "other systems") of all machine-drive energy. Mining, non-aluminum metals, and gas processing take proxy shares.
- **Sector machines:** materials processing leaves out the share the sector's own archetypes hold, taken out of the base too (judgement): cement 0.95, steel and aluminum 0.8, pulp and paper 0.7, glass 0.5, chemicals, food, and other manufacturing 0.3, refining and gas 0.2, mining 0.9.
- **Rulings** (`reference/machine-drive-request.csv`, one row per archetype with electricity): 182 `all`, 26 `no-processing` (mills, refiners, paper machines, casters, presses), 150 `none` (motor equipment, electric-heating and electrolytic units, measures and field operations, sectors with no machine-drive nodes: biofuels, hydrogen, crude oil). Each row gives the scope and how it was confirmed: one scope where the pool is within 2.5x; read source by source in this review where it spreads more; filled values follow their host or class.
- **Units:** pumps, fans, and compressed air as useful output at the typical system efficiency (40%, 40%, 6.4%); handling and processing as shaft work at the motor's 90.6%; light industry's single node as shaft work. Capture variants take their host's split.
- **Result:** 904 requests on 206 archetypes. The archetype keeps the rest of its electricity; the service-requests sheet shows `machine-drive-electricity`, so energy-requests + steam + heat + it = energy-delivered (checked on five archetypes). Median split 56% of the electricity (8 to 87%): precalciner kiln 0.318 to 0.133 GJ/t, kraft digester 0.296 to 0.038, paper machine 1.23 to 0.61.
- **For CIMS:** the sector machine-drive nodes now get the process archetypes' requests, so their calibration covers only the rest.
- The review packages and the response to Navius were rebuilt and revised after this build.

### Still open
- Brad to review the rulings and the sector-machine shares.
- Waste heat is not judged for reactors, separators, blast furnaces, mining and mobile equipment, and other classes whose losses a share cannot describe.

## Emissions identity and capture (Brad, 2026-11-27)
Brad found emissions-total smaller than combustion plus process on some archetypes (boiler_oxy-fuel) and missing on others with combustion. The build now enforces, for every archetype and gas, **total = combustion + process - captured** (`emission_identity` in `build.py`).

- The CO2 captured now appears on the archetypes sheet, so a capture variant's net total can be checked against its parts.
- 349 totals written from their parts; 10 totals that disagreed set to their parts (the note keeps the old value); 14 process values set as the remainder where a source gave only combustion and a larger total; 2 sets of parts scaled to a total balanced by `carbon-balance-fix.csv`.
- Capture units capture 1 t of CO2 per t of product, so their total is negative (capture-unit_amine: -0.81 t/t).
- Biogenic captures come off emissions-biomass, not the fossil total (fermenter_grain-dry-mill_ccs-concentrated, boiler_recovery_ccs-diffuse, and gasifier_biomass-fischer-tropsch_ccs-concentrated).
- Build check: CO2-eq written for 357 cells, 0 cells differ from the species sum, and no CO2-eq total is missing.

### Fixes found on the way
- **Double counting of non-CO2 gases**: a total given only as CO2-eq was read as CO2 even where the parts carried N2O or CH4 (nitric acid, thermal-N2O abatement, and coal mines). `fill.py` now subtracts the parts' other gases first. Nitric acid is now 1.325 t CO2-eq/t.
- **Coal-to-methanol carbon balance** counted process CO2 twice. The balance now takes process CO2 from the fuel carbon (`process-from-fuel`): 0.43 + 2.45 = 2.885 t/t; the capture variant is 0.685 t/t. Carbon-balance exceedances fell from 13 to 7.
- **Aromatics extraction**: a central of 0.09 t CO2-eq/t (range 0.09-0.19, `boulamanti_2017_001`) for process emissions, so the total is 0.108 t/t.
- **Amine sweetening**: the host had no process CO2, so its capture variant had nothing to capture. A judged 0.04 t/1000 m3 (0.01-0.15) gives the variant a net 0.002.
- **Fermenter capture variant**: the biogenic captured CO2 was set against the fossil total; it now comes off emissions-biomass.
- **Blast furnace (efficiency-moderate)**: 0.44 + 0.67 = 1.11 t/t after the parts were scaled to the balanced total.

### Review packages
Rebuilt on 2026-11-27 from the 22:55 build: all 14 packages, their Word documents, and the three zips. The methodology summary now states the identity, the capture-unit sign, and the biogenic rule.

## Machine-drive base on each archetype's own scope (Brad, 2026-11-28 and 2026-11-29)
Brad asked to walk through the cement split, then to base the shares on each archetype's own scope, explain the judgements, check mining against the bandwidth study, and rewrite the share file so it is easy to follow. The rewrite (`reference/machine-drive-share.csv`, `pipeline/machine_drive.py`):

- **Rulings renamed** (`machine-drive-request.csv`): `process-unit` (was `all`), `sector-machine` (was `no-processing`), and `no-split` (was `none`). A process unit (kiln, furnace, reactor, digester, mine) has its pumps, fans, compressed air, and handling split out and requested. A sector machine (mill, refiner, paper machine, rolling mill, caster, press, extruder) keeps its main drive, which is the process, and requests only its auxiliaries. A no-split archetype's electricity is heat, electrolysis, or motor equipment itself.
- **Twelve rulings changed**, each with its reason in `basis`. To `no-split`: induction melting, the electrolytic coating line, electrolytic Haber-Bosch (its 39.7 GJ/t includes the electrolyzers, which the old split took as 23.1 GJ/t of motor drive), the ladle furnace, the microwave-assisted kiln, the electrochemical binder, CO2-to-methanol, the heat-pump dryer, the heat-pump lumber kiln, and the heat-pumped column. To `sector-machine`: the two polymerization-extrusion archetypes.
- **The share file** has one row per footprint and end use. `end-use-share_of-sector` is the end use's share of the sector's process electricity, read from the MECS 2018 footprint (`doe_2021_mecs-2018-energy-footprint.csv`, now in tech_data's `.scratch`). Six group columns (process units requested and kept, sector machines requested and kept, no-split archetypes, and no archetype) divide it and add to 1, with the reasoning in `allocation-basis`. Each footprint's `total` row names the archetypes in each group and shows the division behind the result.
- **Cement**: the clinker line follows CSI-ECRA's points; raw and coal grinding stay in the kiln. A kiln requests 47% of its electricity and keeps 0.169 of 0.318 GJ/t (its grinding); a mill requests 10%.
- **Mining** now uses BCS (2007) Exhibits 23 and 24, not the all-manufacturing proxy: crushing and grinding are 79% of metal-mining electricity, and fans are eight times pumps. Metal-mining units request 63% and the mills 3%; coal mines 91%.
- **MECS changed several guesses**: electric heating is 19 of 41 TBtu in glass, refrigeration 97 of 279 in food, electrolysis 57 in aluminum and 137 in chemicals. Outside heat, electrolysis, and cooling, industrial electricity is almost all motors, so most process units now request 70-91% of their electricity (iron and steel 79%, pulp and paper 82%, chemicals 88%, refining 91%).

### Still open
- Brad to review the allocations in `machine-drive-share.csv` (all judgement except the end-use shares) and the new rulings, and to check the effect of the larger requests on the CIMS calibration.
- The CIMS documentation needs a section on these requests: see `claude/quarto-note_machine-drive-requests-2026-11-29.md` in the project (the mine-ventilation conflict is settled; see below).

## Mine ventilation, requests per node, and new machine-drive nodes (Brad, 2026-11-29 and 2026-11-30)

- **Mine ventilation is a fan service** in both mining sectors (Brad 2026-11-29), as every other sector's fans are. `fan_mine-ventilation` no longer serves the coal `mine-ventilation` node; it is per t ore, so it stays as a reference with no connection. The node is to come out of the CIMS hierarchy, with the coal raw-product node asking `coal-mining.service.machine-drive.fans-and-blowers` instead (tech_data `cims/hierarchy-change-requests.md`, the to-do list). The fans node's annotation and the Quarto machine-drive page (quarto-docs worktree) now say so.
- **Coal mines:** the whole mines on simplified-extraction keep their own ventilation and request it as fans (91% of their electricity). The detailed chain's excavation and cutting are `no-split`: haulage and ventilation are services of their own there, so their electricity is the digging itself.
- **Requests per node:** an archetype that serves more than one sector (18, then 17) asks each sector's machine-drive nodes where it sits, limited by `at-node`; the split is the same everywhere, of the parts every serving sector has a node for. `build.py` counts the split-off electricity once. A serving sector with no machine-drive nodes stops the build.
- **New machine-drive nodes** for crude oil, hydrogen, and biofuels in the database's hierarchy, ahead of CIMS (option 1, Brad 2026-11-30). Their archetypes now split: upgraders, oil-sands extraction units, hydrogen plants, and liquid biofuel plants at the refining shares (proxy); the CO2-to-OME plants at the chemicals shares; the charcoal retort, wood pellet mill, and torrefaction plant at the forest-products shares.
- **Metal mining:** the mine's own ventilation, dewatering, drill air, and digging are now "no archetype", since no metal mine is split; concentrator units request their slurry pumps and flotation blowers (judged from BCS's separations) and mills their cyclone-feed pumps: units 27%, mills 4%. Pellet plants take the iron and steel shares (induration fans).
- **In-situ leaching:** its 236 GJ per t U (200 electricity) is the judgement of its energy note, high per tonne because uranium output is small. It has its own judged shares: 80% requested, 75% of it pumps.
- **No-split corrections** after the first build, where the electricity is heat or electrolysis: silicothermic magnesium (30 GJ/t, Magnetherm heating), the nickel matte refinery (electrowinning), heap leaching with SX-EW (electrowinning), the electrified calciner, and the isothermal melting furnace; earlier, the ladle furnace, microwave kiln, electrochemical binder, CO2-to-methanol, CO2-to-ethanol, CO2-to-Fischer-Tropsch, methane pyrolysis, the three heat-pump archetypes, and the produced-water evaporator and recycling.
- **Build of 2026-11-30 (10:38):** all checks pass; 959 machine-drive requests on 213 archetypes, 17 asking per node; 223.2 GJ of electricity per unit split out in all (summed across archetypes).
- **Review packages** rebuilt on 2026-11-30 from that build: all 14 packages, their Word documents, and the three zips. The methodology summary explains process units, sector machines, and no-split archetypes, the shares and their proxies, and requests per node.
- **Response to Navius** (`response_navius_2026-11-25.xlsx`, revised 2026-11-30): the energy-demand answer now says the machine-drive requests are built and how they work.

### Still open
- `reactor_catalytic-n2o` (3.5 GJ of electricity per t N2O) stays a process unit; if its electricity reheats the tail gas, it should be no-split.
- CIMS: remove the coal mine-ventilation node, and add the machine-drive nodes for crude oil, hydrogen, and biofuels.

