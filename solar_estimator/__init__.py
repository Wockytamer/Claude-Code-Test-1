"""Solar potential estimator.

Estimates annual photovoltaic energy yield for a location and panel
configuration using a simple, transparent clear-sky model.
"""

from .model import (
    AnnualEstimate,
    MonthlyYield,
    SystemConfig,
    estimate_annual_yield,
)

__all__ = [
    "SystemConfig",
    "MonthlyYield",
    "AnnualEstimate",
    "estimate_annual_yield",
]
