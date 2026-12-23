"""Node units per product unit, for every archetype at every node it serves.

Most archetypes serve a node in their own product unit (factor 1). Where
records/archetype-service.csv restates an archetype at a node, the factor turns
its per-product-unit values into per-node-unit values:

    a number                 that number
    a conversion-factor id   its value (bands.factor_value), e.g. cf-useful-per-shaft_*
    process-heat             k = specific-energy-consumption x efficiency / 100, GJ of
                             process heat per product unit (ruling E2: light-industrial
                             heat sub-nodes per GJ of process heat); the efficiency from
                             the archetype, else records/reference/process-heat-efficiency.csv,
                             following its factor-from

A model divides the archetype's per-product-unit values by the factor and
multiplies its annual output by it. This module writes archetype-service-unit.csv
(branch, archetype, factor, how) from the outputs the build has just written, so a
model needs no records to apply it. It moved here from CIMS's adapter
(utils/techdb_export.unit_factor) in the repo split (2026-12-22); the factor and
the `how` text are the adapter's, unchanged. Where a factor cannot be found the
row says why and leaves the factor blank.
"""
from __future__ import annotations

from .bands import factor_value
from .common import OUTPUT, RECORDS, REFERENCE, fnum, read, write

COLS = ["branch", "archetype", "factor", "how"]


def _matches(pattern: str, branch: str) -> bool:
    """`*` is exactly one segment, as in the hierarchy (pipeline/hierarchy.py)."""
    p, b = pattern.split("."), branch.split(".")
    return len(p) == len(b) and all(x == "*" or x == y for x, y in zip(p, b))


def rows() -> list[dict]:
    params: dict[tuple[str, str, str], float | None] = {}
    for r in read(OUTPUT / "archetype-parameter.csv"):
        params.setdefault((r["archetype"], r["parameter"], r["target"]), fnum(r["central"]))
    product_unit = {r["archetype"]: r.get("product-unit", "") for r in read(OUTPUT / "archetype.csv")}
    svc: dict[str, list[dict]] = {}
    for r in read(RECORDS / "archetype-service.csv"):
        svc.setdefault(r["archetype"], []).append(r)
    phe = {r["archetype"]: r for r in read(REFERENCE / "process-heat-efficiency.csv")}

    def param(a, p, t=""):
        return params.get((a, p, t))

    def phe_efficiency(a, depth=0):
        if a in phe:
            r = phe[a]
            if r.get("factor-from") and depth < 3:
                return phe_efficiency(r["factor-from"], depth + 1)
            return a, fnum(r.get("efficiency"))
        return a, None

    out = []
    for h in read(OUTPUT / "cims-hierarchy_technology.csv"):
        a, node = h["technology"], h["branch"]
        if not a:
            continue
        mine = svc.get(a, [])
        hit = [r for r in mine if r["branch"] == node] or [r for r in mine if _matches(r["branch"], node)]
        f = hit[0].get("factor", "") if hit else ""
        if not f:
            continue                                   # factor 1: no row
        if f != "process-heat":
            if fnum(f) is not None:
                out.append({"branch": node, "archetype": a, "factor": repr(float(f)),
                            "how": f"archetype-service.csv factor {f}"})
            else:
                v = factor_value(f)
                out.append({"branch": node, "archetype": a, "factor": repr(v),
                            "how": f"archetype-service.csv factor {f} ({v:.4g})"})
            continue
        host, judged = phe_efficiency(a)
        sec = param(host, "specific-energy-consumption")
        eff = param(host, "efficiency") or judged
        if not sec or not eff:
            out.append({"branch": node, "archetype": a, "factor": "",
                        "how": f"no process-heat factor (SEC {sec}, efficiency {eff})"})
            continue
        k = sec * eff / 100
        out.append({"branch": node, "archetype": a, "factor": repr(k),
                    "how": f"process heat per {product_unit.get(a, '')}: SEC {sec:.4g} x efficiency {eff:.4g}% (from {host})"})
    return out


def write_units(outdir=OUTPUT) -> int:
    r = rows()
    write(outdir / "archetype-service-unit.csv", COLS, r)
    return len(r)
