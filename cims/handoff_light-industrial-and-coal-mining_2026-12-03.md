# Handoff: building the light-industrial and coal-mining sectors in CIMS (2026-12-03)

For the Claude project that builds these two CIMS sectors from the technology database. The database side is done. This note says what it provides, what CIMS still has to supply, and the rulings behind it.

## Where things are

- **Records** (hand-edited): CIMS worktree `C:\_dev\cims\techdb-into-cims`, in `data/technology_database/`.
  - `cims-hierarchy.csv` (761 nodes) is the database's hierarchy. It's ahead of the CIMS master.
  - `archetype-service.csv` links archetypes to nodes.
  - `reference/service-request.csv` holds the requests one archetype makes of other nodes.
- **Build:** `PYTHONPATH=src python -m CIMS.data_processing.technology_database.build` writes `data/processed_data/technology_database/`.
  - Key outputs: `archetype-parameter.csv` (capex, lifetime, energy, emissions, levelized cost), `archetype-service-request.csv` (requests, plus the steam and machine-drive splits), `archetype-application.csv`, and `cims-hierarchy_technology.csv`.
- **CIMS-side inputs the database can't hold:** in `C:\_dev\tech_data\cims\`.
  - `model-changes/light-industrial-service-ratios_2026-12-03.csv` and `.md`: national ratios and the method.
  - `model-changes/light-industrial-service-ratios-provincial_2026-12-03.csv`: one row per province, product, and service.
  - `hierarchy-change-requests.md`: every hierarchy change CIMS must adopt, each with its ruling.
- **Plan and history:** `C:\_dev\tech_data\reviews\group-1-build-plan_2026-12-02.md`. The claude.ai project "cims_industrial-heat-database" has a summary in `claude/group-1-build-plan-2026-12-02.md`.

## Hierarchy changes CIMS must adopt for these sectors

All are applied in the database's `cims-hierarchy.csv` and logged in `hierarchy-change-requests.md`.

**Light industrial:**
- **Heat by operation:** `light-industrial.service.heat` has six children: `drying`, `process-heating`, `baking-frying-roasting`, `forming-pressing`, `metal-melting`, and `heat-treatment`. Each is measured in GJ of process heat (ruling E2, 2026-10-22).
  - `heat.cleaning` is merged into `process-heating` (Brad 2026-12-03).
- **New node:** `light-industrial.service.off-road-transport`, in GJ of mobile work (Brad 2026-12-03).
- **Wood products:** `light-industrial.product.wood-products` takes service ratios like the other six products. No archetype serves it now (Brad 2026-12-03).

**Coal mining:**
- **Removed:**
  - `coal-mining.product.raw-product.mine-ventilation`: ventilation goes to `coal-mining.service.machine-drive.fans-and-blowers` (Brad 2026-11-29).
  - `coal-mining.product.size-reduced-product.milling`: no archetype mills coal (Brad 2026-12-03).
  - `coal-mining.product.simplified-production` (Brad 2026-12-03).
- **Added:**
  - `coal-mining.product.raw-product.mine-methane`, in t CH4 (node split, 2026-10-22).
  - `coal-mining.service.off-road-transport`, in GJ of mobile work (Brad 2026-12-03).
  - The five machine-drive nodes: compressed air, fans and blowers, materials handling, materials processing, and pumps. Process archetypes request them as a split of their own electricity, so CIMS calibrates those nodes only on the rest (the 2026-11-27 scope rule).

## Light industrial: what to do in CIMS

1. **The seven product nodes request services directly**, from the ratio files.
   - **Units:** quantities are per million 2017 CAD of GDP.
   - **Services:** steam, machine drive, HVAC heating and cooling, refrigeration, lighting (Mlm-h), off-road transport (GJ of mobile work), and the heat sub-nodes (GJ of process heat).
   - **Not-requested share:** each file gives the share of each product's energy that no service represents (electrochemical, facility support, other). That share has to be calibrated or carried as a residual.
2. **Use the provincial file for provinces.**
   - Each row combines Canada sub-industry intensities with the province's GDP mix (StatCan 36-10-0711, chained 2017 dollars, 2018–22).
   - It's then scaled to the region's CEUD Other Manufacturing total.
   - Scale factors: Atlantic 1.15, Quebec 0.97, Ontario 0.88, Manitoba 1.24, Saskatchewan 1.11, Alberta 1.05, BC and territories 1.26.
   - The Atlantic provinces share one factor, and so do BC and the territories.
