# Hierarchy change requests

The one standing list of what the database asks of the CIMS hierarchy
(`database/harmonized/records/cims-hierarchy.csv`) and of the CIMS model inputs. Add a
request here when a record needs a node the hierarchy does not have. Remove it once
the hierarchy snapshot has it and the build passes.

Defects in the CIMS model inputs themselves (wrong units, broken request chains) are listed in
[cims-to-fix.md](to-fix.md).

The harmonization proposal of 2026-09-16 to 09-22 is applied to the snapshot
(`archive/decisions/2026-09-16_cims-hierarchy-harmonization.md`, revision 6). That
includes every node requested so far:

- `iron-and-steel.service.coke`, and `hot-metal` and `direct-reduced-iron`;
- `direct-air-capture.product.co2-removal`;
- `mining.service.on-site-power`;
- `crude-oil.product.transmission`;
- `crude-oil.service.produced-water`;
- `pulp-and-paper.service.effluent-treatment`;
- `industrial-minerals.product.ceramics.dryer` and `product.gypsum`;
- `chemicals.product.nitric-acid`;
- `biofuels.service.ccs.concentrated`, for fermentation CO2;
- the shared `general-services/industrial/` data folders for HVAC and lighting (G1).

## Open: hierarchy

| Request | Why | Raised |
| - | - | - |
| Rename `<sector>.<sector>.service.fuel-blend.methane` to `fuel-blend.pipeline-gas`, with its `data/service-technology-map/general-services/fuel-blend/pipeline-gas` folder: APPLIED 2026-12-04 to the CIMS records (`data/config/technology-database/cims-hierarchy.csv`, branch `industrial-hierarchy`, commit `b72d41c1`), in all 20 sectors that had the node, plus the fuel-blend annotation and the pulp-and-paper biogas credit in `reference/service-request.csv` | The grid blend can hold hydrogen as well as natural gas, renewable natural gas, and synthetic methane, so "methane" misnames it (Brad 2026-12-04, IA26). Archetypes in every sector request the blend node, not natural gas, so scenarios can blend non-fossil gas (IA15). | 2026-12-04 |
| Replace the sector-level `<sector>.<sector>.service.fuel-blend.*` nodes with regional market nodes `CIMS.CAN.<R>.fuel-blend.<market>.<fuel>`: industrial {pipeline-gas, diesel, gasoline if used}, buildings {pipeline-gas}, transportation {pipeline-gas, diesel, gasoline}, agriculture {pipeline-gas, diesel, gasoline} | IA26 revised (Brad 2026-12-04): blend nodes by fuel market, under the region, replacing per-sector nodes and the shared `Fuel Blends.*` nodes. They must stay demand-side service nodes (not supply, no aggregation rows) so quantities and emissions reach the requesting sectors, not the region (CIMS plan step 15m). The 45 sector-level nodes (section 5) map to these; `.still-gas` and `.process-gas` stay with their sectors, since they are internal by-product fuels. | 2026-12-04 |
| `<sector>.commercial.data-centres` (or the commercial hierarchy's equivalent) | Data centres go in commercial, not light industrial (Brad 2026-12-04): data processing and hosting (NAICS 518) is a services industry. Needs an activity measure (IT load in MW, or GWh) and its own archetypes (servers, cooling, UPS). | 2026-12-04 |
| Machine-drive nodes for `crude-oil` and `hydrogen`: APPLIED 2026-11-30 to records/cims-hierarchy.csv, ahead of CIMS: `<sector>.crude-oil.service.machine-drive` and `<sector>.hydrogen.service.machine-drive`, each with `.pumps`, `.fans-and-blowers`, `.compressed-air`, `.materials-handling`, and `.materials-processing` (the shared `general-services/machine-drive` folders) | Process archetypes now split their pumps, fans, compressed air, and handling out of their electricity and request them from their sector's machine-drive nodes (`pipeline/machine_drive.py`). Upgraders, oil-sands extraction units, and hydrogen plants had no nodes to ask, and archetypes that serve refining as well as crude oil or hydrogen (the reformers, hydroprocessing, coking, and tailings) had their electricity cut everywhere but could request it only in refining (Brad 2026-11-30, option 1). CIMS needs the same branches, and the CIMS techs at those nodes need the requests. Biofuels still has no machine-drive nodes, so its 18 archetypes are not split. | 2026-11-30 |
| Node alignment follow-up (2026-11-05): APPLIED to records/cims-hierarchy.csv, ahead of CIMS: `crude-oil.service.direct-heat`, and a `compression` node under each `transmission.co2-pipeline-and-storage.<route>` | The upgrading units buy fired heat, as refining units do; the CO2 pipeline is pipe only and asks the compression node to compress and dry each tonne it carries. CIMS needs the same branches and `data/service-technology-map/` folders. | 2026-11-05 |
| Node alignment (2026-11-05): APPLIED to records/cims-hierarchy.csv, ahead of CIMS: `pulp-and-paper.service.ccs` and `.ccs.diffuse`; `industrial-minerals.service.ccs.concentrated` and `industrial-minerals.service.oxygen`; `direct-air-capture.service.heat`; `natural-gas.product.distribution.fugitive` | Pulp-and-paper capture variants (recovery boiler, lime kiln) had no capture node to request. Oxy-fuel and calcium-looping kilns send a concentrated stream (option B, Brad 2026-11-05). Oxy-fuel glass furnaces buy oxygen. Solid-sorbent direct air capture buys low-temperature heat. Distribution-only leak measures (liners, automatic shut-off) apply to distribution leaks only. CIMS needs the same branches and `data/service-technology-map/` folders. | 2026-11-05 |
| Sector renames: APPLIED 2026-11-04 to records/cims-hierarchy.csv, ahead of CIMS: `petroleum-crude` to `crude-oil`, `metal-smelting` to `non-ferrous-metals`, `transportation-passenger` to `passenger-transportation`, and `transportation-freight` to `freight-transportation` (branches and data folders) | The names match the documentation's chapter titles (Crude Oil, Non-Ferrous Metals, Passenger Transportation, and Freight Transportation). CIMS needs the same branches and `data/service-technology-map/` folders, and the model's display names should follow, along with `Chemical Products` becoming `Chemicals`. | 2026-11-04 |
| Lighting nodes (`<sector>.*.service.lighting`): service unit lumen-hours (Mlm-h) instead of GJ, and each split into general lighting and high-bay lighting | The lighting archetypes deliver Mlm-h (ruling 2026-10-14) so that a service request stays the same whichever lamp meets it; end uses request general or high-bay light (light industrial by end-use type). General: lighting_fluorescent-t12, -t8, lighting_led; high bay: lighting_hid, lighting_fluorescent-high-bay, lighting_led-high-bay; lighting_led-controls in both. Base-year requests: lighting electricity x stock efficacy / output. | 2026-10-14 |
| A node for ferroalloys and silicon metal under `non-ferrous-metals` | Electric smelting of them has no CIMS node; only titanium slag does. | 2026-09-16 |
| Food and beverage process steps under `light-industrial` | CIMS has the aggregate demand only. Heat, refrigeration and drive are carried by the light-industrial services. | 2026-09-16 |
| Mine air heating as its own service, or a documented home: SETTLED | Mine-air heating sits with the HVAC heaters (`hvac-heater_fuel-fired` absorbed the fired mine-air heater 2026-10-05; `resistance-heater_hvac` covers electric mine-air heating), so it no longer needs the ventilation node (Brad 2026-11-29). | 2026-09-16 |
| A synthetic-fuels node (coal-to-SNG, coal-to-liquids, gas-to-liquids): ADDED 2026-10-09 as `petroleum-refining.product.synthetic-fuels` at the modeller's request, ahead of CIMS | `gasifier_coal-to-liquids` and `reactor_gas-to-liquids` are linked provisionally to crude distillation. `gasifier_coal-methanation` was taken off the hierarchy 2026-09-30 (no connection). | 2026-09-23 |
| A coal-mine methane node under `coal-mining`: ADDED 2026-10-22 as `coal-mining.product.raw-product.mine-methane` (node split), ahead of CIMS | Drainage, the VAM oxidiser and no-abatement now sit there; coal extraction requests it. | 2026-09-23 |
| Urea and fertilizer nodes under `chemicals` (`chemicals.product.urea`, `chemicals.product.fertilizer`) | ADDED to records/cims-hierarchy.csv 2026-09-30 at the modeller's request, ahead of CIMS. `reactor_urea-synthesis` serves `urea` (it consumes ammonia-plant CO2); `fertilizer` holds the other fertilizers (ammonium nitrate, UAN, ammonium phosphates and sulphate) and no archetype serves it yet. CIMS needs the same nodes. | 2026-09-25 |
| A fluid catalytic cracking node under `petroleum-refining` | The three FCC archetypes sit on `cracked-gas-oil.hydrocracking`, the nearest catalytic gas-oil conversion (2026-09-30). | 2026-09-30 |
| Waste incineration in the waste sector: `incinerator_waste-to-energy` as the alternative to landfilling on `waste.product.large-sites`, `medium-sites`, and `small-sites` | Set aside for now (Brad 2026-11-26, S198); it could come into CIMS later if CIMS models waste diverted from landfill. The archetype is per t waste treated, with heat and electricity as secondary products. | 2026-11-26 |
| A gaseous synthetic-fuels node | The synthetic-fuels node is for liquid fuels (Brad 2026-11-26, S198). `gasifier_coal-methanation` (coal SNG) and `reactor_co2-to-dme` are set aside as references until a node takes a gaseous synthetic fuel. | 2026-11-26 |
| A CO2 capture node for metal smelting (`non-ferrous-metals.service.ccs.concentrated`/`.diffuse`) | ADDED to records/cims-hierarchy.csv 2026-09-26 at the modeller's request, ahead of CIMS: the capture units now serve it through the `<sector>.*.service.ccs.*` links, and the alumina and smelter capture hosts (`digester_bayer_ccs-diffuse`, `electrolysis-cell_prebaked-anode_ccs-diffuse`) stay on their host nodes. CIMS needs the same node. | 2026-09-26 |
| On-site power nodes beyond mining (cement, iron and steel, glass, refining, chemicals, pulp and paper, metal smelting) | Waste-heat power (`steam-turbine_waste-heat`) should be available wherever it is feasible, but `mining.service.on-site-power` is the only on-site power node; the archetype cannot be offered elsewhere until the nodes exist. | 2026-09-26 |
| On-site power for offshore platforms (`crude-oil`) | The other candidate beside `mining.service.on-site-power`. Oil-sands cogeneration is CHP and stays on steam. | 2026-09-16 |
| Oil sands tailings: ADDED 2026-10-09 as `crude-oil.service.tailings-disposal`, ahead of CIMS | `separator_dry-stack-tailings` serves it per t tailings (it also serves the mining tailings nodes). | 2026-10-09 |
| Crude pipeline pumping: ADDED 2026-10-29 as `crude-oil.service.pumping`, ahead of CIMS | The crude pipeline (`pipeline_crude-oil`, pipe only) requests pumping as the gas transmission pipeline requests compression from the compressor-drive nodes; `pump_electric-station` and its efficiency variant serve it per m3 pumped 1000 km. CIMS would need the crude transmission node to request this service. | 2026-10-29 |
| A mine-water treatment node (coal and metal mining) | `separator_mine-water-treatment` is per m3 of water and was taken off tailings disposal (2026-10-09); it has no node. | 2026-10-09 |
| A mine ventilation node under `mining` (metal mines): WITHDRAWN 2026-11-29 | Superseded by the request below: mine ventilation is requested from `machine-drive.fans-and-blowers` in both mining sectors. | 2026-10-09 |
| Remove `coal-mining.product.raw-product.mine-ventilation`, and its `data/service-technology-map/coal-mining/product/raw-product/mine-ventilation` folder, from the CIMS hierarchy and model inputs (APPLIED 2026-12-03 to records/cims-hierarchy.csv, ahead of CIMS); the raw-product node then asks `coal-mining.service.machine-drive.fans-and-blowers` for its ventilation instead, and coal mining is recalibrated | Brad 2026-11-29: mine ventilation is a fan system like any other, so it is requested from the sector's fans node, as every other sector requests its fans (metal mining already has no ventilation node). The node now holds only `fan_mine-ventilation`: its air heating moved to the HVAC heaters, and ventilation on demand to the HVAC demand-controlled variant (2026-09-23). The raw-product request in useful fan output per t of coal is fan_mine-ventilation's electricity per t x the fan system's efficiency (fan_system). Database side, done: `fan_mine-ventilation` no longer serves the node (it is per t ore, so it cannot serve the fans node, and stays as a reference with no connection); the whole mines on simplified-extraction keep their own ventilation and request it as fans through the machine-drive split; the detailed chain's excavation and cutting split nothing. Until CIMS changes, the node shows under *Nodes no archetype serves*. | 2026-11-29 |
| Check `chemicals.product.petrochemicals.intermediate-production` | A catch-all node: distillation, depolymerization, ethylene oxide and PDH make different products, so costs per t are not comparable across its technologies. | 2026-10-09 |
| A sulphur-recovery basis | `gas-treatment-unit_sulphur-recovery` is per t sulphur on nodes that provide m3 of gas or of RPP; converting needs the H2S content per m3, which no example gives. | 2026-10-09 |
| `natural-gas.product.supply.formation-co2` provides t CO2 | Its amine-sweetening archetypes are per m3 of gas processed; converting needs the CO2 content per m3. | 2026-10-09 |
| `natural-gas.product.transmission` and `.distribution` provide 1000 m3 | `turboexpander_pressure-let-down` produces electricity (its primary product); in CIMS it would be a negative electricity request on a let-down step rather than a provider of gas transport. | 2026-10-09 |
| Light industrial | Products are in M$ of GDP; the heat-node and food-node unit changes from the 2026-10-09 review are deferred (modeller). | 2026-10-09 |
| Confirm `industrial-minerals.product.ceramics` warrants its own branch in every province | Check against NRCan's NAICS 3271 industrial energy series. | 2026-09-18 |
| A smelter acid-plant service: ADDED 2026-10-27 as `non-ferrous-metals.service.acid-plant` (S95), ahead of CIMS | The copper smelting and converting archetypes now hold their furnace sections only; the acid plant (about 30% of smelter capex, Schlesinger 2011 Table 22.6) is `reactor_sulphuric-acid-metallurgical`, per t sulphuric acid. CIMS needs the node, and the smelting and converting techs need a request of about 2.5-4.0 t acid per t copper. | 2026-10-27 |
| A calcination sub-node under the alumina node (`non-ferrous-metals.product.aluminum.primary-aluminum.alumina.calcination`), with the digester narrowed to digestion and precipitation | `digester_bayer` holds the whole Bayer refinery per t alumina, calcination included (NM003, 2026-10-13), while `calciner_gas-suspension`, `calciner_gas-suspension_ccs-diffuse`, `calciner_electric` and `calciner_hydrogen-fired` sit on the same node; a calciner cannot make alumina from bauxite, so it needs its own service (user 2026-10-14) | 2026-10-14 |

## Applied ahead of CIMS, 2026-10-22 and 23 (node split and petrochemicals)

These are in `records/cims-hierarchy.csv` at the modeller's request (one competition per node: alternatives,
not steps). CIMS needs the same nodes, and the parent nodes need techs that request the new services. The full
log is `database/reviews/node-split-review_2026-10-22.csv`; the summary is in the project note node-split-2026-10-22.

