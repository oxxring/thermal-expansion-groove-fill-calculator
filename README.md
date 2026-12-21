# OXXRING O-Ring Thermal Expansion & Swell Groove-Fill Calculator (`oxxring-thermal-fill`)

[![PyPI version](https://img.shields.io/pypi/v/oxxring-thermal-fill.svg)](https://pypi.org/project/oxxring-thermal-fill/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25460745.svg)](https://doi.org/10.5281/zenodo.25460745)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Zero-dependency Python 3 library and CLI screening coupled **elastomer volumetric thermal expansion (`3 × α_L × ΔT`) + fluid chemical swell** against conservative **85% static / 80% dynamic** thermal-lock groove-fill ceilings across **NBR, HNBR, EPDM, FKM, VMQ, and FFKM**.

> **Related Engineering Resources:** [Interactive Groove Design Calculator](https://oxxring.com/pages/o-ring-groove-design-calculator) · [Industrial Heat Exchanger O-Ring Guide](https://oxxring.com/blogs/knowledge-base/industrial-heat-exchanger-plate-shell-tube-o-ring-guide) · [OXXRING Open Portal](https://oxxring.github.io/) · [Groove DXF Generator](https://pypi.org/project/oxxring-groove-dxf/)

## Key Engineering Features

- **Coupled Thermal + Chemical Expansion**: Elastomers expand 10×–20× faster than steel housings (`α_L = 112–250 ppm/°C`). Screens ambient fill vs. peak hot/swollen gland fill simultaneously.
- **Thermal-Lock Detection (>100% Fill)**: Flags catastrophic over-compression (`CRITICAL_THERMAL_LOCK`) and computes the exact `recommended_min_width_mm` needed to keep hot fill within limits.
- **6 ASTM D1418 Families**: Generic first-pass thermal expansion & upper continuous temperature guardrails for `NBR`, `HNBR`, `EPDM`, `FKM`, `VMQ`, and `FFKM` with zero third-party trademarks.
- **Zero Dependencies**: Pure Python 3 standard library (`>= 3.9`).

## Quick Start (`pip` or `uvx`)

```bash
# Install from PyPI
pip install oxxring-thermal-fill

# Or run directly via uvx without installing
uvx oxxring-thermal-fill --cs-mm 3.53 --groove-depth-mm 2.85 --groove-width-mm 4.30 --material VMQ --temp-c 190 --swell-pct 5 --json

# Check FKM dynamic groove at 160 C with 3% fluid swell
oxxring-thermal-fill --cs-mm 2.62 --groove-depth-mm 2.24 --groove-width-mm 3.20 --material FKM --temp-c 160 --swell-pct 3 --service dynamic
```

## Python Library Usage

```python
from oxxring_thermal_fill import screen_thermal_groove_fill

res = screen_thermal_groove_fill(
    cs_mm=3.53,
    groove_depth_mm=2.85,
    groove_width_mm=4.30,
    material="VMQ",
    temp_c=190.0,
    swell_pct=5.0,
    service="static",
)
print(res["status"], res["metrics"]["hot_fill_pct"], res["metrics"]["recommended_min_width_mm"])
```

## Run Verification Tests

```bash
python -B -m unittest discover -s tests -v
```

## Engineering Boundary

First-pass screening tool under MIT License. Always validate final gland dimensions and thermal expansion coefficients against official ISO 3601 / SAE AS568 documents and compound-specific test reports.
