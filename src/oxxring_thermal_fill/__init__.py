"""OXXRING O-Ring Thermal Expansion & Chemical Swell Groove-Fill Calculator."""

from .calculator import (
    ELASTOMER_THERMAL_SPECS,
    LIMITS_FILL_PCT,
    screen_thermal_groove_fill,
)

__version__ = "1.1.0"
__all__ = [
    "__version__",
    "ELASTOMER_THERMAL_SPECS",
    "LIMITS_FILL_PCT",
    "screen_thermal_groove_fill",
]
