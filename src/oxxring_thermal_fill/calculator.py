#!/usr/bin/env python3
"""Zero-dependency O-ring thermal expansion & chemical swell groove-fill screener."""
from __future__ import annotations

import argparse
import json
import math
import sys
from typing import Any, Optional

__version__ = "1.1.0"

# Conservative linear CTE alpha_L (1e-6 / C) & typical upper continuous temperature (C)
ELASTOMER_THERMAL_SPECS: dict[str, dict[str, Any]] = {
    "NBR": {"alpha_l_ppm_c": 112.0, "max_cont_c": 100.0, "notes": "General mineral hydraulic oils & fuels up to +100 C"},
    "HNBR": {"alpha_l_ppm_c": 115.0, "max_cont_c": 150.0, "notes": "Higher-temp mineral/PAG oils & sour gas up to +150 C"},
    "EPDM": {"alpha_l_ppm_c": 160.0, "max_cont_c": 135.0, "notes": "Hot water, steam (peroxide grade), polar fluids; avoid mineral oils"},
    "FKM": {"alpha_l_ppm_c": 160.0, "max_cont_c": 200.0, "notes": "High-heat hydrocarbon oils, fuels & chemicals up to +200 C"},
    "VMQ": {"alpha_l_ppm_c": 250.0, "max_cont_c": 200.0, "notes": "Wide dry-heat envelope (-55 to +200 C); highest thermal swell"},
    "FFKM": {"alpha_l_ppm_c": 230.0, "max_cont_c": 260.0, "notes": "Extreme chemical & thermal resistance; expand groove width accordingly"},
}

LIMITS_FILL_PCT = {
    "static": 85.0,
    "dynamic": 80.0,
}


