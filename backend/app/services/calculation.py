"""Pure-function PV physics + financial calculation engine.

No database access, no API calls, no side effects. Input -> output only.
This module is the single source of truth for all energy and money math and
is intended to be fully unit-testable in isolation.
"""
from __future__ import annotations

# CO2 emitted per kWh of grid electricity displaced (US average, EPA eGRID).
CO2_KG_PER_KWH = 0.386
# Annual CO2 sequestered by one mature tree (EPA estimate).
CO2_KG_PER_TREE_YEAR = 21.0


def calculate_system_size(panel_count: int, panel_watt: float) -> float:
    """Return DC system size in kW."""
    return round((panel_count * panel_watt) / 1000.0, 3)


def calculate_loss_factors() -> dict[str, float]:
    """Return individual derate factors and their combined product.

    Each value is a "keep" fraction (e.g. 0.96 means 4% loss). The combined
    derate is the product of all factors and represents the DC->AC ratio.
    """
    factors = {
        "inverter_efficiency": 0.96,
        "wiring_losses": 0.98,
        "temperature_losses": 0.95,
        "soiling_losses": 0.97,
        "shading_losses": 0.97,
        "mismatch_losses": 0.98,
        "availability": 0.99,
    }
    combined = 1.0
    for v in factors.values():
        combined *= v
    factors["combined_derate"] = round(combined, 4)
    return factors


def calculate_annual_production(
    panel_yearly_energy_dc_kwh_list: list[float],
    derate_factor: float,
) -> float:
    """Sum DC energy from selected panels and apply the derate factor.

    Returns AC annual kWh.
    """
    total_dc = sum(panel_yearly_energy_dc_kwh_list)
    return round(total_dc * derate_factor, 1)


def _monthly_distribution(annual_kwh: float) -> list[float]:
    """Spread annual production across months using a typical seasonal curve
    (northern hemisphere). Weights sum to 1.0."""
    weights = [
        0.062, 0.068, 0.085, 0.094, 0.100, 0.101,
        0.103, 0.099, 0.089, 0.077, 0.063, 0.059,
    ]
    return [round(annual_kwh * w, 1) for w in weights]


def calculate_financials(
    annual_kwh: float,
    system_kw: float,
    electricity_rate: float,
    system_cost_per_watt: float,
    annual_degradation_rate: float = 0.005,
    panel_lifetime_years: int = 25,
    federal_itc_rate: float = 0.30,
    monthly_bill: float = 0.0,
    discount_rate: float = 0.05,
    utility_inflation_rate: float = 0.025,
) -> dict:
    """Return a full financial model for a PV system.

    All monetary values are in USD. Assumptions are explicit parameters so the
    UI can surface and override them.
    """
    system_cost_total = round(system_kw * 1000.0 * system_cost_per_watt, 2)
    federal_itc = round(system_cost_total * federal_itc_rate, 2)
    net_cost = round(system_cost_total - federal_itc, 2)

    annual_savings_year1 = round(annual_kwh * electricity_rate, 2)
    monthly_savings_year1 = round(annual_savings_year1 / 12.0, 2)

    yearly_breakdown: list[dict] = []
    cumulative = 0.0
    npv = -net_cost
    payback_period_years = 0.0
    payback_found = False
    lifetime_savings = 0.0

    for year in range(1, panel_lifetime_years + 1):
        degradation = (1 - annual_degradation_rate) ** (year - 1)
        energy_kwh = annual_kwh * degradation
        rate = electricity_rate * ((1 + utility_inflation_rate) ** (year - 1))
        savings = energy_kwh * rate
        cumulative += savings
        lifetime_savings += savings

        # NPV: discount each year's savings to present value.
        npv += savings / ((1 + discount_rate) ** year)

        # Payback: first year cumulative savings exceeds net cost.
        if not payback_found and cumulative >= net_cost:
            prev_cumulative = cumulative - savings
            fraction = (net_cost - prev_cumulative) / savings if savings else 0
            payback_period_years = round((year - 1) + fraction, 1)
            payback_found = True

        yearly_breakdown.append(
            {
                "year": year,
                "energy_kwh": round(energy_kwh, 1),
                "savings": round(savings, 2),
                "cumulative_savings": round(cumulative, 2),
            }
        )

    if not payback_found:
        payback_period_years = float(panel_lifetime_years) + 1  # never pays back

    lifetime_savings = round(lifetime_savings, 2)
    roi_pct = round(((lifetime_savings - net_cost) / net_cost) * 100, 1) if net_cost else 0.0

    # Levelized cost of energy: net cost / total lifetime energy produced.
    total_lifetime_energy = sum(r["energy_kwh"] for r in yearly_breakdown)
    lcoe = round(net_cost / total_lifetime_energy, 4) if total_lifetime_energy else 0.0

    co2_offset_kg_per_year = round(annual_kwh * CO2_KG_PER_KWH, 1)
    trees_equivalent = round(co2_offset_kg_per_year / CO2_KG_PER_TREE_YEAR, 1)

    return {
        "system_cost_total": system_cost_total,
        "federal_itc": federal_itc,
        "net_cost_after_incentives": net_cost,
        "annual_savings_year1": annual_savings_year1,
        "monthly_savings_year1": monthly_savings_year1,
        "payback_period_years": round(payback_period_years, 1),
        "lifetime_savings_25yr": lifetime_savings,
        "roi_25yr_pct": roi_pct,
        "npv_25yr": round(npv, 2),
        "lcoe": lcoe,
        "co2_offset_kg_per_year": co2_offset_kg_per_year,
        "trees_equivalent": trees_equivalent,
        "monthly_production_kwh": _monthly_distribution(annual_kwh),
        "assumptions": {
            "electricity_rate": electricity_rate,
            "system_cost_per_watt": system_cost_per_watt,
            "annual_degradation_rate": annual_degradation_rate,
            "federal_itc_rate": federal_itc_rate,
            "discount_rate": discount_rate,
            "utility_inflation_rate": utility_inflation_rate,
            "panel_lifetime_years": panel_lifetime_years,
            "monthly_bill": monthly_bill,
        },
        "yearly_breakdown": yearly_breakdown,
    }


def recommend_inverter(system_kw: float) -> dict:
    """Rule-based inverter recommendation."""
    if system_kw < 5:
        return {
            "type": "Microinverter",
            "model": "Enphase IQ8A",
            "notes": "Module-level power electronics ideal for small residential "
            "systems with complex roofs or partial shading.",
        }
    if system_kw < 15:
        return {
            "type": "String Inverter",
            "model": "SolarEdge SE10000H",
            "notes": "Single-string inverter with optimizers, well suited to "
            "mid-size residential installations.",
        }
    if system_kw < 50:
        return {
            "type": "String Inverter",
            "model": "SolarEdge SE33.3K",
            "notes": "Commercial three-phase string inverter for larger rooftops.",
        }
    return {
        "type": "Central / Multiple String Inverters",
        "model": "SMA Sunny Tripower CORE2 (x N)",
        "notes": "Large commercial array; use multiple string inverters or a "
        "central inverter sized to the array.",
    }
