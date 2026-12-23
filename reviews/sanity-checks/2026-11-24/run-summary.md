# Sanity check, 2026-11-24: Navius review and source intake

This run covers the source intake of 2026-11-24 and the review that Michael at Navius Research returned on 2026-11-23 (`reviews/expert-reviews/review_navius_2026-11-23.xlsx`). The review has 8 cell comments on heat pumps, solar heat, the electric boiler, and motor systems. His covering note adds two general points and a question about how the process archetypes characterize their energy demand.

**Where the work ran:** since 2026-11-20 the database builds in CIMS. The records changes are in the CIMS worktree `techdb-into-cims` (branch techdb-into-cims). The extraction and the manifest rows are here, copied into that worktree. The build, `--check`, and `check_manifest.py` pass. Nothing is committed in either repository.

**Files in this folder:**
- `heat_pump_lift.py`, which reads the CIMS build outputs and writes `heat-pump-cop-lift.csv`: every heat-pump COP with its delivery temperature, and the source temperature and lift where the example's note states them.

## 1. Source intake

| Document | What it is | Action |
| - | - | - |
| `MotorSystems.pdf` | de Almeida, Fong, and Falkner (2011), *Best Practices in Energy Efficient Industrial Technologies: Motor Systems*, Institute for Industrial Productivity. Navius sent it with the review. | Registered as `de-almeida_2011_001` (other-reports). Loaded Figure 4: a conventional pumping system at about 31% overall (motor 90%, coupling 98%, pump 77%, throttle 66%, piping 69%) and an efficiency-optimized one at about 72% (variable speed drive 96%, motor 95%, coupling 99%, pump 88%, piping 90%). The motor efficiencies go on `motor_induction-standard` (90%) and `motor_induction-standard_efficiency-moderate` (91.2%, drive × motor). The whole-system SECs (1 ÷ system efficiency) are ruled out of the shaft-work archetypes, as for McKane and Hasanbeigi 2010. Tables 1-3 reprint McKane and Hasanbeigi 2010 and are not loaded. |
| `UNIDO - UN-Energy - 2010 - Motor Systems Efficiency Supply Curves (2).pdf` | McKane and Hasanbeigi (2010). Navius sent it with the review. | Byte-identical to the copy held since 2026-10-03 (`mckane-hasanbeigi_2010_001`). Deleted from the intake. |
| `eia_2023_buildings-appliance-equipment-costs-efficiencies-mar2023.pdf` | EIA (March 2023), buildings equipment costs | Byte-identical to the copy held since 2026-10-14 (`eia_2023_002`). Deleted from the intake. |
| ARC Bio news page (Clean Technology Canada, 30 September 2026) | Forest-residue bio-oil co-processed in a fluid catalytic cracking pilot unit to make sustainable aviation fuel | No figures. Filed as a background document (`background-register.csv` and a `_meta.csv`): pilot-scale readiness evidence for refinery co-processing. `reactor_pyrolysis-oil` (TRL 7) is unchanged. |

**Effect on the database:** `motor_induction-standard` efficiency 91.0% → 90.6% (now 10 examples). `motor_induction-standard_efficiency-moderate` efficiency 92% (a guess) → 91.2% (sourced, 1 example). `motor_variable-speed` follows its host: 91.0% → 90.6%.

## 2. Navius' comments

### N1. Heat pump COP depends on the source temperature (rows 31, 32, 62, 63, and the covering note)

> "I'm skeptical of the COP of this tech, except in situations where there is a very high source temp. E.g. getting from ambient to +100C at COP greater than 2 seems unlikely to me. Are these COP only applicable where you have both electricity and waste heat or a suitable grade available?"

**What the database does now:**
- `heat-pump_industrial` (up to 150 °C) has a COP of 3.5 (1.5-7.0, 99 examples), and its median delivery temperature is 108.5 °C. `heat-pump_very-high-temperature` (above 150 °C) has a COP of 2.2 (1.6-6.0, 12 examples) at a median of 188 °C.
- No column states the source temperature. The `heat` sheet's `heat-waste-temp` is the heat an archetype rejects, not the heat a heat pump draws. That is probably what Michael found hard to follow.
- Both heat pumps list `waste-heat` as a carrier, but their energy use counts electricity only. The waste heat they draw is not a quantity anywhere.

