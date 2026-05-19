"""Solar geometry.

All angles are handled in radians internally. Conventions follow
Duffie & Beckman, *Solar Engineering of Thermal Processes*:

- Declination from Cooper's equation.
- Surface azimuth ``gamma``: 0 = equator-facing, east negative, west
  positive (i.e. due south in the northern hemisphere is 0).
- Hour angle ``omega``: 0 at solar noon, negative in the morning,
  +15 degrees per hour.
"""

from __future__ import annotations

import math

SOLAR_CONSTANT = 1367.0  # W/m^2


def day_angle(day_of_year: int) -> float:
    """Fractional year position in radians."""
    return 2.0 * math.pi * (day_of_year - 1) / 365.0


def declination(day_of_year: int) -> float:
    """Solar declination in radians (Cooper's equation)."""
    return math.radians(23.45) * math.sin(
        2.0 * math.pi * (284 + day_of_year) / 365.0
    )


def eccentricity_correction(day_of_year: int) -> float:
    """Earth-Sun distance correction factor (dimensionless)."""
    b = day_angle(day_of_year)
    return (
        1.000110
        + 0.034221 * math.cos(b)
        + 0.001280 * math.sin(b)
        + 0.000719 * math.cos(2 * b)
        + 0.000077 * math.sin(2 * b)
    )


def hour_angle(solar_time_hours: float) -> float:
    """Hour angle in radians for a given solar time (decimal hours)."""
    return math.radians(15.0 * (solar_time_hours - 12.0))


def cos_zenith(latitude: float, decl: float, omega: float) -> float:
    """Cosine of the solar zenith angle.

    ``latitude`` is in radians. Returns a value that may be negative
    (sun below the horizon); callers should clamp as needed.
    """
    return (
        math.sin(latitude) * math.sin(decl)
        + math.cos(latitude) * math.cos(decl) * math.cos(omega)
    )


def cos_incidence(
    latitude: float,
    decl: float,
    omega: float,
    surface_tilt: float,
    surface_azimuth: float,
) -> float:
    """Cosine of the angle of incidence on a tilted surface.

    ``latitude``, ``surface_tilt`` (beta) and ``surface_azimuth``
    (gamma) are in radians, using the Duffie & Beckman convention.
    """
    return (
        math.sin(decl) * math.sin(latitude) * math.cos(surface_tilt)
        - math.sin(decl)
        * math.cos(latitude)
        * math.sin(surface_tilt)
        * math.cos(surface_azimuth)
        + math.cos(decl)
        * math.cos(latitude)
        * math.cos(surface_tilt)
        * math.cos(omega)
        + math.cos(decl)
        * math.sin(latitude)
        * math.sin(surface_tilt)
        * math.cos(surface_azimuth)
        * math.cos(omega)
        + math.cos(decl)
        * math.sin(surface_tilt)
        * math.sin(surface_azimuth)
        * math.sin(omega)
    )
