"use client";
import { Zap, DollarSign, TrendingDown, Check } from "lucide-react";
import type { Design } from "@/types";
import { cn, formatMoney, formatNumber, DESIGN_LABELS } from "@/lib/utils";
import { Button } from "@/components/ui/Button";

const ICONS: Record<string, React.ReactNode> = {
  max_production: <Zap size={18} />,
  best_payback: <TrendingDown size={18} />,
  lowest_cost: <DollarSign size={18} />,
  custom: <Zap size={18} />,
};

export function DesignCard({
  design,
  selected,
  onSelect,
}: {
  design: Design;
  selected: boolean;
  onSelect: () => void;
}) {
  const fin = design.financials_json;
  return (
    <button
      onClick={onSelect}
      className={cn(
        "w-full rounded-xl border-2 p-4 text-left transition-colors",
        selected ? "border-solar bg-solar/5" : "border-gray-200 bg-white hover:border-gray-300"
      )}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2 font-semibold text-ink">
          <span className="text-solar">{ICONS[design.design_type]}</span>
          {DESIGN_LABELS[design.design_type]}
        </div>
        {selected && (
          <span className="flex items-center gap-1 text-xs font-medium text-solar">
            <Check size={14} /> Selected
          </span>
        )}
      </div>
      <p className="mt-2 text-sm text-gray-600">
        {design.panel_count} panels · {design.system_kw.toFixed(1)} kW
      </p>
      <p className="text-sm text-gray-600">
        {formatNumber(design.annual_kwh)} kWh/year
      </p>
      {fin && (
        <div className="mt-3 grid grid-cols-2 gap-2 text-sm">
          <div>
            <p className="text-xs text-gray-400">Payback</p>
            <p className="font-medium text-ink">{fin.payback_period_years} yrs</p>
          </div>
          <div>
            <p className="text-xs text-gray-400">25-yr savings</p>
            <p className="font-medium text-ink">{formatMoney(fin.lifetime_savings_25yr)}</p>
          </div>
        </div>
      )}
    </button>
  );
}