**What the examples say** (`heat-pump-cop-lift.csv`):
- Of 160 COP values, 84 give a delivery temperature, 51 a source temperature, and 65 a lift (sink less source).
- On the 63 closed-cycle COPs with a lift, COP = 48.6 × lift^−0.682. That is close to the correlation Arpagaus et al. (2023) fit on manufacturers' data (52.94 × lift^−0.716), which Ager 2023 uses.

| Lift | COP (fit) | Examples (median) |
| - | - | - |
| up to 30 K | | 4.7 (6) |
| 30-50 K | 3.9 at 40 K, 3.4 at 50 K | 4.0 (26) |
| 50-70 K | | 2.8 (20) |
| 70-100 K | 2.3 at 85 K | 2.1 (8) |
| above 100 K | 1.7 at 135 K | 1.5 (3) |

- **Michael is right.** The central COPs only hold with a warm source. A COP of 3.5 implies a lift of about 47 K, so at 108 °C the source is about 60 °C. A COP of 2.2 at 188 °C implies about 93 K, a source near 95 °C. From ambient (about 15 °C) to 100 °C is an 85 K lift, which gives a COP of about 2.3; to 150 °C, about 1.7.
- The pool also mixes delivery temperatures: the median COP is 4.1 at or below 80 °C and 3.2-3.4 at 100-150 °C.

**Proposals:**
- **S187: record the heat source.** Add `heat-source-temp` (and the lift) to the heat-pump extractions where the sources state them (51 and 65 values), and show it on the `heat` sheet beside the delivery temperature.
- **S188: make the waste heat explicit.** Each heat pump draws (1 − 1/COP) GJ of waste heat per GJ delivered, about 0.71 for the industrial heat pump and 0.55 for the very-high-temperature one. Record it as an energy flow (`specific-energy-consumption_waste-heat`), so the source the COP assumes is visible and a model can limit it.
- **S189: add an ambient-source variant.** Air- or water-source heat pumps for low-temperature heat, with a COP from the lift fit (about 2.3 at 100 °C from 15 °C), for plants without a usable waste-heat stream. The current archetypes would be relabelled as waste-heat-source heat pumps.
- **S190 (CIMS): limit heat pumps by the waste heat available.** CIMS has no waste-heat supply, so nothing stops it from choosing heat pumps everywhere. The database already records each process archetype's rejected heat (`heat-waste-tier` and `heat-waste-temp`), which could size a sector's recoverable waste heat. This is a model-design request for `cims/hierarchy-change-requests.md`.

### N2. Solar heat on its own (rows 34 and 35)

> "How is this constrained? It wouldn't be feasible on its own in most contexts."

**What the database does now:**
- `solar-collector` has a capacity factor of 22.8% (Philibert 2017a, about 2,000 full-load hours), and `solar-concentrator_line-focus` 25% (a judgement). That fixes how much heat a unit of capacity gives over a year, but not when. Nothing in the database makes solar heat need a backup or storage.
- **An error that the comment turned up:** `solar-collector` shows a delivery temperature of 250 °C (100-400). The sources give maximums of 90-160 °C for flat-plate and evacuated-tube collectors (Philibert, RTC, McMillan, IEA SHC). Stückrath gives 204 °C, and Marzouk ticks a 150-400 °C class. The central value should be about 100-150 °C, and the archetype should serve only the low-temperature band (it now serves low and medium). The 250 °C also does not match the median of the six maximums (140 °C); the build's summary of temperature maximums needs checking.

