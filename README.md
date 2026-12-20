# OXXRING O-Ring Thermal Expansion & Swell Groove-Fill Calculator

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25460745.svg)](https://doi.org/10.5281/zenodo.25460745)

Zero-dependency Python 3 engineering utility for checking whether **elastomer thermal expansion** (roughly 5–10x higher than steel housings) combined with **fluid/chemical swell** pushes a compressed O-ring past the safe **85% static / 80% dynamic gland-fill threshold** at peak operating temperature.

## Quick Usage

```bash
python scripts/thermal_groove_fill.py --cs-mm 3.53 --groove-depth-mm 2.85 --groove-width-mm 4.80 --material VMQ --temp-c 180 --swell-pct 5 --service static --json
```

Run automated tests:

```bash
python -m unittest discover -s tests -v
```

## Live Engineering Tools & Standards on OXXRING

- [O-Ring Groove Design Calculator](https://oxxring.com/pages/o-ring-groove-design-calculator)
- [O-Ring Size Charts (AS568 & Metric ISO 3601)](https://oxxring.com/pages/o-ring-size-charts)
- [Elastomer Temperature Selection Guide](https://oxxring.com/pages/temperature-guide)
- [Chemical Compatibility Reference](https://oxxring.com/pages/chemical-compatibility)
- [Shop Exact-Size FKM O-Rings](https://oxxring.com/collections/fkm) · [Shop Silicone (VMQ) O-Rings](https://oxxring.com/collections/silicone) · [Shop EPDM O-Rings](https://oxxring.com/collections/epdm)
- [Static Zero-Rate-Limit Datasets](https://oxxring.github.io/)

## Engineering Scope Boundary

Provides conservative first-pass volumetric thermal expansion and swell screening across generic industrial polymer families (`NBR`, `HNBR`, `EPDM`, `FKM`, `VMQ`, `FFKM`) under the MIT License. Confirm compound-specific CTE, fluid swell, and gland corner radii with qualified ASTM D471 immersion testing prior to safety-critical hardware release.
