# Solar Potential Estimator

A small, dependency-free Python tool that estimates the annual energy
yield of a rooftop solar PV system from a transparent clear-sky model.
Built as a learning project for renewable energy modelling.

## What it does

Given a location and panel configuration it computes:

- Annual AC energy yield (kWh)
- Specific yield (kWh per kWp installed) — handy for comparing sites
- A month-by-month breakdown

### How the model works

For every hour of a typical year it runs this pipeline:

1. **Solar geometry** — declination (Cooper), hour angle and solar
   zenith for the site latitude.
2. **Clear-sky irradiance** — global horizontal irradiance from the
   Haurwitz model.
3. **Diffuse split** — GHI is divided into direct and diffuse parts
   using the Erbs correlation.
4. **Transposition** — irradiance is projected onto the tilted panel
   with the isotropic (Liu-Jordan) sky model plus ground reflection.
5. **PV conversion** — plane-of-array irradiance is converted to AC
   energy using a single performance ratio that lumps temperature,
   soiling, inverter and wiring losses.

This is a clear-sky estimate: it ignores clouds and weather, so it
represents an optimistic upper bound. Treat results as ballpark
figures for comparing orientations and sites, not as a bankable
production forecast.

## Usage

### Command line

```bash
python -m solar_estimator --lat 37.77 --kw 5 --tilt 30 --azimuth 180
```

Options:

| Flag        | Meaning                                   | Default |
|-------------|-------------------------------------------|---------|
| `--lat`     | Site latitude in degrees (required)       | —       |
| `--kw`      | DC system size at STC, kilowatts (required) | —     |
| `--tilt`    | Panel tilt from horizontal, degrees       | 30      |
| `--azimuth` | Compass azimuth (180 = due south)         | 180     |
| `--pr`      | Performance ratio after losses            | 0.80    |
| `--albedo`  | Ground reflectance                        | 0.2     |

### As a library

```python
from solar_estimator import SystemConfig, estimate_annual_yield

config = SystemConfig(latitude_deg=37.77, system_kw=5.0, tilt_deg=30.0)
result = estimate_annual_yield(config)

print(result.annual_kwh)       # e.g. 8200.0
print(result.specific_yield)   # kWh per kWp
for month in result.monthly:
    print(month.month, month.kwh)
```

## Development

Run the test suite:

```bash
pip install -e ".[dev]"
pytest
```