| Change | Nodes |
| - | - |
| CO2 transport split from storage | `<root>.transmission.co2-pipeline-and-storage.<route>.pipeline` and `.storage` (7 routes) |
| N2O abatement and distillation as chemical services | `chemicals.service.n2o-abatement`, `chemicals.service.distillation` |
| Petrochemicals regrouped for Canada (renamed) | `petrochemicals.olefins` (was steam-cracking; now with PDH), `.aromatics` (was btx-reforming), `.polymers` (was all-polymerization), `.derivatives` (was intermediate-production) |
| Cement binder split from grinding | `industrial-minerals.product.cement.binder` |
| Steel finishing steps | `continuous-cast.annealing-and-coating.annealing` and `.coating`; `continuous-cast.pickling` |
| Alumina steps | `alumina.digestion`, `alumina.calcination` |
| Converting split from smelting | `copper.pyrometallurgy.converting`, `nickel.pyrometallurgy.converting` |
| Gas processing steps (acid gas removal is `formation-co2`) | `processing.dehydration`, `.sulphur-recovery`, `.ngl-recovery` |
| Well completion (frac fleets, per GJ of hydraulic work) | `natural-gas.product.supply.completion`, `crude-oil.product.completion` |
| Production services requested by the extraction nodes | `natural-gas.service.artificial-lift` and `.treating`; `crude-oil.service.artificial-lift` and `.treating` |
| Oil sands mining steps | `bitumen.mining.extraction`, `.froth-treatment`; `bitumen.upgrading.primary`, `.secondary` |
| Pulp mill effluent steps | `effluent-treatment.primary`, `.secondary` |
| Light-industrial heat by operation (GJ of process heat) | `light-industrial.service.heat.drying`, `.process-heating`, `.cleaning`, `.baking-frying-roasting`, `.forming-pressing`, `.metal-melting`, `.heat-treatment` |
| Solid biofuels | `biofuels.product.solid-biofuel` |
| Coal-mine methane | `coal-mining.product.raw-product.mine-methane` |
| Magnesium cover gas (2026-11-06, node alignment NF25) | `non-ferrous-metals.product.magnesium.cover-gas`, in t SF6; requested by magnesium electrolysis and thermal reduction. Replaces the casting SF6 factors in the Alberta and Ontario files |
| HVAC nodes renamed (2026-10-23), every sector including commercial | `service.hvac.space-heating` -> `service.hvac.heating`, `service.hvac.space-cooling` -> `service.hvac.cooling` (commercial `space-heating_cold` and `_marine` -> `heating_cold` and `heating_marine`) |
| Ammonia and methanol as separate products (2026-10-23) | `chemicals.product.ammonia-methanol` removed; `.ammonia` and `.methanol` -> `chemicals.product.ammonia` and `chemicals.product.methanol` |

