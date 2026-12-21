#!/usr/bin/env python3
"""Backwards-compatible CLI wrapper for oxxring_thermal_fill.calculator."""
from __future__ import annotations

import pathlib
import sys

_SRC = pathlib.Path(__file__).resolve().parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from oxxring_thermal_fill.calculator import (  # noqa: E402, F401
    ELASTOMER_THERMAL_SPECS,
    LIMITS_FILL_PCT,
    main,
    screen_thermal_groove_fill,
)

if __name__ == "__main__":
    sys.exit(main())
