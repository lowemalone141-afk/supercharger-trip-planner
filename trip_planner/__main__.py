"""CLI (US units by default):
  python -m trip_planner --car model3-lr --legs "Barstow:113,Baker:62,Las Vegas:94" --temp 95
  python -m trip_planner --metric --legs "Charger A:200,Goal:150" --temp -5 --speed 110
"""
from __future__ import annotations

import argparse

from .planner import KM_PER_MI, f_to_c, plan_trip
from .vehicles import PRESETS


def parse_legs(text: str) -> list[tuple[str, float]]:
    legs = []
    for part in text.split(","):
        name, dist = part.rsplit(":", 1)
        legs.append((name.strip(), float(dist)))
    return legs


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="supercharger-trip-planner")
    p.add_argument("--car", default="model3-lr", choices=sorted(PRESETS))
    p.add_argument("--legs", required=True, help='"Charger A:miles,Charger B:miles,Destination:miles"')
    p.add_argument("--start", type=float, default=90, help="start charge in %%")
    p.add_argument("--min-arrival", type=float, default=10, help="arrival buffer in %%")
    p.add_argument("--temp", type=float, help="outside temperature (°F, or °C with --metric)")
    p.add_argument("--speed", type=float, help="cruise speed (mph, or km/h with --metric)")
    p.add_argument("--metric", action="store_true", help="use km, km/h and °C")
    a = p.parse_args(argv)
    v = PRESETS[a.car]
    if a.metric:
        temp_c, speed_kmh, to_km = (20 if a.temp is None else a.temp), (a.speed or 110), 1.0
        dist_u, temp_s, speed_s = "km", f"{temp_c:.0f} °C", f"{speed_kmh:.0f} km/h"
    else:
        temp_f, mph = (68 if a.temp is None else a.temp), (a.speed or 70)
        temp_c, speed_kmh, to_km = f_to_c(temp_f), mph * KM_PER_MI, KM_PER_MI
        dist_u, temp_s, speed_s = "mi", f"{temp_f:.0f} °F", f"{mph:.0f} mph"
    legs = [(n, d * to_km) for n, d in parse_legs(a.legs)]
    try:
        plan = plan_trip(v, legs, a.start / 100, a.min_arrival / 100, temp_c, speed_kmh)
    except ValueError as e:
        print(f"⚠️  {e}"); return 1
    print(f"🚗 {v.name} · {plan.drive_km / to_km:.0f} {dist_u} · {temp_s} · {speed_s}")
    for s in plan.stops:
        print(f"⚡ {s.name:<20} arrive {s.arrive_soc:>4.0%} → charge to {s.depart_soc:>4.0%}  ({s.charge_min:.0f} min)")
    print(f"🏁 arrive with {plan.arrive_soc:.0%} · charging {plan.charge_min:.0f} min · "
          f"driving ~{plan.drive_hours(speed_kmh * 0.9):.1f} h · energy {plan.energy_kwh} kWh")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
