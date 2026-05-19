"""Command-line interface for the solar potential estimator.

Example:

    python -m solar_estimator --lat 37.77 --kw 5 --tilt 30 --azimuth 180
"""

from __future__ import annotations

import argparse
import sys

from .model import SystemConfig, estimate_annual_yield


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="solar_estimator",
        description=(
            "Estimate annual solar PV energy yield from a simple "
            "clear-sky model."
        ),
    )
    parser.add_argument(
        "--lat",
        type=float,
        required=True,
        help="Site latitude in degrees (negative = southern hemisphere)",
    )
    parser.add_argument(
        "--kw",
        type=float,
        required=True,
        help="DC system size at STC, in kilowatts",
    )
    parser.add_argument(
        "--tilt",
        type=float,
        default=30.0,
        help="Panel tilt from horizontal in degrees (default: 30)",
    )
    parser.add_argument(
        "--azimuth",
        type=float,
        default=180.0,
        help="Panel compass azimuth in degrees, 180 = south (default: 180)",
    )
    parser.add_argument(
        "--pr",
        type=float,
        default=0.80,
        help="Performance ratio after all losses (default: 0.80)",
    )
    parser.add_argument(
        "--albedo",
        type=float,
        default=0.2,
        help="Ground reflectance (default: 0.2)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        config = SystemConfig(
            latitude_deg=args.lat,
            system_kw=args.kw,
            tilt_deg=args.tilt,
            azimuth_deg=args.azimuth,
            performance_ratio=args.pr,
            albedo=args.albedo,
        )
    except ValueError as exc:
        parser.error(str(exc))

    result = estimate_annual_yield(config)

    print(
        f"Location: {args.lat:.2f}deg lat | "
        f"{args.kw:g} kWp | tilt {args.tilt:g}deg | "
        f"azimuth {args.azimuth:g}deg | PR {args.pr:g}"
    )
    print("-" * 48)
    for m in result.monthly:
        bar = "#" * int(round(m.kwh / max(result.annual_kwh, 1) * 100))
        print(f"  {m.month}  {m.kwh:8.1f} kWh  {bar}")
    print("-" * 48)
    print(f"  Annual yield   : {result.annual_kwh:,.1f} kWh")
    print(
        f"  Specific yield : {result.specific_yield:,.1f} kWh/kWp/year"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
