# Tutorial 1 — Simulator Quickstart

## Prerequisites

- Python 3.9+
- `pip install -e ".[dev]"` from the repo root

## Run it

```bash
# With visualization (requires a display)
python -m simulator

# Headless — useful on RPi or in CI
python -m simulator --headless
```

You should see a pygame window with:
- **Green dots** — small spiders. The green bar above each is battery level.
- **Orange squares** — carriers.
- **Red nodes** — disease/insect hotspots (high data accumulation zones).
- **HUD** (top-left) — tick count, total transfers, KB delivered.

## Change the configuration

All parameters are in `simulator/config/default.yaml`:

```yaml
spiders:
  count: 6
  storage_capacity_mb: 32    # SD card size
  ble_radius_m: 5.0

dtn:
  algorithm: epidemic        # try: prophet, spray_and_wait
```

Edit the file and re-run — no code changes needed.

## Run a single experiment and compare algorithms

```bash
# Run 500 ticks with each algorithm and compare the printed summary
for alg in epidemic prophet spray_and_wait; do
  sed -i "s/algorithm: .*/algorithm: $alg/" simulator/config/default.yaml
  echo "=== $alg ===" && python -m simulator --headless
done
```

## Run the test suite

```bash
pytest -v
```

## Next steps

- **Add a DTN algorithm** → Tutorial 2
- **Run on a Raspberry Pi** → Tutorial 3
