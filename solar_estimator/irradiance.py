"""Irradiance model.

Pipeline for a single instant:

1. Clear-sky global horizontal irradiance (GHI) via the Haurwitz model.
2. Split GHI into diffuse / direct using the Erbs correlation.
3. Transpose to the tilted plane using the isotropic (Liu-Jordan) sky
   model plus ground reflection.
"""

from __future__ import annotations

import math

from .geometry import SOLAR_CONSTANT, eccentricity_correction


def clearsky_ghi(cos_z: float) -> float:
    """Clear-sky GHI in W/m^2 (Haurwitz model).

    Returns 0 when the sun is at or below the horizon.
    """
    if cos_z <= 0.0:
        return 0.0
    return 1098.0 * cos_z * math.exp(-0.059 / cos_z)


def diffuse_fraction(ghi: float, cos_z: float, day_of_year: int) -> float:
    """Diffuse fraction of GHI via the Erbs correlation.

    Uses the clearness index ``kt`` (ratio of GHI to extraterrestrial
    horizontal irradiance).
    """
    if ghi <= 0.0 or cos_z <= 0.0:
        return 1.0
    g0 = SOLAR_CONSTANT * eccentricity_correction(day_of_year) * cos_z
    if g0 <= 0.0:
        return 1.0
    kt = ghi / g0
    if kt <= 0.22:
        df = 1.0 - 0.09 * kt
    elif kt <= 0.80:
        df = (
            0.9511
            - 0.1604 * kt
            + 4.388 * kt**2
            - 16.638 * kt**3
            + 12.336 * kt**4
        )
    else:
        df = 0.165
    return min(max(df, 0.0), 1.0)


def poa_irradiance(
    ghi: float,
    cos_z: float,
    cos_incidence: float,
    surface_tilt_rad: float,
    day_of_year: int,
    albedo: float = 0.2,
) -> float:
    """Plane-of-array irradiance in W/m^2 (isotropic sky model)."""
    if ghi <= 0.0 or cos_z <= 0.0:
        return 0.0

    df = diffuse_fraction(ghi, cos_z, day_of_year)
    dhi = df * ghi
    dni = (ghi - dhi) / cos_z

    beam = dni * max(cos_incidence, 0.0)
    sky_diffuse = dhi * (1.0 + math.cos(surface_tilt_rad)) / 2.0
    ground = ghi * albedo * (1.0 - math.cos(surface_tilt_rad)) / 2.0

    return beam + sky_diffuse + ground
