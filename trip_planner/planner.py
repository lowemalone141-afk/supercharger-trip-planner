"""Plan charging stops along a route of charger-to-charger legs."""
from __future__ import annotations

from dataclasses import dataclass

from .vehicles import Vehicle


@dataclass
class Stop:
    name: str
    arrive_soc: float
    depart_soc: float
    charge_min: float


@dataclass
class Plan:
    stops: list[Stop]
    arrive_soc: float
    drive_km: float
    charge_min: float
    energy_kwh: float

    def drive_hours(self, avg_kmh: float = 95) -> float:
        return self.drive_km / avg_kmh


KM_PER_MI = 1.609344


def f_to_c(f: float) -> float:
    return (f - 32) * 5 / 9


def adjust_consumption(wh_per_km: float, temp_c: float = 20, speed_kmh: float = 110) -> float:
    """Rough corrections: cold (+1.2 %/°C below 20 °C, max +35 %), heat/AC (+0.9 %/°C above 27 °C,
    max +15 %) and speed (aero drag ~ v²)."""
    climate = min(0.35, max(0.0, (20 - temp_c) * 0.012)) + min(0.15, max(0.0, (temp_c - 27) * 0.009))
    aero = 0.55 * ((speed_kmh / 110) ** 2 - 1)  # ~55 % of highway consumption is aero drag
    return wh_per_km * (1 + climate) * (1 + aero)


def charge_minutes(v: Vehicle, start: float, end: float, step: float = 0.01) -> float:
    """Integrate the charging curve from start to end SoC (fractions)."""
    if end <= start:
        return 0.0
    minutes, soc = 0.0, start
    while soc < end - 1e-9:
        d = min(step, end - soc)
        minutes += (v.usable_kwh * d) / v.charge_power_kw(soc + d / 2) * 60
        soc += d
    return minutes


def plan_trip(v: Vehicle, legs: list[tuple[str, float]], start_soc: float = 0.9, min_arrival: float = 0.10,
              temp_c: float = 20, speed_kmh: float = 110, max_charge: float = 0.9) -> Plan:
    """legs: [(destination_name, km)], each destination except the last is a charger.

    Greedy strategy: at each charger, charge only as much as needed to reach the next charger
    with `min_arrival` buffer (short stops in the fast part of the curve), capped at `max_charge`.
    """
    if not 0 < start_soc <= 1:
        raise ValueError("start_soc must be in (0, 1]")
    wh = adjust_consumption(v.wh_per_km, temp_c, speed_kmh)
    need = [km * wh / 1000 / v.usable_kwh for _, km in legs]  # SoC fraction per leg
    for (name, _), n in list(zip(legs, need))[1:]:
        if n + min_arrival > max_charge:
            raise ValueError(f"leg to {name} is too long for this car even with a {max_charge:.0%} charge")
    soc, stops = start_soc, []
    for i, ((name, _), n) in enumerate(zip(legs, need)):
        if soc - n < min_arrival - 1e-9:
            raise ValueError(f"cannot reach {name}: start with more charge")
        soc -= n
        if i == len(legs) - 1:
            break
        target = min(max_charge, need[i + 1] + min_arrival)
        mins = charge_minutes(v, soc, target) if target > soc else 0.0
        stops.append(Stop(name, round(soc, 3), round(max(soc, target), 3), round(mins, 1)))
        soc = max(soc, target)
    total_km = sum(km for _, km in legs)
    return Plan([s for s in stops if s.charge_min > 0], round(soc, 3), total_km,
                round(sum(s.charge_min for s in stops), 1), round(total_km * wh / 1000, 1))
