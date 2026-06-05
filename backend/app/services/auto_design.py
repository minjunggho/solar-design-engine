"""Auto-design engine: generates 3 design configurations from Solar API data."""
from __future__ import annotations

from typing import Any

from app.services import calculation
from app.services.solar_parser import (
    extract_panels,
    extract_roof_segments,
    get_panel_capacity_watts,
)


class AutoDesignService:
    """Generates Max Production, Best Payback, and Lowest Cost designs."""

    def generate_designs(
        self,
        building_insights: dict,
        monthly_bill: float,
        electricity_rate: float,
        system_cost_per_watt: float,
    ) -> dict[str, Any]:
        sp = building_insights.get("solarPotential", {})
        panel_watt = get_panel_capacity_watts(building_insights)
        roof_segments = extract_roof_segments(building_insights)
        all_panels = extract_panels(building_insights)

        # Sort panels by energy yield descending (best panels first).
        all_panels.sort(key=lambda p: p["yearly_energy_dc_kwh"], reverse=True)

        max_panels = sp.get("maxArrayPanelsCount", len(all_panels))
        max_panels = min(max_panels, len(all_panels))
        if max_panels == 0:
            return {"designs": [], "roof_segments": roof_segments, "panels": []}

        derate = calculation.calculate_loss_factors()["combined_derate"]

        # Annual kWh target to offset the customer's bill.
        target_annual_kwh = (
            (monthly_bill / electricity_rate) * 12 if electricity_rate else 0.0
        )

        designs = [
            self._build_design(
                "max_production",
                self._count_max_production(max_panels),
                all_panels,
                panel_watt,
                derate,
                roof_segments,
                electricity_rate,
                system_cost_per_watt,
                monthly_bill,
            ),
            self._build_design(
                "best_payback",
                self._count_best_payback(
                    all_panels, max_panels, panel_watt, derate,
                    electricity_rate, system_cost_per_watt, monthly_bill,
                ),
                all_panels,
                panel_watt,
                derate,
                roof_segments,
                electricity_rate,
                system_cost_per_watt,
                monthly_bill,
            ),
            self._build_design(
                "lowest_cost",
                self._count_lowest_cost(
                    all_panels, max_panels, derate, target_annual_kwh
                ),
                all_panels,
                panel_watt,
                derate,
                roof_segments,
                electricity_rate,
                system_cost_per_watt,
                monthly_bill,
            ),
        ]
        return {
            "designs": designs,
            "roof_segments": roof_segments,
            "panels": all_panels,
        }

    # ----- panel-count strategies -------------------------------------------

    def _count_max_production(self, max_panels: int) -> int:
        return max_panels

    def _count_best_payback(
        self,
        panels: list[dict],
        max_panels: int,
        panel_watt: float,
        derate: float,
        electricity_rate: float,
        cost_per_watt: float,
        monthly_bill: float,
    ) -> int:
        """Iterate panel counts and pick the one with minimum payback period."""
        best_count = max_panels
        best_payback = float("inf")
        start = max(1, max_panels // 10)
        for count in range(start, max_panels + 1, max(1, max_panels // 20)):
            energy_list = [p["yearly_energy_dc_kwh"] for p in panels[:count]]
            annual_kwh = calculation.calculate_annual_production(energy_list, derate)
            system_kw = calculation.calculate_system_size(count, panel_watt)
            fin = calculation.calculate_financials(
                annual_kwh, system_kw, electricity_rate, cost_per_watt,
                monthly_bill=monthly_bill,
            )
            payback = fin["payback_period_years"]
            if payback < best_payback:
                best_payback = payback
                best_count = count
        return best_count

    def _count_lowest_cost(
        self,
        panels: list[dict],
        max_panels: int,
        derate: float,
        target_annual_kwh: float,
    ) -> int:
        """Minimum panels needed to offset the bill; default to 60% if no bill."""
        if target_annual_kwh <= 0:
            return max(1, int(max_panels * 0.6))
        running = 0.0
        for i, panel in enumerate(panels, start=1):
            running += panel["yearly_energy_dc_kwh"] * derate
            if running >= target_annual_kwh:
                return min(i, max_panels)
        return max_panels

    # ----- design assembly ---------------------------------------------------

    def _build_design(
        self,
        design_type: str,
        panel_count: int,
        all_panels: list[dict],
        panel_watt: float,
        derate: float,
        roof_segments: list[dict],
        electricity_rate: float,
        cost_per_watt: float,
        monthly_bill: float,
    ) -> dict[str, Any]:
        panel_count = max(1, min(panel_count, len(all_panels)))
        selected = all_panels[:panel_count]
        energy_list = [p["yearly_energy_dc_kwh"] for p in selected]

        system_kw = calculation.calculate_system_size(panel_count, panel_watt)
        annual_kwh = calculation.calculate_annual_production(energy_list, derate)
        losses = calculation.calculate_loss_factors()
        financials = calculation.calculate_financials(
            annual_kwh, system_kw, electricity_rate, cost_per_watt,
            monthly_bill=monthly_bill,
        )
        inverter = calculation.recommend_inverter(system_kw)

        # Rank panels for map coloring (top 20% / mid / bottom 20%).
        ranked = self._rank_panels(selected)

        return {
            "design_type": design_type,
            "panel_count": panel_count,
            "panel_model": f"Generic {int(panel_watt)}W",
            "panel_watt": panel_watt,
            "system_kw": system_kw,
            "annual_kwh": annual_kwh,
            "roof_segments_json": roof_segments,
            "panels_json": ranked,
            "losses_json": losses,
            "financials_json": financials,
            "inverter_recommendation": f"{inverter['type']} — {inverter['model']}",
        }

    @staticmethod
    def _rank_panels(panels: list[dict]) -> list[dict]:
        n = len(panels)
        ranked = []
        for i, p in enumerate(panels):
            pct = i / n if n else 0
            tier = "top" if pct < 0.2 else ("bottom" if pct >= 0.8 else "mid")
            ranked.append({**p, "energy_tier": tier})
        return ranked
