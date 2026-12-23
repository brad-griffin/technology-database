# Group 1 build plan: CIMS nodes no archetype serves (2026-12-02)

One row per node: `group-1-build-plan_2026-12-02.csv`. The 34 nodes come from group 1 of
`nodes-without-technologies_2026-12-02.csv`. Sources to get are in `source-intake/to-get.csv` (20 rows, cited by "group 1 plan 2026-12-02").

## Brad's rulings (2026-12-02)

- **Mixed by sector:** route archetypes for mining, crude, and gas; CIMS service ratios for light industrial.
- **Doubtful nodes:** propose build, merge, or remove for each one first, and wait for a ruling.
- **Thin nodes:** find new sources. Brad puts the documents in `primary-sources/`, then they're extracted and built.

## The 34 nodes by track

| Track | Nodes | Build now from data in hand | Waits on sources | Waits on a ruling |
| - | - | - | - | - |
| CIMS service ratios | 6 light-industrial products | (CIMS-side) | NRCan CEUD | none |
| Route archetypes | 9 mining, 2 onshore crude, 4 gas extraction | metal open pit, metal underground, crude heavy, crude light-medium onshore | potash (2), diamond (2), uranium (2), aggregate, gas (4) | uranium open pit (no operating mine) |
| Whole-platform archetype | crude offshore | none | C-NLOPB, GHGRP | accept a whole-platform archetype |
| Equipment archetypes | extraction, compaction, other diffuse venting, zinc roasting, titanium UGS, titanium roasting | extraction, other diffuse venting; zinc roaster capex (Cusano 2017 Table 13.14) | compaction, UGS, zinc roasting energy (Sinclair 2005) | titanium roasting (split the route, or remove) |
| Doubtful | kiln heat, asphalt, lubes, pulp washing, field gas compression, agricultural input | lubes | none | all six |

Kiln heat joined the doubtful list during the check: the heat-high-temp annotation keeps heat released inside a kiln with the kiln, so kiln-heat burner archetypes would double count unless every cement and lime kiln is restructured.

## Route archetypes: how they work

A route archetype has no equipment of its own (capital 0, as a "no purchase" archetype under the 2026-11-30 rule). It carries service requests per unit of its product (`reference/service-request.csv`):

- **Mining (per t ore):** mostly mass ratios. Extraction gets the tonnes moved (1 plus the strip ratio); haulage, crushing, milling, separation, and tailings get 1 t ore or the share that goes through them. Support services (dewatering pumps, ventilation fans, compressed air, HVAC, lighting) come as GJ per t ore. NRCan 2005 gives the open-pit figures per t material and per t ore, so the strip ratio follows from data in hand.
- **Crude (per m3 oil):** artificial lift, treating, produced water, field engines, and gathering pumping, from Petrinex volumes and Clearstone 2019 factors. Heavy-oil wells vent a lot of casing (annulus) gas. The crude sector has no venting node, so the heavy route would request `natural-gas.product.supply.venting.other-diffuse-venting`, where 14 held casing-gas recovery examples (ECCC 2025, Dunsky 2023, NCCP 1999) would sit. That cross-sector request needs Brad's agreement.
- **Gas (per 1000 m3):** metres drilled and frac energy per 1000 m3 of ultimate recovery, artificial lift, treating, field compression (compressor-drive engine and turbine), and venting and fugitive (t CH4).

Offshore crude has no service nodes under it, so a route can't request anything there. A whole-platform archetype (GBS and FPSO, with their own gas-turbine power and flaring) fits better.

## Proposals for the doubtful nodes (for Brad's ruling)

