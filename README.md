# supercharger-trip-planner

A road-trip **charging calculator for Tesla drivers** (and other EVs). List the Superchargers along your route and it tells you where to stop, how long to charge and what battery level you arrive with. It accounts for **cold and hot weather**, **highway speed** and the **charging curve** slowing down at high state of charge. US units (miles, °F, mph) by default, metric with `--metric`.

> Unofficial fan project. Vehicle numbers are rough public estimates; edit `vehicles.py` to match your car.

## Features

- Presets: Model 3 RWD / Long Range, Model Y Long Range, Model S, Cybertruck
- Consumption model with temperature (cold battery and cabin heat, desert A/C) and speed (aero drag ∝ v²)
- Tapering charging curve, integrated in 1 % steps
- Greedy "charge only what you need" strategy: short stops in the fast part of the curve
- Arrival buffer (`--min-arrival`) and charge cap (default 90 %)
- Clear errors when a leg is too long for the car
- Miles/°F/mph by default, `--metric` for km/°C/km/h
- No dependencies, works offline

## Quick start

```bash
git clone https://github.com/lowemalone141-afk/supercharger-trip-planner
cd supercharger-trip-planner
# San Francisco Bay Area → Los Angeles on a chilly day
python -m trip_planner --car modely-lr \
  --legs "Gilroy:80,Kettleman City:113,Tejon Ranch:107,Los Angeles:70" --temp 40 --speed 75
# LA → Las Vegas in summer
python -m trip_planner --legs "Barstow:113,Baker:62,Las Vegas:94" --temp 95
```

## Example output

```text
🚗 Model Y Long Range (approx.) · 370 mi · 40 °F · 75 mph
⚡ Gilroy               arrive  52% → charge to  64%  (4 min)
⚡ Kettleman City       arrive  10% → charge to  62%  (12 min)
⚡ Tejon Ranch          arrive  10% → charge to  44%  (7 min)
🏁 arrive with 10% · charging 22 min · driving ~5.5 h · energy 133.6 kWh
```

## Options

| Flag | Default | Meaning |
|---|---|---|
| `--car` | `model3-lr` | vehicle preset |
| `--legs` | – | `"Charger:miles,Charger:miles,Destination:miles"` |
| `--start` | `90` | starting charge in % |
| `--min-arrival` | `10` | minimum arrival charge in % |
| `--temp` | `68` | outside temperature °F |
| `--speed` | `70` | cruise speed mph |
| `--metric` | off | km, km/h and °C instead |

Leg distances are approximate; check your navigation app for exact ones. No API keys or environment variables are needed.

## Tests

```bash
pip install -r requirements.txt
pytest
```

## Roadmap

- [ ] Look up real Supercharger locations from OpenStreetMap
- [ ] Elevation (Tejon Pass, Rockies) and wind correction
- [ ] Optimal (not only greedy) stop planning
- [ ] Small web UI

## License

MIT © 2026 Lowe Malone
