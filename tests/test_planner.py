import pytest

from trip_planner.__main__ import main, parse_legs
from trip_planner.planner import adjust_consumption, charge_minutes, plan_trip
from trip_planner.vehicles import PRESETS, Vehicle

CAR = Vehicle("Test", 75, 150, 250)


def test_cold_and_speed_increase_consumption():
    base = adjust_consumption(150, 20, 110)
    assert base == pytest.approx(150)
    assert adjust_consumption(150, -10, 110) > base
    assert adjust_consumption(150, 20, 130) > base
    assert adjust_consumption(150, -100, 110) == pytest.approx(150 * 1.35)


def test_charging_slows_down_at_high_soc():
    low = charge_minutes(CAR, 0.1, 0.3)
    high = charge_minutes(CAR, 0.7, 0.9)
    assert high > low * 1.5
    assert charge_minutes(CAR, 0.5, 0.4) == 0


def test_short_trip_no_stops():
    plan = plan_trip(CAR, [("Home", 100)])
    assert plan.stops == [] and plan.arrive_soc == pytest.approx(0.7, abs=0.01)


def test_long_trip_needs_stop():
    plan = plan_trip(CAR, [("Charger A", 350), ("Goal", 300)], start_soc=0.9)
    assert len(plan.stops) == 1
    stop = plan.stops[0]
    assert stop.arrive_soc >= 0.1 and stop.depart_soc <= 0.9
    assert plan.arrive_soc == pytest.approx(0.1, abs=0.01)


def test_impossible_leg():
    with pytest.raises(ValueError):
        plan_trip(CAR, [("A", 100), ("Far", 900)])


def test_parse_legs_and_cli_us_units(capsys):
    assert parse_legs("Barstow:113, Las Vegas:156") == [("Barstow", 113.0), ("Las Vegas", 156.0)]
    assert main(["--legs", "Barstow:113,Baker:62,Las Vegas:94", "--temp", "95"]) == 0
    out = capsys.readouterr().out
    assert "°F" in out and "mph" in out and " mi " in out


def test_cli_metric(capsys):
    assert main(["--metric", "--legs", "A:150,B:130", "--temp", "-5"]) == 0
    assert "km/h" in capsys.readouterr().out


def test_hot_weather_costs_energy():
    assert adjust_consumption(150, 38, 110) > adjust_consumption(150, 22, 110)


def test_presets_valid():
    for v in PRESETS.values():
        assert v.usable_kwh > 0 and v.charge_power_kw(0.99) < v.peak_kw


def test_first_leg_needs_more_start_charge():
    with pytest.raises(ValueError, match="start with more"):
        plan_trip(CAR, [("Far", 480)], start_soc=0.5)