**Proposals:**
- **S191: fix the solar-collector temperature and band.** Set the central to the sources' typical maximum (about 130 °C, 90-160) and limit the archetype to low-temperature heat.
- **S192 (CIMS): treat solar heat as a fuel saver.** Either cap solar's share of a steam node (a solar fraction of about 20-30% without storage, consistent with its capacity factor), or pair it with a backup boiler as a hybrid archetype. The database can carry the solar fraction; the cap itself is a CIMS setting.

### N3. Electric boiler temperature (row 76)

> "My impression is that electric boilers generally don't deliver superheated steam over 300-350 C."

- `boiler_electric` shows 350 °C (100-500), from IEA 2025's *maximum* ("up to 70 bar"). It also serves all three heat bands, including high temperature (above 400 °C).
- Michael is right for commercial equipment. Electrode boilers raise saturated steam: Parat's high-voltage electrode boiler goes up to 70 barg, which is about 287 °C saturated. Resistance shell boilers go up to about 24 bar (224 °C). Some makers offer electric superheating as an add-on. The 500 °C values (Agora, Rehfeldt) describe resistance heating with superheaters.
- **S193:** take the high-temperature band off `boiler_electric`, and state the typical delivery as saturated steam up to about 290 °C, with 350 °C as the high. Superheat above that needs an electric superheater or resistance heater, which is separate equipment with its own cost.

### N4. Motor systems are inefficient even when motors are not (row 105 and the covering note)

> "The motors that run them tend to be very efficient, and you've captured that. But the overall systems tend to not be efficient for a range of reasons related to the wrong unit sizing, poor maintenance, improper use of energy (e.g. using compressed air where a fan would do)."

**What the database does now:**
- The machine-drive archetypes (`motor_induction-standard`, `motor_premium-efficiency`, `motor_variable-speed`, `motor_induction-standard_efficiency-moderate`) serve each sector's pumps, fans-and-blowers, compressed-air, materials-handling, and materials-processing nodes. Their product is GJ of **shaft work**, so their efficiency is the motor's: 90.6-93.9%.
- The database already holds the system-level data, but rules it out because it is per GJ of useful system output, not per GJ of shaft work. McKane and Hasanbeigi (2010) Table 5 gives the system efficiencies, and the IIP report adds the pumping-system chain:

| System | Low base case | Medium base case (US, Canada, EU) | High base case |
| - | - | - | - |
| Pumping | 20% (20-40) | 40% (40-60) | 60% (60-75) |
| Fans | 22.5% (15-30) | 40% (30-50) | 57.5% (50-65) |
| Compressed air | 3.5% (2-5) | 6.4% (4.8-8) | 10.5% (8-13) |
| Pumping, IIP Figure 4 | | 31% conventional, 72% optimized | |

- So a GJ of electricity into a Canadian compressed-air system delivers about 0.06 GJ of useful air work, and into a pumping system about 0.4 GJ, while the motor itself turns 0.9 GJ into shaft work. The losses Michael describes (oversizing, throttling, leaks, compressed air used where a fan would do) sit between the shaft and the process. With a shaft-work product the database cannot show them, and system measures (variable speed drives, right-sizing, leak repair) show up only as a small change in motor efficiency.

**Proposal:**
- **S194: put pumps, fans, and compressed air on a useful-output basis.** On those three node types, replace the motor archetypes with system archetypes: pumping, fan, and compressed-air systems at the low, medium, and high efficiency levels of McKane and Hasanbeigi (2010), with the measures (36 in its `_measures` table) as efficient variants and their incremental costs. Motors keep the shaft-work basis on materials handling and materials processing, where the driven equipment is the process machine.
- **Effect on CIMS:** the service would become useful output, so the calibrated service demand changes while the electricity does not. For example, 1 PJ of electricity into Canadian compressed air is 0.064 PJ of service at 6.4%. System measures would then show their real savings: 15-35% for a variable speed drive, against 1-3% for a better motor. This needs your ruling and a check of the CIMS calibration of machine-drive services.

### N5. How the process archetypes characterize their energy demand (covering note)

> "I don't fully understand how the facility/process archetypes have their energy demand characterized (e.g. I was expecting to see service demands for heat and motor systems)."

