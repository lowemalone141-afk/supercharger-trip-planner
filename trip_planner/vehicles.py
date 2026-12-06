"""Approximate vehicle presets. Values are rough public estimates, edit them for your own car."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Vehicle:
    name: str
    usable_kwh: float          # usable battery capacity
    wh_per_km: float           # average highway consumption at ~110 km/h
    peak_kw: float             # peak DC charging power

    def charge_power_kw(self, soc: float) -> float:
        """Simplified charging curve: full power to 20 %, then tapering linearly to ~18 % of peak at 100 %."""
        if soc < 0.2:
            return self.peak_kw
        return self.peak_kw * (1 - 0.82 * (soc - 0.2) / 0.8)


PRESETS = {
    "model3-lr": Vehicle("Model 3 Long Range (approx.)", 75, 155, 250),
    "model3-rwd": Vehicle("Model 3 RWD (approx.)", 57, 145, 170),
    "modely-lr": Vehicle("Model Y Long Range (approx.)", 75, 170, 250),
    "models": Vehicle("Model S (approx.)", 95, 175, 250),
    "cybertruck": Vehicle("Cybertruck AWD (approx.)", 122, 270, 250),
}
