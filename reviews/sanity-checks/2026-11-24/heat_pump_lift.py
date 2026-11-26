"""Heat pump COP against temperature lift, from the examples' notes (Navius review 2026-11-24).

Reads the CIMS build outputs (example-parameter.csv) and writes heat-pump-cop-lift.csv:
one row per heat-pump COP with its delivery temperature and, where the note states
them, its source temperature and lift. Fits COP = a * lift^b on closed-cycle heat pumps.

    python heat_pump_lift.py <cims-worktree>
"""
import re, sys
import numpy as np
import pandas as pd

root = sys.argv[1] if len(sys.argv) > 1 else "../../../../cims/techdb-into-cims"
e = pd.read_csv(f"{root}/data/processed_data/technology_database/example-parameter.csv", low_memory=False)
H = ["heat-pump_industrial", "heat-pump_very-high-temperature"]
ok = e[e.archetype.isin(H) & e.excluded.isna()]
rows = []
for _, r in ok[ok.parameter == "efficiency"].iterrows():
    eid, note = r["example-id"], str(r.note)
    v = r["value-norm"]
    if pd.isna(v):
        v = np.nanmean([r["value-min-norm"], r["value-max-norm"]])
    sub = ok[ok["example-id"] == eid]
    t = sub[sub.parameter == "heat-output-temp"]["value-norm"].dropna()
    if t.empty:
        t = sub[sub.parameter == "heat-output-temp-max"]["value-norm"].dropna()
    tout = t.median() if len(t) else np.nan
    m = (re.search(r"lift[^0-9]{0,25}(\d+(?:\.\d+)?)\s*K", note, re.I)
         or re.search(r"(\d+(?:\.\d+)?)\s*K (?:temperature )?lift", note, re.I))
    s = (re.search(r"source[^.;]{0,40}?(?:at\s*)?\+?(\d+)(?:\s*(?:-|to)\s*(\d+))?\s*(?:deg|°)", note, re.I)
         or re.search(r"(\d+)\s*/\s*\d+\s*degC", note))
    ts = np.mean([float(x) for x in s.groups() if x]) if s else np.nan
    lift = float(m.group(1)) if m else (tout - ts if pd.notna(tout) and pd.notna(ts) else np.nan)
    rows.append(dict(archetype=r.archetype, source_id=r["source-id"], example_id=eid, cop=round(v / 100, 3),
                     delivery_temp=tout, source_temp=ts, lift=lift,
                     ambient_source=bool(re.search(r"ambient|air-source|outdoor", note, re.I)),
                     vapour_recompression="vapour-recompression" in note, note=note[:300]))
d = pd.DataFrame(rows)
d.to_csv("heat-pump-cop-lift.csv", index=False)
c = d[~d.vapour_recompression & d.cop.notna()]
w = c[c.lift.notna() & (c.lift > 5)]
b, a = np.polyfit(np.log(w.lift), np.log(w.cop), 1)
print(f"{len(d)} COPs; {d.delivery_temp.notna().sum()} with a delivery temperature; "
      f"{d.source_temp.notna().sum()} with a source temperature; {d.lift.notna().sum()} with a lift")
print(f"fit on {len(w)} closed-cycle COPs: COP = {np.exp(a):.1f} * lift^{b:.3f}")
c = c.assign(band=pd.cut(c.delivery_temp, [0, 80, 100, 120, 150, 200, 400]))
print(c.groupby(["archetype", "band"], observed=True).cop.agg(["median", "count"]).round(2).to_string())
w = w.assign(lb=pd.cut(w.lift, [0, 30, 50, 70, 100, 200]))
print(w.groupby("lb", observed=True).cop.agg(["median", "min", "max", "count"]).round(2).to_string())
for cop in (3.5, 2.2):
    print(f"COP {cop}: implied lift {(np.exp(a) / cop) ** (1 / -b):.0f} K")
for L in (40, 50, 85, 135):
    print(f"lift {L} K: COP {np.exp(a) * L ** b:.2f}")
