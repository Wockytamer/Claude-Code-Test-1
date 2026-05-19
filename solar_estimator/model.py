"""Annual PV yield model.

Integrates plane-of-array irradiance over every hour of a typical
(non-leap) year and converts it to AC energy using a single
performance ratio that lumps temperature, soiling, inverter and
wiring losses.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .geometry import (
    cos_incidence,
    cos_zenith,
    declination,
    hour_angle,
)
from .irradiance import clearsky_ghi, poa_irradiance

# Day-of-year index for the first day of each month (non-leap year).
_MONTH_START = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
_MONTH_NAMES = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


@dataclass(frozen=True)
class SystemConfig:
    """A photovoltaic array at a location.

    Attributes:
        latitude_deg: Site latitude in degrees (negative = south).
        system_kw: DC rated capacity at STC, in kilowatts.
        tilt_deg: Panel tilt from horizontal, in degrees.
        azimuth_deg: Panel compass azimuth in degrees (180 = due
            south, 90 = east, 270 = west).
        performance_ratio: Fraction of ideal yield actually delivered
            after all system losses (typical range 0.70-0.85).
        albedo: Ground reflectance (0.2 is a common default).
    """

    latitude_deg: float
    system_kw: float
    tilt_deg: float = 30.0
    azimuth_deg: float = 180.0
    performance_ratio: float = 0.80
    albedo: float = 0.2

    def __post_init__(self) -> None:
        if not -90.0 <= self.latitude_deg <= 90.0:
            raise ValueError("latitude_deg must be between -90 and 90")
        if self.system_kw <= 0.0:
            raise ValueError("system_kw must be positive")
        if not 0.0 <= self.tilt_deg <= 90.0:
            raise ValueError("tilt_deg must be between 0 and 90")
        if not 0.0 <= self.azimuth_deg <= 360.0:
            raise ValueError("azimuth_deg must be between 0 and 360")
        if not 0.0 < self.performance_ratio <= 1.0:
            raise ValueError("performance_ratio must be in (0, 1]")
        if not 0.0 <= self.albedo <= 1.0:
            raise ValueError("albedo must be between 0 and 1")


@dataclass(frozen=True)
class MonthlyYield:
    """Energy yield for a single calendar month."""

    month: str
    kwh: float


@dataclass(frozen=True)
class AnnualEstimate:
    """Result of an annual yield estimate."""

    annual_kwh: float
    specific_yield: float  # kWh per kWp installed
    monthly: list[MonthlyYield]


def _month_of_day(day_of_year: int) -> int:
    """Return the zero-based month index for a day of the year."""
    month = 0
    for i, start in enumerate(_MONTH_START):
        if day_of_year >= start:
            month = i
    return month


def estimate_annual_yield(config: SystemConfig) -> AnnualEstimate:
    """Estimate annual AC energy yield for ``config``.

    Integration uses hourly steps at the midpoint of each hour
    (00:30, 01:30, ... 23:30 solar time) across 365 days.
    """
    latitude = math.radians(config.latitude_deg)
    tilt = math.radians(config.tilt_deg)
    # Convert compass azimuth (180 = south) to the Duffie & Beckman
    # surface azimuth (0 = south, west positive).
    gamma = math.radians(config.azimuth_deg - 180.0)

    monthly_kwh = [0.0] * 12

    for day in range(1, 366):
        decl = declination(day)
        month = _month_of_day(day)
        for step in range(24):
            solar_time = step + 0.5
            omega = hour_angle(solar_time)
            cos_z = cos_zenith(latitude, decl, omega)
            if cos_z <= 0.0:
                continue
            ghi = clearsky_ghi(cos_z)
            if ghi <= 0.0:
                continue
            cos_i = cos_incidence(latitude, decl, omega, tilt, gamma)
            poa = poa_irradiance(
                ghi, cos_z, cos_i, tilt, day, config.albedo
            )
            # poa is W/m^2 over a 1-hour step -> Wh/m^2. Dividing by
            # the 1000 W/m^2 STC reference turns it into peak-sun
            # hours, which times kWp and the performance ratio gives
            # kWh.
            monthly_kwh[month] += (
                poa / 1000.0 * config.system_kw * config.performance_ratio
            )

    annual = sum(monthly_kwh)
    monthly = [
        MonthlyYield(_MONTH_NAMES[i], round(monthly_kwh[i], 1))
        for i in range(12)
    ]
    return AnnualEstimate(
        annual_kwh=round(annual, 1),
        specific_yield=round(annual / config.system_kw, 1),
        monthly=monthly,
    )
