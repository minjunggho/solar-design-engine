"""Unit tests for the pure calculation engine."""
from app.services import calculation


def test_system_size():
    assert calculation.calculate_system_size(24, 400) == 9.6


def test_loss_factors_combined():
    losses = calculation.calculate_loss_factors()
    assert 0.78 <= losses["combined_derate"] <= 0.82
    assert set(losses) >= {"inverter_efficiency", "combined_derate"}


def test_annual_production_applies_derate():
    panels = [500.0, 480.0, 460.0]
    out = calculation.calculate_annual_production(panels, 0.8)
    assert out == round(1440.0 * 0.8, 1)


def test_financials_shape_and_payback():
    fin = calculation.calculate_financials(
        annual_kwh=14000, system_kw=9.6,
        electricity_rate=0.15, system_cost_per_watt=3.5, monthly_bill=200,
    )
    assert fin["system_cost_total"] == 9.6 * 1000 * 3.5
    assert fin["federal_itc"] > 0
    assert fin["net_cost_after_incentives"] < fin["system_cost_total"]
    assert len(fin["yearly_breakdown"]) == 25
    assert len(fin["monthly_production_kwh"]) == 12
    assert fin["payback_period_years"] > 0


def test_inverter_tiers():
    assert "Micro" in calculation.recommend_inverter(3)["type"]
    assert "String" in calculation.recommend_inverter(10)["type"]
    assert calculation.recommend_inverter(100)["type"].startswith("Central")