def screen_thermal_groove_fill(
    cs_mm: float,
    groove_depth_mm: float,
    groove_width_mm: float,
    material: str,
    temp_c: float,
    swell_pct: float = 0.0,
    service: str = "static",
    t_ref_c: float = 20.0,
) -> dict[str, Any]:
    """Screen ambient & hot-swelled O-ring groove fill and squeeze limits."""
    if cs_mm <= 0 or groove_depth_mm <= 0 or groove_width_mm <= 0:
        raise ValueError("cs_mm, groove_depth_mm, and groove_width_mm must be positive")
    if swell_pct < 0 or swell_pct > 200:
        raise ValueError("swell_pct must be between 0 and 200")
    mat_key = material.strip().upper()
    if mat_key not in ELASTOMER_THERMAL_SPECS:
        raise ValueError(f"Unsupported material '{material}'. Choose from: {sorted(ELASTOMER_THERMAL_SPECS)}")
    svc_key = service.strip().lower()
    if svc_key not in LIMITS_FILL_PCT:
        raise ValueError("service must be 'static' or 'dynamic'")

    spec = ELASTOMER_THERMAL_SPECS[mat_key]
    alpha_l = spec["alpha_l_ppm_c"]
    delta_t = max(0.0, temp_c - t_ref_c)

    # Volumetric expansion ~ 3 * alpha_L * dT (%)
    delta_v_thermal_pct = 3.0 * alpha_l * delta_t * 1e-4
    a_ring_20 = math.pi * (cs_mm / 2.0) ** 2
    a_groove = groove_depth_mm * groove_width_mm
    a_ring_hot = a_ring_20 * (1.0 + delta_v_thermal_pct / 100.0 + swell_pct / 100.0)

    squeeze_pct = 100.0 * (cs_mm - groove_depth_mm) / cs_mm
    fill_ambient_pct = 100.0 * a_ring_20 / a_groove
    fill_hot_pct = 100.0 * a_ring_hot / a_groove

    max_allowed_fill = LIMITS_FILL_PCT[svc_key]
    recommended_min_width_mm = a_ring_hot / (groove_depth_mm * (max_allowed_fill / 100.0))

    warnings: list[str] = []
    if fill_hot_pct > 100.0:
        warnings.append("CRITICAL_THERMAL_LOCK: Peak expanded seal volume exceeds 100% of groove capacity")
    elif fill_hot_pct > max_allowed_fill:
        warnings.append(f"OVERFILL_RISK: Peak fill {fill_hot_pct:.1f}% exceeds {svc_key} limit {max_allowed_fill:.1f}%")
    if temp_c > spec["max_cont_c"]:
        warnings.append(f"TEMP_OVER_CEILING: {temp_c:.1f} C exceeds generic {mat_key} continuous limit {spec['max_cont_c']:.0f} C")
    if squeeze_pct < 10.0:
        warnings.append(f"LOW_SQUEEZE: Ambient squeeze {squeeze_pct:.1f}% is below 10%")
    elif squeeze_pct > 30.0:
        warnings.append(f"HIGH_SQUEEZE: Ambient squeeze {squeeze_pct:.1f}% exceeds 30%")

    status = "PASS"
    if any(w.startswith(("CRITICAL", "OVERFILL")) for w in warnings):
        status = "FAIL"
    elif warnings:
        status = "CAUTION"

    return {
        "status": status,
        "material": mat_key,
        "service": svc_key,
        "inputs": {
            "cs_mm": round(cs_mm, 3),
            "groove_depth_mm": round(groove_depth_mm, 3),
            "groove_width_mm": round(groove_width_mm, 3),
            "temp_c": round(temp_c, 2),
            "t_ref_c": round(t_ref_c, 2),
            "swell_pct": round(swell_pct, 2),
        },
        "metrics": {
            "alpha_l_ppm_c": alpha_l,
            "thermal_vol_expansion_pct": round(delta_v_thermal_pct, 2),
            "total_vol_expansion_pct": round(delta_v_thermal_pct + swell_pct, 2),
            "ambient_squeeze_pct": round(squeeze_pct, 2),
            "ambient_fill_pct": round(fill_ambient_pct, 2),
            "hot_fill_pct": round(fill_hot_pct, 2),
            "max_allowed_fill_pct": max_allowed_fill,
            "recommended_min_width_mm": round(recommended_min_width_mm, 2),
        },
        "warnings": warnings,
        "material_notes": spec["notes"],
    }


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="oxxring-thermal-fill",
        description="OXXRING Thermal Expansion & Chemical Swell Groove-Fill Calculator",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--cs-mm", type=float, required=True, help="O-ring cross-section CS in mm")
    parser.add_argument("--groove-depth-mm", type=float, required=True, help="Compressed gland depth in mm")
    parser.add_argument("--groove-width-mm", type=float, required=True, help="Gland groove width in mm")
    parser.add_argument("--material", type=str, required=True, choices=sorted(ELASTOMER_THERMAL_SPECS))
    parser.add_argument("--temp-c", type=float, required=True, help="Peak operating temperature in deg C")
    parser.add_argument("--swell-pct", type=float, default=0.0, help="Fluid chemical volume swell pct (default 0.0)")
    parser.add_argument("--service", type=str, default="static", choices=["static", "dynamic"])
    parser.add_argument("--t-ref-c", type=float, default=20.0, help="Reference assembly temp C (default 20)")
    parser.add_argument("--json", action="store_true", help="Emit JSON result")
    args = parser.parse_args(argv)

    res = screen_thermal_groove_fill(
        cs_mm=args.cs_mm,
        groove_depth_mm=args.groove_depth_mm,
        groove_width_mm=args.groove_width_mm,
        material=args.material,
        temp_c=args.temp_c,
        swell_pct=args.swell_pct,
        service=args.service,
        t_ref_c=args.t_ref_c,
    )
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        m = res["metrics"]
        print(f"Status: {res['status']} ({res['material']} / {res['service']})")
        print(f"Ambient Squeeze: {m['ambient_squeeze_pct']}% | Ambient Fill: {m['ambient_fill_pct']}%")
        print(f"Thermal Delta-V: +{m['thermal_vol_expansion_pct']}% | Hot Peak Fill: {m['hot_fill_pct']}% (Limit <= {m['max_allowed_fill_pct']}%)")
        print(f"Recommended Min Groove Width: {m['recommended_min_width_mm']} mm")
        if res["warnings"]:
            for w in res["warnings"]:
                print("WARNING:", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
