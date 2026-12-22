# Light-industrial service ratios (draft, 2026-12-03)

`light-industrial-service-ratios_2026-12-03.csv` gives, for each of the six light-industrial products that request services directly (no technologies), the service requests per million 2017 CAD of GDP. These are CIMS-side inputs (H4 in the reorganization plan); nothing is in the technology database records. Draft for Brad's review.

## Method

1. **Energy and GDP per product:** NRCan CEUD, Industrial Sector, Disaggregated Industries, Canada (`primary-sources/background-no-data-extracted/nrcan_2024_ceud-industrial-disaggregated-canada.xls`), detailed tables 17-65, 2018-2022 mean. CEUD's "Other Manufacturing" (477.2 PJ in 2022) is exactly the sum of these 33 sub-industries. Per sub-industry figures and fuel shares: `reviews/light-industrial-ceud_2026-12-03.csv`.
2. **Mapping (Brad 2026-12-03):** food and beverage tables 17-23; textiles and leather 24-27; rubber and plastics 43 (resin and synthetic rubber), 44, 45; furniture, printing and machinery 34 (converted paper), 35, 50 (fabricated metal), 51, 63; transportation equipment 54-62; electronics and other 52, 53, 64, 65 (n.e.c., net of industrial minerals). Wood products (table 28, 62.8 PJ) goes to the existing `light-industrial.product.wood-products` node, which archetypes serve; its CEUD energy is for calibration, not ratios.
3. **Netting industrial minerals out of n.e.c. (Brad 2026-12-03):** GHGRP 2022 (`primary-sources/gov-can/eccc/eccc_2026_ghgrp-facility-ghg-emissions-by-source-2022-2023.xlsx`): stationary combustion of NAICS 3271, 3272, 3274 and 3279 facilities, 0.67 Mt CO2e excluding lime, at 0.0506 t/GJ (natural gas, HHV) = 13 PJ; lime's 1.9 Mt is reported unsplit, taken 30% combustion at 0.070 t/GJ (coal, petroleum coke, and gas mix) = 8 PJ; plus about 10% electricity: 24 PJ (18-30) taken off n.e.c. GDP taken off by judgement: 5,000 M 2017 CAD (3,500-7,000). Both are judgements to check against StatCan RESD and GDP by NAICS 327.
4. **Energy to services:** each sub-industry's CEUD energy is split by the matching MECS 2018 energy-footprint sector (`.scratch/doe_2021_mecs-2018-energy-footprint.csv`): food_beverage, textiles, plastics_rubber, plastics_resins, forest_products (converted paper), fabricated_metals, machinery (also furniture), computers_electronics_electrical, transportation_equipment, and all manufacturing (printing, miscellaneous, n.e.c.). Per unit of site energy (fuel plus electricity):
   - steam = steam used by all end uses;
   - process heat = direct fuel and electric process heating less its share of MECS process-heating losses;
   - machine drive = machine-drive input less MECS machine-drive losses (useful output);
   - HVAC heating = fuel and steam to HVAC x 0.8; HVAC cooling = 50% of HVAC electricity x COP 3; refrigeration = process-cooling electricity x COP 2.5 (judgements);
   - lighting = lighting electricity x 25 Mlm-h per GJ (90 lm/W stock average, judgement).
   Process other, electrochemical, facility support, on-site transport and other non-process energy (2-12% by product) is not requested; the share is in the CSV.
5. **Heat sub-nodes:** process heat split by product by judgement (e.g. food: baking-frying-roasting 35%, cleaning 20%, drying 15%, process heating 30%).

## Results (2018-2022 mean)

| Product | Energy (PJ) | GDP (M 2017 CAD) | GJ per M CAD | Not requested |
| - | -: | -: | -: | -: |
| electronics-and-other | 148.6 | 68,847 | 2,158 | 6.7% |
| food-tobacco-and-beverage | 68.0 | 23,565 | 2,888 | 5.4% |
| furniture-printing-and-machinery | 75.9 | 43,955 | 1,726 | 6.6% |
| leather-and-textiles | 5.0 | 2,379 | 2,094 | 2.2% |
| rubber-and-plastics | 38.6 | 7,935 | 4,864 | 12.1% |
| transportation-equipment | 27.7 | 14,945 | 1,855 | 7.6% |
| (wood-products node, calibration) | 62.8 | 4,558 | 13,772 | |

## Caveats
- MECS is US 2018; Canadian end-use splits may differ (more space heating).
- The n.e.c. proxy is all US manufacturing, which carries heavy-industry steam and heat; n.e.c. after netting is mostly plastics products, pharmaceuticals, and miscellaneous plants.
- Provincial CEUD tables give only the Other Manufacturing total; provincial ratios would scale these Canada splits to each province's total.

## Status
- Approved (Brad 2026-12-03): the MECS 2018 end-use splits and the judged 5,000 M CAD of GDP netted out of n.e.c. with industrial minerals.
- Cleaning merged into process heating (Brad 2026-12-03): food-tobacco-and-beverage process heating 50%, leather-and-textiles 50%.
- Wood products added (Brad 2026-12-03: service ratios, not an archetype). The MECS forest-products proxy is pulp-and-paper (41% steam), so wood products uses a judged split from the CEUD fuel mix (electricity 19.5%, mobile diesel 6.1%, fuel for heat 74%): process heat 0.44 of energy (drying 80%, forming-pressing 15%, process heating 5%), machine drive 0.13, HVAC heating 0.03, cooling 0.02, lighting 1% of energy as electricity, not requested 0.135. No steam request: the kilns, dryers, and presses buy their own steam.