## Open: CIMS model inputs (for the comparison stage)

| Item | Detail |
| - | - |
| Smelter acid plant (S95, 2026-10-27) | Add `non-ferrous-metals.service.acid-plant` (t sulphuric acid) and give the copper smelting and converting techs a service_request to it: 3.25 t acid per t copper (range 2.5-4.0; factor `cf-acid-per-copper-schlesinger`, Schlesinger 2011). Its technology is `reactor_sulphuric-acid-metallurgical`. Not yet applied to the model inputs. |
| `industrial-minerals.service.kiln-heat` | Most lime kilns request their fuel directly rather than this service. Revisit the service requests when the sector is reviewed. |
| CCS cost sets | `service.ccs.concentrated` and `.diffuse` need their own cost sets. CIMS priced one CCS service per sector. |
| Remove `industrial-minerals.service.kiln-heat`, `pulp-and-paper.product.pulp.washing`, `natural-gas.product.supply.gas-compression`, `biofuels.service.agricultural-input`, and `mining.product.uranium.open-pit` from the CIMS hierarchy and model inputs | Brad 2026-12-02 (group 1 plan, `reviews/group-1-build-plan_2026-12-02.md`): kiln heat is integral to the kilns; NRCan 2008 digester areas include washing; field compression is met by the compressor-drive nodes, which the gas extraction routes will request directly; the fermenters' corn has no input cost; no Canadian open-pit uranium mine operates. Asphalt stays (production is recorded) with a zero-energy yield archetype. | 2026-12-02 |
| Add crude-oil venting, fugitive, flaring, and well-test services: `<sector>.crude-oil.service.venting` with `.blowdowns`, `.controls`, `.other-diffuse-venting`, and `.other-point-venting`, plus `.fugitive`, `.flaring`, and `.well-tests`. APPLIED 2026-12-03 to records/cims-hierarchy.csv, ahead of CIMS | Brad 2026-12-03: mirror the oil and gas services in crude oil rather than make a combined upstream sector, so oil and gas methane stay apart as the national inventory reports them. The natural-gas archetypes serve both (22 links mirrored). Liquid unloading is left out (a gas-well practice). The crude production routes request these per m3 of oil. | 2026-12-03 |
| Split `<sector>.mining.service.extraction` into `.open-pit` and `.underground`. APPLIED 2026-12-03 to records/cims-hierarchy.csv, ahead of CIMS | Brad 2026-12-03, as mine haulage is split: NRCan 2005 puts open-pit drilling and loading at about 1 kWh per t ore and underground drilling and mucking at 8-24 kWh per t ore, so one competition cannot hold both. New archetypes `mine_open-pit-excavation` and `mine_underground-excavation`; the metal routes request them. CIMS needs the same two nodes under each Raw Product. | 2026-12-03 |
| Province-specific heavy oil archetypes at `<sector>.crude-oil.product.heavy` | Alberta uses `well_cold-heavy-oil` (primary and CHOPS), and Saskatchewan uses `well_heavy-oil-waterflood`. Set each province's technology list to its own archetype (Brad 2026-12-03). |
| Gas extraction routes | `well_conventional-gas`, `well_tight-gas`, `well_shale-gas`, and `well_coalbed-methane` serve the four `<sector>.natural-gas.product.supply.extraction` leaves (per 1000 m3 of raw gas). They request `<sector>.natural-gas.service.compressor-drive.engine` and `.turbine` for field compression, replacing the removed gas-compression node (2026-12-03). |
| Zinc roaster steam credit | `roaster_zinc-fluid-bed` exports about 4.5 GJ of steam per t Zn to the leach. The technology database has no parameter for exported heat, so CIMS should credit it in the zinc hydrometallurgy service (2026-12-03). |
| Remove `<sector>.coal-mining.product.size-reduced-product.milling` and its `data/service-technology-map/coal-mining/product/size-reduced-product/milling` folder from the CIMS hierarchy and model inputs. APPLIED 2026-12-03 to records/cims-hierarchy.csv, ahead of CIMS | Brad 2026-12-03: no archetype mills coal, and power plants pulverize their own coal. |
| Merge `<sector>.light-industrial.service.heat.cleaning` into `.heat.process-heating`, and remove its folder. APPLIED 2026-12-03 to records/cims-hierarchy.csv, ahead of CIMS | Brad 2026-12-03: clean-in-place and process heating both heat liquids with steam or hot water at 60-90 degC; the cleaning archetypes now serve process heating, and the light-industrial ratios fold cleaning into process heating. |
| Remove `<sector>.coal-mining.product.simplified-production` and its folder. APPLIED 2026-12-03 to records/cims-hierarchy.csv, ahead of CIMS | Brad 2026-12-03: provinces with only historical coal production use the whole-mine archetypes on `simplified-extraction`; the empty production node is not needed. |
| `<sector>.light-industrial.product.wood-products` takes CIMS service ratios | Brad 2026-12-03: the node covers all wood products; it now requests drying, forming-pressing, and process heat, machine drive, HVAC, and lighting per M 2017 CAD of GDP (`cims/model-changes/light-industrial-service-ratios_2026-12-03.csv`, with provincial ratios in `-provincial_2026-12-03.csv`). `pulper_fibreboard-refiner` is a reference with no connection. |
| Add `<sector>.mining.service.off-road-transport`, `<sector>.crude-oil.service.off-road-transport`, `<sector>.light-industrial.service.off-road-transport`, and `<sector>.coal-mining.service.off-road-transport` (GJ of mobile work). APPLIED 2026-12-03 to records/cims-hierarchy.csv, ahead of CIMS | Brad 2026-12-03: CEUD 2018-22 puts 144 PJ of diesel and 56 PJ of propane in mining and oil and gas and about 15 PJ in other manufacturing; the six mobile-equipment archetypes serve the new nodes. The aggregate quarry and conventional potash routes request their support fleets there; the light-industrial ratios request forklifts and yard vehicles; crude routes, coal excavation, and the diamond routes request them by judgement (2026-12-03). |
| Magnesium SF6 | The casting SF6 factors are in the Alberta and Ontario files only. Quebec, British Columbia and Manitoba carry demand with no factor. |
| Titanium slag | `non-ferrous-metals.product.titanium-slag` has no demand series. |

