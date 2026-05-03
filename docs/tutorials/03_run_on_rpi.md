# Tutorial 3 — Run on Raspberry Pi (3B+)

## Hardware assumptions

- Raspberry Pi 3B+, 1 GB RAM, Raspberry Pi OS (64-bit Lite recommended)
- Python 3.9+ (ships with current Raspberry Pi OS)
- BLE transport library provided by the Embedded team

## Install

```bash
# On the RPi
git clone <repo>
cd robogreeno-cloud

# Skip pygame (no display on headless RPi)
pip install pydantic paho-mqtt pyyaml numpy
```

pygame is only needed for visualization. The headless simulator and all
`comms/` and `storage/` modules have no pygame dependency.

## Run the simulator headless

```bash
python -m simulator --headless --config simulator/config/default.yaml
```

On RPi3B+ with 6 spiders and 500 ticks this takes ~2 s.

## Memory budget

| Component | Approx. RAM |
|---|---|
| Python interpreter | ~30 MB |
| Simulator (6 spiders, 500 ticks) | ~15 MB |
| MQTT client | ~5 MB |
| **Total** | **~50 MB** — well within 1 GB |

If you add many more spiders, watch `message_buffer` growth: Epidemic routing
copies every message on every contact, which can balloon on dense networks.
Spray-and-Wait or PRoPHET are more memory-friendly for large swarms.

## Swap the BLE transport

Replace `InMemoryBLE` with the Embedded team's RPi implementation:

```python
# On RPi, instead of InMemoryBLE:
from embedded_comms import RPiBLETransport  # provided by Embedded team
transport = RPiBLETransport(adapter="hci0")
```

The rest of the code is unchanged — `BLETransport` is the only interface boundary.

## Performance tips for RPi3B+

- Use `--headless` (no pygame).
- Set `simulation.fps: 0` in config when running headless — it removes the clock throttle.
- For field deployment, run as a systemd service so it restarts on crash.