## Provincial ratios (`light-industrial-service-ratios-provincial_2026-12-03.csv`)
1. Each CEUD sub-industry keeps its Canada intensity (GJ per M 2017 CAD) and its MECS service split.
2. Each province's GDP in each sub-industry comes from StatCan Table 36-10-0711-01 (GDP at basic prices by NAICS, chained 2017 dollars, 2018-22 mean), as the province's share of the matching NAICS codes times the Canada CEUD GDP. n.e.c. uses a basket of the codes CEUD leaves out of its detail (3111, 3112, 3113, 3117, 3119, 326, 327, 3254, 3362, 3364-3366, 3369, 3391). The industrial-minerals netting (24 PJ) is shared by NAICS 327 GDP.
3. The predicted energy is scaled to each region's CEUD Other Manufacturing total (Table 10 of the provincial files, 2018-22 mean). Scale factors: Atlantic 1.09, Quebec 0.92, Ontario 0.88, Manitoba 1.31, Saskatchewan 2.51, Alberta 1.10, BC and territories 1.21. Provinces in a combined region share its factor.
4. Caveats: The regional CEUD totals sum to 450.5 PJ against 477.2 PJ in the Canada table. Chained dollars are not additive across industries; they are used only for shares. Table 36-10-0478 (supply and use) is held but not used: the ratios are service requests, so the fuel mix is left to the CIMS competition.

## Saskatchewan review (2026-12-03)
- **Grain and oilseed milling carved out of n.e.c.:** NAICS 3112 (canola crushing, malting, wet corn milling) is now its own sub-industry under food-tobacco-and-beverage. Its energy in each province comes from GHGRP 2018-22 facility emissions (934 kt CO2e: Ontario 377, Saskatchewan 223, Alberta 201, Manitoba 77, Quebec 56) as natural gas at 0.0503 t CO2/GJ, plus electricity at 0.26 of the fuel (MIDDEN TC0146 rapeseed crushing). That is about 23 PJ in Canada, about 11.7 GJ per thousand 2017 CAD, four times the n.e.c. average; n.e.c. keeps the rest. GHGRP misses plants under 10 kt, so this is a lower bound.
- **Effect:** Canada food-tobacco-and-beverage rises to 91.5 PJ and electronics-and-other falls to 125.2 PJ. Scale factors: Atlantic 1.15, Quebec 0.97, Ontario 0.88, Manitoba 1.24, Saskatchewan 1.53, Alberta 1.05, BC and territories 1.26.
- **Saskatchewan's remaining gap:** 4.4 PJ a year of its 16.4 PJ is "Other" in CEUD Table 10, which the footnote defines as steam (and cement waste fuels). It appears in 2011 and stays (3.6-5.0 PJ), so it is purchased steam from a supplier outside the sector. Without it, Saskatchewan's factor would be about 1.1. Brad 2026-12-03: assume it goes to the ethanol plants (biofuels sector), so it is taken out of Saskatchewan's total; Saskatchewan's factor is now 1.11.

## Off-road transport (Brad 2026-12-03)
- Each product now requests `<sector>.light-industrial.service.off-road-transport` in GJ of mobile work: CEUD diesel share x 25.65% (diesel equipment) plus 70% of the LPG share x 18.5% (spark-ignition forklifts), per sub-industry. The other 30% of LPG is taken as space and process heat. MECS "onsite transportation" is no longer counted in the not-requested share. Wood products requests the most (229 GJ of work per M CAD: log loaders and yard equipment).
- Scale factors after taking Saskatchewan's steam out: Atlantic 1.15, Quebec 0.97, Ontario 0.88, Manitoba 1.24, Saskatchewan 1.11, Alberta 1.05, BC and territories 1.26.

## Changes since (2026-12-04)
- `mobile-equipment_spark-ignition` now runs on LPG in the database (its carrier changed from natural gas, IA23; CIMS commit `383f6f02`), so the forklift work this file sizes from CEUD LPG reaches the LPG node directly.
- The CIMS build now reads these ratios from `data/config/activity-share/light-industrial-service-share.csv` (branch `industrial-hierarchy`); the sector's energy, residual fuel mix, and feedstock come from StatCan RESD, 25-10-0027, and the supply and use tables, not the CER demand files (IA29).
- Feedstock (lubricants and asphalt) is requested by the products, split by the supply and use tables (IA27).
- Steam for process heating moved from the products' steam requests to the drying and process-heating nodes (IA31). Non-wood steam drying uses a new generic archetype, `dryer_indirect-steam` (IA33).
- Wood products: this file gives them no steam (CEUD leaves out steam and waste fuels), but the sector's steam target burns part of the wood waste in boilers. BIOMASS_STEAM_SHARE (BC 50%, AB 0%, other provinces 100%) of the wood waste's part of their drying is now steam-delivered drying at `kiln_lumber-steam` (IA33).