| Node | Recommendation | Why | Alternative |
| - | - | - | - |
| `industrial-minerals.service.kiln-heat` | Remove the node | Kiln heat is integral to the kiln (heat-high-temp annotation); fuel switching already sits in kiln variants and `archetype-alternative-carrier.csv` | Restructure every cement and lime kiln to request kiln heat, and build burner archetypes by fuel |
| `petroleum-refining…asphalt` | Remove the node; asphalt is a yield of vacuum distillation | Canadian asphalt is mostly vacuum residue, whose energy the distillation node already counts | Build an air-blowing archetype (a 2025 bitumen LCA puts oxidized bitumen about 16% above refined in GWP) |
| `petroleum-refining…lubes` | Build `extractor_lube-oil`, with electrified-furnace and hydrogen-fuel alternatives | Base-stock plants (e.g. Mississauga hydrocracking and isodewaxing) use real energy, and four held sources cover it (van Geene's base case would move off `reactor_hydroprocessing`) | Yield only |
| `pulp-and-paper.product.pulp.washing` | Remove the node | NRCan 2008 digester areas, the Canadian benchmark, include washing and screening | Split washing out of every digester and build `washer_brownstock` (Francis 2002, IEAGHG 2016) |
| `natural-gas.product.supply.gas-compression` | Remove the node; the gas routes request compressor-drive directly | The oil-and-gas-production annotation already treats field compression as a demand the compressor-drive nodes meet | Keep the node with a pass-through archetype |
| `biofuels.service.agricultural-input` | Remove the node; corn becomes a feedstock row with its cost sent to `CIMS.Generic Fuels.VOM` | Same as the 2026-10-27 alkali-activator ruling: cost only, sectors unlinked | Keep a zero-capital purchased-grain archetype at the node |

Titanium roasting also needs a ruling. `electric-arc-furnace_smelting-submerged-arc_pre-reduction` is a whole route on the smelting node and already includes pre-reduction. So either split it into a roasting kiln and a smelter (the one-framing-per-route rule), or remove the roasting node.

## Order of work

1. After the rulings: lubes, mining extraction, other diffuse venting, the two metal mining routes, and the two onshore crude routes, all from data in hand.
2. As sources arrive: potash routes and compaction (CFI 2004), diamond routes (MAC data), aggregate (DOE 2002 ch. 9), gas routes (Alberta Innovates 2022, CER well data), offshore (C-NLOPB, GHGRP), zinc roasting energy (Sinclair 2005; the capex is in Cusano 2017), and titanium UGS.
3. CIMS side: light-industrial service ratios (`cims/hierarchy-change-requests.md`), plus removals for the nodes Brad rules out.

## Rulings on the proposals (Brad 2026-12-02, evening)

- **Removed:** kiln heat, pulp washing, field gas compression (the gas routes request compressor-drive), and agricultural input (the node and the fermenters' corn request go, with no input cost).
- **Asphalt:** the node stays so production is recorded. It gets a zero-energy, zero-capital yield archetype; distillation keeps the energy.
- **Lubes:** build.
- **Titanium roasting:** left to Claude. Built as `kiln_ilmenite-roasting`, because Cardarelli 2007 confirms Sorel's oxidative roast of beneficiated hemo-ilmenite at 900-1000 degC ahead of magnetic separation and smelting. That roast is separate from the pre-reduction kiln inside the smelting route, so nothing is counted twice.
- **Offshore:** a whole-platform archetype. Production comes from C-NLOPB (2022-24, per field); emissions from the held GHGRP file.
- **Uranium:** no open-pit route. Underground stays (read as the open-pit question only).
- **Heavy crude venting:** open. Brad asked whether combined oil and gas services should be their own sector. Claude recommends mirrored crude-oil venting, fugitive, and flaring nodes instead, because the national inventory reports oil and gas separately.

## Built, 2026-12-02 (CIMS worktree `techdb-into-cims`, records in `data/technology_database/`; full build passes, 549 archetypes)

- **Removed from the database hierarchy (756 -> 751 nodes):** kiln heat, pulp washing, field gas compression, agricultural input (with the three fermenter corn requests), and open-pit uranium. Their annotation entries are gone too; the `feedstock` annotation is deleted. The CIMS-side request is in `cims/hierarchy-change-requests.md`.
- **`yield_asphalt`** on the asphalt node: zero capital, O&M, and energy (judgements).
- **`separator_lube-oil`** on the lubes node: DOE 1998, Worrell 2004 and 2015, and MIDDEN TC0383 (un-excluded; put per m3 with the crude density, as the other refining units). Energy 7.2 GJ/m3 (n 4, high 19.9 from MIDDEN); fuel is a fired-heat request (`supplied-heat.csv`); capex a judgement (about twice hydroprocessing). The electrified and hydrogen-fired MIDDEN cards are mapped to (none).
- **`kiln_ilmenite`** on the titanium roasting node: every value a judgement (3.7 GJ/t slag, mostly natural gas; capex 410 CAD per t/yr from the clay-calcination kiln times 2.4 t ore per t slag).
- **`compressor_casing-gas`** on other diffuse venting: 13 examples (Dunsky 2023, ECCC 2025, NCCP 1999), 95% reduction, capex and O&M judged from Dunsky's own per-site cost and abatement cost (11,300 CAD per t CH4/yr). `no-abatement_methane` and `flare_enclosed-combustor` also serve the node (ECCC's casing-gas combustor maps to the flare).
- **Records touched:** `archetype.csv`, `archetype-service.csv`, `source-example.csv`, `cims-hierarchy.csv`, `hierarchy-annotation.csv`, `reference/service-request.csv`, `reference/supplied-heat.csv`, `reference/heating-value-stream.csv`, `reference/excluded-row.csv`, `reference/machine-drive-request.csv`, `reference/conversion-factor.csv`, `fill/fill-judgement.csv`, `fill/equipment-class.csv`, `vocabulary/equipment.csv`, `vocabulary/discriminator.csv`. Nothing committed.

## Next

- **Needs a ruling:** split `mining.service.extraction` into open-pit and underground nodes, as mine haulage already is. NRCan 2005 gives about 1.5 kWh per t material for open-pit drilling, blasting, and loading against 8-26 kWh per t ore underground, so one competition can't hold both.
- **Needs the heavy-crude ruling:** the heavy route and any crude-oil venting nodes.
- **Ready to extract (sources in `source-intake/`):** potash routes and compaction (CFI 2004, DOE 2002 ch. 3), diamond routes (Diavik, Ekati, Gahcho Kue technical reports), uranium underground (Cameco 2019, CNSC 2021), gas extraction routes (Alberta Innovates 2022, ACS EST 2021, CER 2018 report), heavy crude (PTAC 2024, Alberta CHOPS ch. 1), aggregate (Moray 2005; DOE ch. 9 still missing), titanium UGS (Gueguin and Cardarelli 2007, CSTM 2020).
- **Still waiting on sources:** zinc roasting energy (Sinclair 2005), offshore (C-NLOPB 2022-24), light-industrial ratios (CEUD), diamond energy (MAC spreadsheet).

## Built, 2026-12-03 (full build passes, 553 archetypes; hierarchy 761 nodes)

- **Rulings (Brad 2026-12-03):** mirror the oil and gas services in crude oil; split mining extraction into open-pit and underground.
- **Crude-oil services mirrored:** `crude-oil.service.venting` (blowdowns, controls, other diffuse, other point), `.fugitive`, `.flaring`, and `.well-tests`; the 22 natural-gas archetype links copied across (liquid unloading left out, a gas-well practice). Annotations updated. CIMS request logged.
- **Extraction split:** `mining.service.extraction.open-pit` with `mine_open-pit-excavation` (drilling and loading 1.06 kWh per t ore, NRCan 2005; per t ore with waste included, as haulage) and `.underground` with `mine_underground-excavation` (drilling and mucking 15.7 kWh per t ore, NRCan 2005 midpoints). Blasting is explosives, left out of energy. CIMS request logged.
- **Metal routes:** `mine_open-pit-metal` and `mine_underground-metal` (per t ore) request excavation, haulage, crushing, milling, separation (0.15 and 0.08 t concentrate, judgement), tailings, pumps, and (underground) ventilation fans, in `reference/service-request.csv`; they hold only the support energy their steps leave out (NRCan 2005), and mine development as capital (judgement).
- **Sizes and lifetimes (Brad 2026-12-03: make them realistic):** the four mining archetypes are excluded from the sibling and end-use rules (`fill/fill-rule.csv`: est-sibling-lifetime, est-class-lifetime, proxy-class-lifetime, est-end-use-annual-output, est-sibling-annual-output), so judgements set them: open pit 10 Mt ore a year (2-30), underground 1.5 Mt (0.5-3); mine life 20 years (10-30); open-pit fleet 15 years (10-25), underground fleet 10 (7-15). Mine-air heating is not in the held sources.

- **Coal excavation (Brad 2026-12-03):** `mine_open-pit-coal-excavation` and `mine_underground-coal-cutting` excluded from the same rules and sized to the whole mines they split (5.0 Mt and 1.44 Mt a year, GEM Canadian mines); fleet lifetimes 20 years (15-30) and 12 years (8-20). The whole coal mines keep their 30-year mine life.
- **Zinc roasting:** Sinclair 2005 is unlikely; alternatives are EPA AP-42 section 12.7 (fluid-bed roasters need no added fuel once lit) and the 1978 federal study of a New Brunswick roast plant (RE22-386, with a fluidized-bed thermal balance).

## Next
- Crude routes (heavy with CHOPS casing gas, light-medium onshore) on the mirrored nodes, from Petrinex, Clearstone 2019, PTAC 2024, and Alberta CHOPS.
- Offshore whole-platform archetype from the C-NLOPB 2022-24 files and GHGRP.
- Gas routes (Alberta Innovates 2022, ACS EST 2021; CER 2026 production by type for weights).
- Potash, diamond, underground uranium, aggregate, titanium UGS, compaction from the downloaded sources.

## Light-industrial service ratios, 2026-12-03 (draft, CIMS side)

- CEUD Canada disaggregated tables (Brad 2026-12-03) cover all of Other Manufacturing (477.2 PJ in 2022) in 33 sub-industries: `reviews/light-industrial-ceud_2026-12-03.csv`.
- Mapping (Brad 2026-12-03): wood products to the existing wood-products node (calibration only); n.e.c. net of industrial minerals (GHGRP combustion, about 24 PJ and a judged 5,000 M CAD of GDP); fabricated metal and converted paper to furniture-printing-machinery; resin and synthetic rubber to rubber-plastics.
- Ratios per M 2017 CAD of GDP to steam, the seven heat sub-nodes, machine drive, HVAC heating and cooling, refrigeration, and lighting: `cims/model-changes/light-industrial-service-ratios_2026-12-03.csv` and `.md` (MECS 2018 end-use splits; heat sub-node splits and HVAC, refrigeration, and lighting conversions by judgement).

## Crude routes and offshore platforms, 2026-12-03 (full build passes, 557 archetypes; every crude-oil product node served)

- **`well_light-medium-oil`** (onshore light and medium, per m3 oil) from Petrinex group statistics 2022-24, Alberta and Saskatchewan crude batteries, oil-weighted: requests artificial lift 0.9 (judgement), treating 1, produced water 14.1 m3, battery venting 0.0024 t CH4 (crude other point venting), flaring 0.036 t CO2; holds 1.14 GJ/m3 of battery fuel gas the requested steps leave out (heating, solution-gas compression; the field-engines node holds diesel engines and motors, not gas engines). Saskatchewan heavy oil sits inside its crude batteries and widens the ranges.
- **`well_cold-heavy-oil`** (primary heavy and CHOPS) from Alberta cold bitumen batteries: lift 1, treating 1, water 1.70 m3, casing-gas venting 0.0010 t CH4 to the crude other diffuse venting node (volume-weighted; per-battery means up to 8.9 m3/m3, and field studies find CHOPS venting under-reported), flaring 0.027 t CO2; fuel 2.21 GJ/m3.
- Not requested: pneumatic controllers (taken as inside reported vented gas) and fugitive leaks (no held source per m3 of oil).
- **`platform_gbs`** (Hibernia, Hebron) and **`platform_fpso`** (SeaRose, Terra Nova, Bay du Nord) on the offshore node, from GHGRP emissions by source 2022-23 over C-NLOPB production: GBS 1.16 GJ/m3 (combustion 0.061 t CO2/m3), flaring 0.0115 t CO2 and 6e-5 t CH4 per m3. Every held FPSO year is a low-output year, so SeaRose's annual fuel and flaring are spread over a judged 5 Mm3 plateau (0.80 GJ/m3); at actual 2022-23 output it is about five times higher. Fuel 90% produced gas, 10% diesel by judgement. Capex and size by judgement (Hebron, Hibernia, Bay du Nord public figures). C-NLOPB is not yet registered as a source.

- **Saskatchewan split (Brad 2026-12-03):** Petrinex facility metrics carry Saskatchewan's heavy-crude battery subtypes (313, 325, 326, 327), so CER totals are not needed. Light-medium now uses Alberta crude batteries plus Saskatchewan subtypes 311 and 322 (41 Mm3/yr): water 11.8 m3, venting 0.0024 t CH4, flaring 0.040 t CO2, residual fuel 1.06 GJ per m3. Heavy now adds Saskatchewan heavy batteries to Alberta cold bitumen (17 Mm3/yr): water 9.0 m3 (Alberta 1.4-1.7 vs Saskatchewan waterfloods about 25), casing-gas venting 0.0027 t CH4, flaring 0.030 t CO2, fuel 2.08 GJ per m3.

## Built, 2026-12-03 (afternoon; full build passes, 562 archetypes)

- **Heavy oil split (Brad 2026-12-03: each province uses its own):** `well_cold-heavy-oil` is now Alberta primary and CHOPS (water 1.53 m3 per m3 oil, fuel 2.05 GJ); `well_heavy-oil-waterflood` is Saskatchewan (water 25.1, casing-gas venting 0.0063 t CH4, fuel 2.13 GJ). Both from Petrinex 2022-24, split by battery subtype.
- **Offshore with the extra C-NLOPB years:** gravity-based platforms from Hibernia and Hebron, 2019-24 (0.074 t CO2 per m3, 1.18 GJ per m3). FPSOs from Terra Nova and SeaRose, 2014-18, the last years both ran normally (0.209 t CO2 per m3, 3.0 GJ per m3, 2.2 Mm3 a year). The measured FPSO figure replaces the judged 5 Mm3 plateau. These are mature, declining fields, so a new FPSO such as Bay du Nord would likely come in lower. C-NLOPB is not yet registered as a source.
- **Gas extraction routes:** `well_conventional-gas`, `well_tight-gas`, `well_shale-gas`, and `well_coalbed-methane` (per 1000 m3 of raw gas). Each one requests drilling, completion, field compression (85% engines, 15% turbines), battery venting, flaring, and fugitive emissions. Each one holds 0.25 GJ of battery heating fuel.
  - Field operations come from Petrinex gas batteries plus 85% of gathering systems. Petrinex doesn't record the producing formation, so these figures are pooled across gas types: venting 0.0010 t CH4, flaring 0.0030 t CO2, and compression 0.279 GJ of shaft work per 1000 m3. Compression is scaled by judgement: x0.85 for tight and shale, x1.2 for conventional, and x1.6 for coalbed methane.
  - Drilling and completion come from BCER well data:

    | Type | Drilling (m per 1000 m3) | Completion (GJ of hydraulic work per 1000 m3) |
    | --- | --- | --- |
    | Montney tight | 0.027 | 0.0049 |
    | Shale | 0.028 | 0.021 |
    | Conventional (2000-08 wells) | 0.038 | 0.001 (judged) |
    | Coalbed methane | 0.10 (judged; no Alberta well data held) | 0.002 (judged) |

  - Fugitive emissions are a judgement from the Clearstone 2019 Alberta total (0.0004 t CH4).
  - Not requested: produced water (the natural-gas sector has no water node), liquid unloading, and completion flowback.
- **Still open:** register the intake sources (Task 9) and build the potash, diamond, uranium, aggregate, titanium UGS, and zinc roasting archetypes.

## Built, 2026-12-03 (evening): intake processed (full build passes, 572 archetypes)

**Sources registered** (each one has a targeted `_other-values` extraction, the document is in `primary-sources/`, and the manifests are updated in both repos):

- **Potash:** CFI 2004 (`cfi_2004_001`) and DOE 2002 chapter 3 (`doe_2002_002`).
- **Aggregate:** DOE 2002 chapter 9 (`doe_2002_003`) and Moray 2005 (`moray_2005_001`).
- **Diamonds:** MAC 2018 (`mac_2018_001`), the Diavik 2017 report (`yip-pollock_2017_001`), the Ekati 2023 report (`csa_2023_001`), and the Gahcho Kue 2024 report (`jds_2024_001`).
- **Uranium:** Cameco 2019 (`cameco_2019_001`).
- **Zinc roasting:** EPA AP-42 12.7 (`epa_1995_001`) and RPC 1978 (`rpc_1978_001`).
- **Titanium UGS:** Gueguin and Cardarelli 2007 (`gueguin-cardarelli_2007_001`) and CSTM 2020 (`cstm_2020_001`).
- **Gas and offshore:** CER 2026 gas production by type (`cer_2026_003`), Alberta Innovates 2022 (`alberta-innovates_2022_001`), and C-NLOPB, 38 field reports (`cnlopb_2026_001`).

**Moved to `background-no-data-extracted`** and logged in `background-register.csv`: PTAC 2024, Alberta CHOPS chapter 1, ACS EST 2021, the CER 2018 gas supplement, Roscoe Postle 2005, Dominion 2016, CNSC 2021, and StatCan 32-10-0077. The CEUD tables stay in `source-intake` because the light-industrial service ratios use them.

**Archetypes built:**

- **`mine_potash-conventional`** (per t K2O):
  - Holds CFI 2004's underground electricity (0.24 GJ).
  - Requests the mill (`flotation-cell_potash`, which includes drying and compaction), tailings, and mine-air heating (0.095 GJ of heat from the hvac heating node).
  - Doesn't request hard-rock excavation and hoisting: those would come to 0.46 GJ, more than CFI's 0.35 GJ for the whole underground.
- **`mine_potash-solution`:**
  - Anchored to the CFI solution average of about 1,310 kWh per t KCl.
  - Requests crystallization, drying, and compaction.
  - Holds 1.7 GJ for brine pumping and heating injection water.
- **`compactor_roll`:** 15 kWh per t, an engineering estimate.
- **`crusher_mining`:**
  - New, because no crusher archetype served `mining.service.crushing`. The metal routes requested crushing and only ore sorting could meet it.
  - 18 crusher examples that had been ruled "(none)" are mapped to it. The median comes out at 1.3 kWh per t.
- **`mine_aggregate-quarry`:**
  - Requests excavation and haulage (1.05 t), 1.7 crushing passes, and pumps.
  - Holds 8.8 MJ per t of support-fleet diesel.
- **`mine_diamond-open-pit` and `mine_diamond-underground`:**
  - Anchored to MAC measured site energy over ore processed: 0.69 GJ per t for open pit (Ekati 2009-14 and Diavik 2004-08) and 1.27 GJ per t for underground (Diavik 2015).
  - The requested steps are subtracted, including the diesel equivalent of their electricity.
- **`mine_uranium-underground`** (per t U):
  - Fuel from GHGRP 2017 CO2 for McArthur River and Key Lake, taken as propane: 160 GJ per t U.
  - Electricity is a judgement from the 17.6 MW peak demand: 135 GJ.
  - The mill is held on the route because the leaching node has only in-situ leaching.
- **`roaster_zinc-fluid-bed`** (per t Zn):
  - Includes the acid plant; electricity 0.5 GJ, an engineering estimate.
  - Steam export (about 4.5 GJ per t Zn) is recorded only as a secondary product.
  - The Cusano 2017 capex example is mapped to it.
- **`leaching-vessel_ugs`:** 12.3 GJ per t, an engineering estimate led by acid regeneration. No held source gives UGS energy.

**Gas route revisions:**

- The share of gathering-system flow from gas wells drops from 85% to 77%, because CER 2026 shows solution gas is about 23% of Alberta gas.
- Compression is now 0.260 GJ of shaft work per 1000 m3.
- The type factors are now 0.9 for tight and shale, 1.25 for conventional, and 1.6 for coalbed methane. They average 1.0 when weighted by 2023 production.
- Platform records now cite `cnlopb_2026_001`.

**Open:**

- Steam export from zinc roasters has no parameter.
- Correction: the mining hvac heating node is served by the cross-sector hvac heaters (wildcard links). The conventional potash route now requests its mine-air heating there; the diamond and uranium routes still hold it, because their sources don't separate it.
- Uranium electricity is a judgement.
- The generic haul-truck archetype likely overstates quarry haulage.

## Follow-up, 2026-12-03 (late)

- **Potash mill rebuilt (Brad: go ahead):** `flotation-cell_potash` now takes CFI 2004 surface figures (natural gas 1.29 and electricity 0.46 GJ per t K2O; 1.75 in total, sourced). The NCCP 1999 Table 9-12 row is excluded as a whole-site figure (CFI measures 1.31 GJ per t KCl for the whole conventional site, inside NCCP's 1-2). The mill now has a machine-drive row (process unit).
- **Coal milling removed (Brad):** `coal-mining.product.size-reduced-product.milling` is out of the hierarchy (760 nodes) and the annotations; CIMS request logged.
- **Light-industrial ratios:** MECS splits and the judged GDP netting approved.
- **Light-industrial heat (Brad 2026-12-03):** cleaning merged into process heating (hierarchy 758 nodes); the other heat sub-nodes stay.
- **Forming-pressing:** `press_electric-heated` added (electric thermal-oil heater, 1.07 GJ/t, by analogue with `press_hot-platen`).
- **Wood products:** service ratios (judged split from the CEUD fuel mix), not an archetype; `pulper_fibreboard-refiner` is now a reference.
- **Coal:** `simplified-production` removed; provinces with only historical production use the whole mines on `simplified-extraction`.
- **Provincial light-industrial ratios:** `cims/model-changes/light-industrial-service-ratios-provincial_2026-12-03.csv`, from StatCan 36-10-0711 GDP mix scaled to provincial CEUD totals (Saskatchewan scale 2.5, see the ratios note).
- **Saskatchewan ratio:** NAICS 3112 carved out of n.e.c. with GHGRP energy (to food); Saskatchewan's purchased steam (4.4 PJ) assumed to go to the ethanol plants and taken out (Brad). Saskatchewan's factor is 1.11 (was 2.51).
- **Off-road transport (Brad):** nodes added for mining, crude oil, light industrial, and coal mining (762 nodes), served by the six mobile-equipment archetypes. The aggregate quarry now requests its support fleet (it holds no energy), conventional potash requests underground service vehicles (CFI other fuels, 3%), and the light-industrial ratios request forklifts and yard vehicles from CEUD diesel and LPG.
- **Mobile equipment requests by judgement (Brad 2026-12-03):** crude routes request field vehicles from the crude off-road node (0.04, 0.10 for CHOPS, and 0.07 for Saskatchewan waterflood GJ of fuel per m3 oil, as mobile work at 25.65%); coal excavation requests its support fleet (open pit 0.08, underground 0.01 GJ of diesel per t coal); the diamond routes request theirs (open pit 0.11, underground 0.05 GJ per t ore), taken out of their held diesel (now 0.25 and 0.76 GJ per t).