## Changes to make in the CIMS model inputs

Designs that live in `records/cims-hierarchy.csv` ahead of CIMS and still need building into the CIMS data processing, calibration and model scripts. None is applied to the model inputs (Brad 2026-10-28: keep the design in the hierarchy files and this log until then). Where a script exists it shows the intended rows; the model inputs (`data/model_inputs/model/` in the cims repo) are gitignored there.

| Raised | Change | Files | Draft scripts (`cims/model-changes/`) |
| - | - | - | - |
| 2026-12-02 | Light-industrial service ratios (H4; Brad 2026-12-02: these six products get CIMS service ratios, not archetypes). `light-industrial.product.electronics-and-other`, `.food-tobacco-and-beverage`, `.furniture-printing-and-machinery`, `.leather-and-textiles`, `.rubber-and-plastics`, and `.transportation-equipment` have no technologies; each requests the heat, machine-drive, HVAC, and lighting services directly, per $M GDP. End-use shares from MECS 2018 (DOE 2021 energy footprint, held in tech_data `.scratch/`); intensities from NRCan CEUD (on `source-intake/to-get.csv`). See `reviews/group-1-build-plan_2026-12-02.csv`. | light-industrial model inputs | `light-industrial-service-ratios_2026-12-03.csv` and `.md` (draft ratios per M 2017 CAD GDP, from CEUD 2018-22, MECS 2018, and GHGRP netting; mapping ruled by Brad 2026-12-03) |
| 2026-10-27 | Cement recipes (S121). New techs at Products.Cement that request a recipe: LC3 calcined clay cement (clinker 0.50, finish grinding, calcined clay 0.30), Slag blended cement (clinker 0.55, finish grinding, ground slag 0.40), Alkali-activated cement (ground slag 0.85, drive 0.03 GJ; the activator is a cost only, 75 CAD per t binder as a service request to `CIMS.Generic Fuels.VOM` ($1 per unit); the sectors stay unlinked), Electrochemical cement (Sublime; electricity 5.0 GJ, available 2030). Clinker requests scale with each province's clinker per t Portland cement over 0.95. New nodes Products.Cement.Calcined Clay (Flash calciner: fcc 151.6, heat 3.03 GJ, drive 0.10 GJ; Rotary kiln calciner: fcc 170, heat 3.59, drive 0.12) and Products.Cement.Ground Slag (Slag drying and grinding mill: fcc 90, heat 0.55, drive 0.16). Existing techs kept for calibration. Tried on the staging repo 2026-10-27 and reverted 2026-10-28. Costs in 2025 CAD per t-yr; the source label is "EMRG technology database 2026-10-27 (2025 CAD)". | `industrial_minerals_{ab,bc,nl,ns,on,qc,sk}.csv` (88 rows each) | `apply_cement_recipes_2026_10_27.py`, `revert_cement_recipes_2026_10_27.py` |