3. **Rulings behind the ratios (Brad 2026-12-03):**
   - **CEUD mapping:**
     - Wood products to the wood-products node.
     - Converted paper and fabricated metal to furniture-printing-and-machinery.
     - Resin and synthetic rubber to rubber-and-plastics.
     - n.e.c. to electronics-and-other.
   - **Netting:** industrial minerals are netted out of n.e.c. (24 PJ and a judged 5,000 M CAD of GDP, approved).
   - **Proxy:** the US 2018 end-use splits (MECS) are used as a proxy (approved).
   - **Wood products:** a judged split from the CEUD fuel mix, with no steam request. Its kilns, dryers, and presses buy their own steam.
   - **Grain and oilseed milling (NAICS 3112):** carved out of n.e.c., using GHGRP facility energy, and put under food-tobacco-and-beverage. This is Claude's choice, flagged to Brad.
   - **Saskatchewan's purchased steam** (4.4 PJ a year in CEUD "Other") is assumed to go to the ethanol plants. It's taken out of Saskatchewan's light-industrial total; the ethanol plants are in the biofuels sector.
   - **Heat sub-node splits per product:** judgement, listed in the ratios note.
4. **Service nodes and their archetypes (counts include the cross-sector archetypes):**

| Node | Archetypes |
| --- | --- |
| Drying | 11 |
| Process heating | 7 (includes the two clean-in-place systems) |
| Baking-frying-roasting | 3 |
| Forming-pressing | 2 (`press_hot-platen`, biomass; `press_electric-heated`, judgement) |
| Metal melting | 8 |
| Heat treatment | 2 |
| Steam | 23 |
| Machine drive (one node in light industrial) | 4 |
| HVAC heating | 5 |
| HVAC cooling | 2 |
| Refrigeration | 3 |
| Lighting | 7 |
| Off-road transport | 6 (`mobile-equipment_*`) |

   - The fuel-blend nodes have no archetypes by design.

## Coal mining: what to do in CIMS

- **The product chain** (raw product, then crushing, then coal preparation) is CIMS structure. The database supplies technologies at each node.
- **Detailed chain:**
  - **Extraction** (`coal-mining.product.raw-product.extraction`): `mine_open-pit-coal-excavation` and `mine_underground-coal-cutting`. Both are "no-split" for machine drive: their electricity is the digging itself. They request:

| Request | Open pit | Underground |
| --- | --- | --- |
| Mine methane (t CH4 per t coal) | 0.00021 | 0.0072 |
| Haulage (t moved per t coal) | 10, judgement (Alberta thermal about 3–6, BC metallurgical about 10–20) | 1.15, judgement |
| Off-road transport (GJ of mobile work per t coal) | 0.021, judgement | 0.003, judgement |
| Ventilation fans (GJ of useful output per t coal) | none | 0.018, BCS 2007 |

  - **Other nodes:**
    - Haulage: 6 archetypes.
    - Crushing: `crusher_mining` (new 2026-12-03, sourced) and ore sorting.
    - Washing: 1 archetype (`separator_gravity-magnetic`), so there's no competition.
    - Drying: 2 archetypes.
    - Tailings: 2 archetypes.
    - Mine methane: 3 options (no abatement, VAM oxidizer, drainage).
- **Simplified chain** (`coal-mining.product.simplified-extraction`): `mine_open-pit-coal` and `mine_underground-coal`, whole mines that carry their own methane (0.0012 and 0.0062 t CH4 per t).
  - Brad's plan: use these for provinces with only historical coal production and none after the calibration period, so their base-year mines retire with no new choices.
  - Provinces with current production (BC, Alberta, Saskatchewan) use the detailed chain. Each province uses one chain, never both.
  - The whole mines can't take the methane abatement options. That's acceptable for retiring stock only.
- **What CIMS still needs:**
  - Base-year output by province and chain.
  - Fan requests for any underground output that doesn't come through `mine_underground-coal-cutting`.
  - Calibration of the machine-drive nodes on the electricity left after the archetypes' own splits.

## Data quality to keep in mind

- **Coal:** extraction, washing, the two whole mines, and the three methane options have energy values graded guess. The haulage, off-road, and open-pit requests are judgements.
- **Light industrial:** both forming-pressing archetypes are judgements. The wood-products split and the off-road requests are judged from the CEUD fuel mix (diesel at 25.65% efficiency, 70% of propane at 18.5%).

## Cross-project blockers (from the shared context, not this database)

- CIMS staging fails `validate_files`: 87 techs have `dic_initial` but no `dic_class`, and 7 market-share limits name a class no tech belongs to. This blocks Reference runs.
- The machine-drive recalibration, the hierarchy renames, and `sector_map.csv` all wait on CIMS adopting the database hierarchy (Phase 3a in `C:\_dev\data-reorganization-plan.md`).