- **Integral heat and the process's own motors** are inside the process archetype's energy use by carrier. Of 434 process archetypes with energy use, 361 carry electricity and 240 a fuel. A kiln's fuel or a paper machine's drives are part of the kiln or the paper machine.
- **Supplied heat** shows as a `steam` (or heat) carrier on 106 process archetypes. In CIMS that is a request to the sector's steam node, where boilers, CHP, electric boilers, heat pumps, and solar compete. The workbook shows this only as an energy column, not as a service request, which is why it is hard to see.
- **Generic motor loads** (pumps, fans, compressed air, materials handling and processing) are sector-level machine-drive nodes. CIMS sets their demand in calibration, not from the process archetypes.
- **Intermediates** (clinker, hydrogen, oxygen, CO2 to capture) are on the `service-requests` sheet. The packages Michael reviewed predate that sheet.
- Michael offered to walk through it. A short call would answer this better than a document, and the steam and machine-drive links could also be added to the `service-requests` sheet so they are visible (S195).

## 3. Decisions needed

1. **S187-S189, heat pumps:** record the heat-source temperature and lift; add the waste-heat input flow; add an ambient-source variant and relabel the current ones as waste-heat-source heat pumps.
2. **S194, motor systems:** move pumps, fans, and compressed air to system archetypes on a useful-output basis, with McKane's efficiency levels and measures.
3. **S191 and S193:** fix the solar-collector temperature and band, and take the high-temperature band off the electric boiler.
4. **S190 and S192, for CIMS:** a waste-heat availability limit for heat pumps, and a solar share cap or hybrid. These go to `cims/hierarchy-change-requests.md` if you agree.
5. **S195:** show the steam and machine-drive links on the `service-requests` sheet.
6. **Navius:** whether to offer Michael the walkthrough, and whether to send a written response like Seton's.

## 4. Rulings and changes (Brad, 2026-11-25)

- **Heat pumps (S187-S190):** the database shows the COP for an ambient source (5 °C, −5 to 15): `heat-pump_industrial` 2.05 (1.67-2.37) at 108.5 °C, and `heat-pump_very-high-temperature` 1.39 (1.16-1.56) at 188 °C. The values come from the lift fit (`records/reference/heat-pump-cop.csv` in CIMS, reference source modeller_2026_003). The pooled waste-heat COPs (3.5 and 2.2) move to as-sourced, and the industrial heat pump's energy use follows the new COP (0.49 GJ per GJ). For CIMS, `archetype-sector-cop.csv` gives each steam node the COP for the waste heat that sector has almost all the time (`records/reference/sector-heat-pump-source.csv`, judgement), with the electricity and the waste heat per GJ delivered. The industrial heat pump at 108.5 °C: pulp and paper 3.03 (50 °C), petroleum refining and biofuels 2.72 (40 °C), chemicals, iron and steel, and non-ferrous metals 2.59 (35 °C), light industry 2.48 (30 °C), mining 2.20 (15 °C), crude oil 3.44 (60 °C), and direct air capture 2.05 (ambient). Lifts below 24 K, the smallest the fit covers, take the 24 K COP.
- **S191:** a temperature that three or more examples give only as maximums (or minimums) now takes their median as the central (`roll_in.py`). Before, it took the midpoint of their range. `solar-collector` goes from 250 to 150 °C and serves the low-temperature band only. No other central moved; single bounds stay a low or high (S114).
- **S193:** `boiler_electric` delivers 286 °C (100-350): saturated steam at IEA 2025's 70 bar. It serves the low- and medium-temperature bands.
- **S195:** withdrawn the same day (Brad: keep the sheets separate). Steam stays on the energy sheet only, and the service-requests sheet lists only the requests that are not energy carriers.
- **S192 and S190:** noted in the response to Navius as model constraints: a potential solar market-share limit, and sector heat-pump COPs.
- **S194:** open. Brad asked how the change would show in the database.
- **Response:** `reviews/expert-reviews/response_navius_2026-11-25.xlsx`. Brad offers the walkthrough separately.