## Nodes no archetype serves

The build lists these in `database/harmonized/output/mapping-review.md`, under
*Hierarchy nodes no archetype serves*. A node there needs either an archetype link
in `records/archetype-service.csv` or a request here to remove it.

### Requested nodes with no provider (full check F031, 2026-12-01)

Archetypes request these nodes, but no archetype serves them. CIMS must supply them, or the requests come out:

- `<sector>.biofuels.service.agricultural-input` (the fermenters' grain and feedstock inputs).
- `<sector>.pulp-and-paper.service.fuel-blend.methane`.
- `<sector>.coal-mining.product.size-reduced-product.milling`: the ore sorter's milling credit there was dropped (no archetype mills coal), and the credit now applies at the metal-mining node only.

The four common-energy nodes (butane, propane, naphtha, natural gas) are supplied by CIMS's energy supply, as intended.

### Every hierarchy leaf with no archetype, for the CIMS build (2026-12-02)

`reviews/nodes-without-technologies_2026-12-02.csv` lists all 229 leaves of the 756-node hierarchy that no archetype serves, with a note and the nearest node in the current CIMS model for each. Checked against the CIMS records (`techdb-into-cims`, `data/technology_database/`) on 2026-12-02: the list still matches. Phase 3a of the CIMS reorganization plan (`C:\_dev\data-reorganization-plan.md`, step 15k) uses it. Brad plans to add technologies for these nodes after the current sanity check. Remove a node from this list once an archetype serves it, or once the hierarchy drops it.

#### 1. Nodes that need technologies (34)

Build plan (2026-12-02): `reviews/group-1-build-plan_2026-12-02.{csv,md}`. Light industrial gets CIMS service ratios (see "Changes to make in the CIMS model inputs"); mining, crude, and gas get route archetypes; six doubtful nodes (kiln heat, asphalt, lubes, pulp washing, field gas compression, and agricultural input) await Brad's ruling on removal; new sources are on `source-intake/to-get.csv`.

The CIMS build can't drop its stand-ins at these nodes until archetypes (or service ratios) serve them. In the current model, 25 are technology competitions (their old technologies are the stand-ins), 4 are fixed-ratio mining routes, and 5 are new (marked "none").

| Node | What it needs | Archetypes requesting it | Current CIMS competition |
| - | - | - | - |
| `<sector>.biofuels.service.agricultural-input` | archetype or supply link | 3 | Tech Compete |
| `<sector>.crude-oil.product.heavy` | service ratios (H5) or production archetypes | 0 | Tech Compete |
| `<sector>.crude-oil.product.light-medium.offshore` | service ratios (H5) or production archetypes | 0 | Tech Compete |
| `<sector>.crude-oil.product.light-medium.onshore` | service ratios (H5) or production archetypes | 0 | Tech Compete |
| `<sector>.industrial-minerals.service.kiln-heat` | archetypes | 0 | Tech Compete |
| `<sector>.light-industrial.product.electronics-and-other` | service ratios (H4) or product archetypes | 0 | Tech Compete |
| `<sector>.light-industrial.product.food-tobacco-and-beverage` | service ratios (H4) or product archetypes | 0 | Tech Compete |
| `<sector>.light-industrial.product.furniture-printing-and-machinery` | service ratios (H4) or product archetypes | 0 | Tech Compete |
| `<sector>.light-industrial.product.leather-and-textiles` | service ratios (H4) or product archetypes | 0 | Tech Compete |
| `<sector>.light-industrial.product.rubber-and-plastics` | service ratios (H4) or product archetypes | 0 | Tech Compete |
| `<sector>.light-industrial.product.transportation-equipment` | service ratios (H4) or product archetypes | 0 | Tech Compete |
| `<sector>.mining.product.aggregate.open-pit` | service ratios (H5) or route archetypes | 0 | none |
| `<sector>.mining.product.diamond.open-pit` | service ratios (H5) or route archetypes | 0 | none |
| `<sector>.mining.product.diamond.underground` | service ratios (H5) or route archetypes | 0 | none |
| `<sector>.mining.product.metal.open-pit` | service ratios (H5) or route archetypes | 0 | Fixed Ratio |
| `<sector>.mining.product.metal.underground` | service ratios (H5) or route archetypes | 0 | Fixed Ratio |
| `<sector>.mining.product.potash.conventional` | service ratios (H5) or route archetypes | 0 | Fixed Ratio |
| `<sector>.mining.product.potash.solution` | service ratios (H5) or route archetypes | 0 | Fixed Ratio |
| `<sector>.mining.product.uranium.open-pit` | service ratios (H5) or route archetypes | 0 | none |
| `<sector>.mining.product.uranium.underground` | service ratios (H5) or route archetypes | 0 | none |
| `<sector>.mining.service.compaction` | archetypes | 0 | Tech Compete |
| `<sector>.mining.service.extraction` | archetypes | 0 | Tech Compete |
| `<sector>.natural-gas.product.supply.extraction.coalbed-methane` | service ratios (H5) or well archetypes | 0 | Tech Compete |
| `<sector>.natural-gas.product.supply.extraction.conventional` | service ratios (H5) or well archetypes | 0 | Tech Compete |
| `<sector>.natural-gas.product.supply.extraction.shale` | service ratios (H5) or well archetypes | 0 | Tech Compete |
| `<sector>.natural-gas.product.supply.extraction.tight` | service ratios (H5) or well archetypes | 0 | Tech Compete |
| `<sector>.natural-gas.product.supply.gas-compression` | archetypes or hierarchy fix | 0 | Tech Compete |
| `<sector>.natural-gas.product.supply.venting.other-diffuse-venting` | archetypes | 0 | Tech Compete |
| `<sector>.non-ferrous-metals.product.titanium-slag.hydrometallurgy` | archetypes | 0 | Tech Compete |
| `<sector>.non-ferrous-metals.product.titanium-slag.pyrometallurgy.roasting` | archetypes | 0 | Tech Compete |
| `<sector>.non-ferrous-metals.product.zinc.pyrometallurgy.roasting` | archetypes | 0 | Tech Compete |
| `<sector>.petroleum-refining.product.petroleum-fractions.asphalt` | archetypes or yield only | 0 | Tech Compete |
| `<sector>.petroleum-refining.product.petroleum-fractions.lubes` | archetypes or yield only | 0 | Tech Compete |
| `<sector>.pulp-and-paper.product.pulp.washing` | archetypes or fold into pulping | 0 | Tech Compete |

#### 2. Nodes set to 0 in the draft activity shares (4)

These need archetypes only if they stay in the hierarchy. The coal `mine-ventilation` node is to come out (see the open hierarchy table above).

| Node | What it needs | Archetypes requesting it | Current CIMS competition |
| - | - | - | - |
| `<sector>.coal-mining.product.raw-product.mine-ventilation` | archetypes (low priority) | 0 | Tech Compete |
| `<sector>.coal-mining.product.simplified-production` | decision first | 0 | Tech Compete |
| `<sector>.coal-mining.product.size-reduced-product.milling` | archetypes (low priority) | 0 | Tech Compete |
| `<sector>.non-ferrous-metals.product.lead.pyrometallurgy.roasting` | archetypes (low priority) | 0 | Tech Compete |

#### 3. Sectors the database doesn't cover yet (109)

Technologies for these come with later expansions (commercial and residential archetypes are planned, 2026-10-14).

- `agriculture` (4): `product.enteric-fermentation-and-manure-management`, `product.soils`, `service.heat`, and `service.tractors`.
- `commercial` (28): `product.building-shell.<building type>_{cold,marine}` for the 10 building types (20 nodes); and `service.cooking`, `.hot-water`, `.hvac.heating_cold`, `.hvac.heating_marine`, `.lighting`, `.machine-drive`, `.plug-load`, and `.refrigeration`.
- `electricity` (9): `product.base-load`, `.peak-load`, and `.shoulder-load`; `service.ccs.diffuse_biomass`, `_coal`, and `_natural-gas`; `service.storage.battery` and `.seasonal`; and `service.transmission`.
- `forestry` (1): `product.transport`.
- `freight-transportation` (10): `product.air`, `.land.heavy.rail`, `.land.heavy.trucks`, `.land.light-medium`, `.marine`, and `.off-road`; `service.catenary-infrastructure`, `.ev-infrastructure.depot-stations`, `.ev-infrastructure.rapid-charging-stations`, and `.fcev-infrastructure`.
- `natural-gas-market` (3): `product.distribution`, `.supply`, and `.transmission`.
- `passenger-transportation` (9): `product.intercity-air`, `.intercity-land`, and `.urban`; `service.intercity-bus`, `.intercity-rail`, `.passenger-vehicle-motors`, `.passenger-vehicles`, `.transit.public-bus`, and `.transit.rapid-transit`.
- `residential` (42): `product.building-type.{high-density,lowmed-density}.vintage.<6 vintages>.heating_{cold,marine}` (24 nodes) and `.cooling.{central,room}` (4); and `service.clothes-drying.air-dry` and `.machine`, `.clothes-washing`, `.dishwashing.machine` and `.non-machine`, `.freezers`, `.lighting`, `.minor-appliances`, `.non-appliance-hot-water`, `.ranges`, `.refrigerators`, `.solar-pv`, and `.water-heating.high-density` and `.lowmed-density`.
- `waste` (3): `product.large-sites`, `.medium-sites`, and `.small-sites` (waste-to-energy is a candidate, see the 2026-11-26 ruling).

#### 4. Fuels and commodities, by design (37)

`<root>.common-energy` (36 fuels and commodities) and `<root>.vom`. CIMS's energy supply provides these.

#### 5. Fuel blends, by design (45)

`<sector>.<sector name>.service.fuel-blend.diesel` and `.methane` in most sectors, plus `.gasoline` (crude oil, natural gas, and both transportation sectors), `.still-gas` (crude oil and refining), and `.process-gas` (iron and steel). Residential and waste have `.methane` only. The CSV lists all 45.

## Applied in the CIMS copy for the mining build, 2026-12-09 (for review)

Made in `C:\_dev\cims\industrial-hierarchy\data\config\technology-database\` (uncommitted) by the Phase 3a mining build (`C:\_dev\phase-3a_mining_plan.md`, decisions M2, M3, M8, M10, M16). Carry them into this repository's records, or rule them out, when the two copies are next aligned.

| Change | Records | Decision |
| - | - | - |
| New nodes `<sector>.mining.product.iron-ore` and `.iron-ore.open-pit`, with the route archetype `mine_iron-ore` (per t concentrate: 2.6 t ore excavated, hauled, crushed, and milled; gravity-magnetic separation; tailings 1.6; pelletizing 1, scaled by province in CIMS; pumps 0.007) | `cims-hierarchy.csv`, `archetype.csv`, `archetype-service.csv`, `reference/service-request.csv`, `fill/fill-judgement.csv`, `reference/machine-drive-request.csv`, `vocabulary/discriminator.csv`, `fill/fill-rule.csv` (excluded from the sibling and end-use rules) | Brad 2026-12-09: iron ore as its own route (M2) |
| `mine_open-pit-metal`: separation 0.15 -> 0.05 (0.02-0.10) and tailings 0.85 -> 0.95, now that iron ore is out | `reference/service-request.csv` | M2 |
| New nodes `<sector>.mining.product.other-non-metallic` and `.simplified-extraction`, with `mine_other-non-metallic` (diesel 0.057, electricity 0.06, natural gas 0.183 GJ/t) and `mine_other-non-metallic-electric` (electricity 0.136 GJ/t) | as above | Brad 2026-12-09: the rest of NAICS 2123 as a simplified route with simple decarbonization options (M3) |
| `mine_potash-conventional` requests drying 1.64 and compaction 0.98 t per t K2O, so `flotation-cell_potash`'s -1.67 drying credit no longer drives the shared drying node negative | `reference/service-request.csv` | M10 |
| `evaporator_crystallizer` carries 0.42 GJ/t of diesel, which looks wrong for a steam-heated crystallizer: not changed, to check | none | M10 |
| Carrier-map rows for geothermal, solar, waste-heat, and nuclear (not tracked in CIMS) | CIMS `config/technology-database/carrier-map.csv` | M16 |

## Applied in the CIMS copy for the mining build, 2026-12-10 (for review)

- `reference/supplied-heat.csv`: `evaporator_crystallizer` heat-to-steam efficiency 100 → 80. Gielen 1997's heat (7, 5, and 4 GJ/t K2O) is fuel; as a steam request at 100% the steam node's boilers counted their losses again, and solution potash came to about 10 GJ/t K2O against CFI 2004's 7.7. Now 4 GJ steam per t (central).
- `reference/excluded-row.csv`: excludes `tp-gielen_1997_001-0407`, `-0415`, and `-0420`, the German route's 0.4 GJ/t diesel; Saskatchewan crystallizers burn gas for steam. `reference/record-key.csv` gains the three keys (`build --record-keys`).
- Check: database build `--check` passes; `evaporator_crystallizer` now gives steam 4.0 and electricity 0.11 GJ/t K2O.
- Brad's general rule (2026-12-10): weigh database changes against the fit between modelled values and Canadian target data; it checks international values.

## Applied in the CIMS copy, 2026-12-10 afternoon (for review)

- `reference/service-request.csv`: `mine_diamond-open-pit` excavation and haulage 7 → 3.6 (2.6-5.7), unit "t ore-equivalent per t ore". The excavation and haul-truck archetypes are per t ore and already carry 0.93 t of waste per t (cf-ore-per-material-open-pit, 0.518), so 7 t moved counted that waste twice: (1 + strip ratio 6) / 1.93.
- `fill/fill-judgement.csv`: `mine_diamond-open-pit` own diesel 0.25 → 0.35 GJ/t (0.2-0.65), so the route's total stays on MAC 2018's 0.69 GJ per t ore.
- Check: database build `--check` passes; `mine_diamond-open-pit` gives diesel 0.35.
- To review in tech_data: other route archetypes that request "t rock moved" from per-t-ore haulage or excavation (uranium asks for 11 t rock per t U).

## Applied in the CIMS copy, 2026-12-10 evening (for review)

- `reference/service-request.csv`: new row, `mine_uranium-underground` heating → `<sector>.mining.service.hvac.heating`, 162 (112-213) GJ heat per t U: the archetype's site propane (160 GJ/t, GHGRP 2017) through a direct-fired make-up air heater (`hvac-heater_fuel-fired_efficiency-strong`, 0.985 GJ fuel per GJ heat).
- `fill/fill-judgement.csv`: `mine_uranium-underground` total 295 → 135 GJ/t (80-220); the lpg row is removed (now in the heating request).
- CIMS side: `config/model-parameter/fuel-variant.csv` gives `hvac-heater_fuel-fired_efficiency-strong` natural-gas and lpg variants at the mining heating node.
- To consider in tech_data:
  - an LPG fuel option for the heater archetypes in general (propane-heated remote sites), with the older-stock variant;
  - a reciprocating diesel or gas genset archetype. Mining uses `combustion-turbine_simple-cycle` (3.17 GJ fuel per GJ, about 32%), while the diamond archetypes' own diesel was derived assuming 38% engines, so off-grid sites carry about 0.1 GJ/t too much fuel.

## Applied in the CIMS copy, 2026-12-10 night (for review)

- **New archetype `reciprocating-engine_generator`** (power only; diesel, natural gas, biogas, landfill gas), split from `combustion-turbine_simple-cycle`. This reverses XC06 and MN04 for the power-only engines.
  - `source-example.csv`: 8 engine examples remapped (Lecomte 2017 HFO and gas-oil engines, natural-gas engines, and spark-ignited dual-fuel; DEA 2026 diesel engine farm; ETSAP 2013 landfill-gas engines).
  - `reference/central-choice.csv`: efficiency 36% HHV (33-40) for off-grid mine gensets. The DEA peak-and-reserve farm (33.3% HHV) had ranked first.
  - `reference/efficiency-fix.csv` (sec-identity), `reference/fuel-choice.csv` (single, diesel), `reference/heating-value-stream.csv` (oil ratio), `fill/fill-judgement.csv` (diesel 2.78 GJ/GJ), `vocabulary/discriminator.csv` (`generator`).
  - `archetype-service.csv`: serves mining on-site power. `combustion-turbine_simple-cycle` keeps its row there and is relabelled "Simple-cycle gas turbine generator, power only".
- **Diamond own diesel** (`fill/fill-judgement.csv`), restated from Canadian facility data after the requests the model actually makes:
  - `mine_diamond-open-pit`: 0.35 → 0.25 GJ/t, for a 0.6 GJ/t total (Ekati MAC 2009-2014; Ekati and Gahcho Kué GHGRP 2017-2023). Diavik's diked open-pit years are left out.
  - `mine_diamond-underground`: 0.76 → 0.33 GJ/t, for a 1.2 GJ/t total (Diavik MAC 2015; GHGRP 2014-2017). The old value assumed fans at 70% and gensets at 38%; the fan node gives 0.175 GJ of electricity for 0.06 GJ useful.
- To consider in tech_data: an off-pipeline heating node for remote sites (uranium, NT and NU mines, northern QC), so heater competition after 2024 doesn't move them to gas.

## Applied in the CIMS copy, 2026-12-11 (for review)

- `fill/fill-judgement.csv`: `mine_other-non-metallic` own energy 0.3 → 0.23 GJ/t (0.15-0.4), from CEEDC energy over tonnes for NAICS 212326 and 212393-212398 (0.22-0.30 GJ/t in 2013-2024). Carriers at the 2014-2024 mix: natural gas 0.14, electricity 0.055, diesel 0.035.
- To consider in tech_data: iron ore milling. `mine_iron-ore` requests 2.6 t ore per t concentrate at the milling node, whose SAG-ball archetype gives hard-rock rates (about 18 kWh/t). The CIMS build halves it for Labrador Trough ore (autogenous grinding, about 8-10 kWh/t). An autogenous-mill archetype, or an iron-ore milling request in GJ, would carry this in the database.
- `reference/service-request.csv` (2026-12-11, M34): new row, `mine_underground-metal` ventilation-air heating → `<sector>.mining.service.hvac.heating`, 0.1 (0.05-0.2) GJ heat per t ore. It's an engineering estimate, checked against CEEDC 21222 and 21223 natural gas and propane. The archetype had no mine-air heating; its own gas is mill heating.
- `reference/service-request.csv` (2026-12-11, M36): new row, `mine_open-pit-metal` support fleet → `<sector>.mining.service.off-road-transport`, 0.0035 (0.0018-0.007) GJ mobile work per t ore (DOE 2002 support-fleet ratio).
- `reference/central-choice.csv` (2026-12-11, M36): `pellet-plant_induration` fuel 1.0 (0.85-1.3) GJ/t pellets. That's Canadian hematite induration (Port-Cartier GHGRP, CEEDC 21221, IISI 1998), not the pooled median of 0.66, which is mostly European magnetite plants. To consider: separate hematite and magnetite archetypes, if the database serves other countries' pellet plants.

## Applied in the CIMS copy, 2026-12-14 (for review): mine haulage per t moved (CIMS commit 98f83e15, C16)

- `haul-truck_*` and `mine_open-pit-excavation` are per t moved again (ore plus waste), reversing the 2026-10-28 per-t-ore ruling: the per-t-ore basis carried 0.93 t of waste per t ore (cf-ore-per-material-open-pit, 0.518), so every route that requested t moved counted its waste twice. haul-truck_diesel 0.0226 -> 0.0117 GJ per t moved; mine_open-pit-excavation 0.0038 -> 0.00197 GJ/t, capex 8 -> 3, annual output 10 -> 20 Mt.
- `example-conversion.csv`: the per-t-moved examples (NRCan 2005 per material, Drebenstedt, Intergroup, Ahluwalia) drop cf-ore-per-material-open-pit (NRCan's row removed); Norgate's per-t-ore iron ore and bauxite examples take the new `cf-material-per-ore-open-pit` (1.93). `capacity-basis.csv`: payload x 2, no x 0.518. Fill: the x1.935 rescaling of the trolley, battery, dual-fuel, and fuel-cell guesses is undone; truck annual output 2.5 Mt moved.
- Route requests in t moved: open-pit metal 2.09 (NRCan CMY 2006 Table 31). Underground excavation stays per t ore (NRCan 2005, development included): uranium 11 -> 8 t ore per t U, underground diamonds 1.1 -> 1; underground metal haulage 1 -> 1.1 t hauled per t ore.
- New `haul-truck_underground-diesel` (0.035, 0.015-0.06 GJ per t hauled; ramp haulage, Pillara geometry in the Hard Rock Miner's Handbook) replaces haul-truck_diesel and haul-truck_hydrogen-fuel-cell at `mining.service.mine-haulage.underground`. To consider: underground battery and trolley trucks still carry open-pit-scaled values, and the hoist's NRCan values are per t ore.
- Not changed: `ch-oil-sands-mine` chain validation (12.6 t ore per m3, overburden left out) is now per t moved without overburden.

## Applied in the CIMS copy, 2026-12-14 evening (for review): underground trucks and hoist (CIMS commit bca0d9ac, C17)

- New `haul-truck_underground-battery` (0.016 GJ electricity per t hauled; 77% plug-to-wheel, Tokac 2025) and `haul-truck_underground-trolley` (0.0123 electricity, 0.0035 diesel; 90% of the haul on the line at a 90% drive, Paraszczak 2014), both from haul-truck_underground-diesel's 0.035 at a 35% engine. They replace haul-truck_battery-electric and haul-truck_trolley-assist at `mining.service.mine-haulage.underground`. The underground examples (Paraszczak 2014; Drebenstedt 2014's Paraszczak tables, including the Ontario trolley costs; Roemer/Borden) move to them, so the open-pit archetypes keep only open-pit evidence.
- `hoist` per t hauled: NRCan 2005's per-t-ore hoisting takes the new `cf-hauled-per-ore-underground` (1.1, modeller judgement): 0.0452 -> 0.0411 GJ/t; capex 40 -> 36; annual output 2.2 Mt (added to the end-use and sibling annual-output exclusions, as the other mining archetypes).

## Applied in the CIMS copy, 2026-12-15 (for review)

- **New node** `<sector>.mining.service.hvac.heating-off-grid` (Tech Compete, GJ heat; `cims-hierarchy.csv`, mapped to the general industrial heating service map). It serves heat at off-grid and off-pipeline mines. `archetype-service.csv` gives it `heat-pump_hvac`, `resistance-heater_hvac`, and the four fuel-fired heaters, which the CIMS build runs as propane and diesel variants only. To add to the tech_data hierarchy, perhaps as a general off-grid heating service other sectors could use (remote oil and gas, forestry camps).
- `reference/service-request.csv`: `mine_open-pit-metal` and `mine_underground-metal` separation now request 0.04 t concentrate-equivalent per t ore, matching `flotation-cell_froth`'s own 25:1 basis (cf-concentrate-per-ore-assumption). The real mass pull (0.05, 0.08) had multiplied the per-t-ore source energy. To consider: put `flotation-cell_froth` on t ore treated, so requests can carry the real pull without this mismatch.
- **Benchmark added (2026-12-15):** Agnico Eagle's 2023 Climate Action Report, with site energy per t ore for seven Canadian mines (`source-intake/background-no-data-extracted/agnico-eagle_2024_climate-action-report-2023_benchmark.csv`, `_meta.csv`, and a `background-register.csv` row). It's a check on `mine_underground-metal` and `mine_open-pit-metal`. Underground electricity runs 0.22-1.49 GJ/t (0.44 weighted), against 0.45 in the CIMS build. Open pit runs 0.12-0.13, against 0.125.
