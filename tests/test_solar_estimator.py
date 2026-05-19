import math

import pytest

from solar_estimator import SystemConfig, estimate_annual_yield
from solar_estimator.geometry import (
    cos_zenith,
    declination,
    hour_angle,
)
from solar_estimator.irradiance import clearsky_ghi


def test_declination_range():
    # Declination stays within +/- 23.45 degrees all year.
    for day in range(1, 366):
        assert abs(math.degrees(declination(day))) <= 23.46


def test_clearsky_ghi_zero_at_night():
    assert clearsky_ghi(-0.5) == 0.0
    assert clearsky_ghi(0.0) == 0.0


def test_clearsky_ghi_peaks_at_zenith():
    overhead = clearsky_ghi(1.0)
    low_sun = clearsky_ghi(0.2)
    assert overhead > low_sun > 0.0
    # Sanity: a sun directly overhead should not exceed the solar
    # constant.
    assert overhead < 1367.0


def test_yield_is_positive():
    config = SystemConfig(latitude_deg=37.77, system_kw=5.0)
    result = estimate_annual_yield(config)
    assert result.annual_kwh > 0.0
    assert result.specific_yield > 0.0


def test_monthly_sums_to_annual():
    config = SystemConfig(latitude_deg=40.0, system_kw=4.0)
    result = estimate_annual_yield(config)
    total = sum(m.kwh for m in result.monthly)
    assert result.annual_kwh == pytest.approx(total, rel=1e-3)


def test_specific_yield_scales_out_system_size():
    small = estimate_annual_yield(
        SystemConfig(latitude_deg=35.0, system_kw=2.0)
    )
    big = estimate_annual_yield(
        SystemConfig(latitude_deg=35.0, system_kw=20.0)
    )
    # Specific yield (kWh/kWp) is independent of array size.
    assert small.specific_yield == pytest.approx(
        big.specific_yield, rel=1e-3
    )
    # Reported values are rounded to 0.1 kWh, so allow a small
    # absolute tolerance on the exact 10x scaling.
    assert big.annual_kwh == pytest.approx(
        small.annual_kwh * 10.0, abs=1.0
    )


def test_south_beats_north_in_northern_hemisphere():
    south = estimate_annual_yield(
        SystemConfig(latitude_deg=45.0, system_kw=5.0, azimuth_deg=180.0)
    )
    north = estimate_annual_yield(
        SystemConfig(latitude_deg=45.0, system_kw=5.0, azimuth_deg=0.0)
    )
    assert south.annual_kwh > north.annual_kwh


def test_summer_outproduces_winter_in_northern_hemisphere():
    result = estimate_annual_yield(
        SystemConfig(latitude_deg=50.0, system_kw=5.0)
    )
    by_name = {m.month: m.kwh for m in result.monthly}
    assert by_name["Jun"] > by_name["Dec"]


def test_tilt_near_latitude_beats_flat_and_vertical():
    lat = 40.0
    flat = estimate_annual_yield(
        SystemConfig(latitude_deg=lat, system_kw=5.0, tilt_deg=0.0)
    )
    optimal = estimate_annual_yield(
        SystemConfig(latitude_deg=lat, system_kw=5.0, tilt_deg=lat)
    )
    vertical = estimate_annual_yield(
        SystemConfig(latitude_deg=lat, system_kw=5.0, tilt_deg=90.0)
    )
    assert optimal.annual_kwh > flat.annual_kwh
    assert optimal.annual_kwh > vertical.annual_kwh


def test_invalid_config_rejected():
    with pytest.raises(ValueError):
        SystemConfig(latitude_deg=200.0, system_kw=5.0)
    with pytest.raises(ValueError):
        SystemConfig(latitude_deg=40.0, system_kw=-1.0)
    with pytest.raises(ValueError):
        SystemConfig(latitude_deg=40.0, system_kw=5.0, performance_ratio=0.0)


def test_geometry_helpers_consistent_at_solar_noon():
    # At solar noon the hour angle is zero.
    assert hour_angle(12.0) == pytest.approx(0.0)
    # At the equator on an equinox-ish day the noon sun is near
    # overhead, so cos(zenith) is close to 1.
    decl = declination(80)  # ~ 21 March
    cz = cos_zenith(math.radians(0.0), decl, hour_angle(12.0))
    assert cz > 0.9
