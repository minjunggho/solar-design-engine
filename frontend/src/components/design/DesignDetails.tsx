"use client";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Info } from "lucide-react";
import type { Design } from "@/types";
import { formatMoney, formatNumber } from "@/lib/utils";
import { Tabs } from "@/components/ui/Tabs";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function Estimate() {
  return (
    <span className="ml-1 inline-flex items-center text-gray-400" title="Based on Google Maps Solar API model. Actual production may vary. Final design subject to site survey.">
      <Info size={13} />
    </span>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between border-b border-gray-50 py-2 text-sm">
      <span className="text-gray-500">{label}</span>
      <span className="font-medium text-ink">{value}</span>
    </div>
  );
}

export function DesignDetails({ design }: { design: Design }) {
  const fin = design.financials_json;
  const losses = design.losses_json;

  const systemTab = (
    <div>
      <Row label="System size" value={`${design.system_kw.toFixed(2)} kW`} />
      <Row label="Panels" value={`${design.panel_count} × ${design.panel_watt}W`} />
      <Row label="Panel model" value={design.panel_model} />
      <Row label="Inverter" value={design.inverter_recommendation ?? "—"} />
      <Row label="Net derate" value={losses ? `${(losses.combined_derate * 100).toFixed(0)}%` : "—"} />
    </div>
  );

  const monthlyData =
    fin?.monthly_production_kwh?.map((kwh, i) => ({ month: MONTHS[i], kwh })) ?? [];
  const productionTab = (
    <div>
      <p className="mb-3 text-sm text-gray-600">
        Annual production: <strong>{formatNumber(design.annual_kwh)} kWh</strong>
        <Estimate />
      </p>
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={monthlyData}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="month" fontSize={11} />
          <YAxis fontSize={11} />
          <Tooltip />
          <Bar dataKey="kwh" fill="#F97316" radius={[3, 3, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );

  const cumData =
    fin?.yearly_breakdown?.slice(0, 25).map((r) => ({
      year: r.year,
      savings: r.cumulative_savings,
    })) ?? [];
  const financialTab = fin ? (
    <div>
      <Row label="System cost" value={formatMoney(fin.system_cost_total)} />
      <Row label="Federal ITC (30%)" value={`-${formatMoney(fin.federal_itc)}`} />
      <Row label="Net cost" value={formatMoney(fin.net_cost_after_incentives)} />
      <Row label="Year 1 savings" value={formatMoney(fin.annual_savings_year1)} />
      <Row label="Payback period" value={`${fin.payback_period_years} years`} />
      <Row label="25-yr ROI" value={`${fin.roi_25yr_pct}%`} />
      <Row label="NPV (5% discount)" value={formatMoney(fin.npv_25yr)} />
      <Row label="CO₂ offset / yr" value={`${formatNumber(fin.co2_offset_kg_per_year)} kg (~${fin.trees_equivalent} trees)`} />
      <p className="mb-2 mt-4 text-sm font-medium text-ink">25-Year Cumulative Savings</p>
      <ResponsiveContainer width="100%" height={200}>
        <LineChart data={cumData}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="year" fontSize={11} />
          <YAxis fontSize={11} tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
          <Tooltip formatter={(v: number) => formatMoney(v)} />
          <Line type="monotone" dataKey="savings" stroke="#F97316" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  ) : (
    <p className="text-sm text-gray-500">No financial data.</p>
  );

  const lossEntries = losses
    ? (Object.entries(losses).filter(([k]) => k !== "combined_derate") as [string, number][])
    : [];
  const lossesTab = (
    <div className="space-y-3">
      {lossEntries.map(([key, val]) => (
        <div key={key}>
          <div className="mb-1 flex justify-between text-xs">
            <span className="capitalize text-gray-600">{key.replace(/_/g, " ")}</span>
            <span className="font-medium text-ink">{(val * 100).toFixed(0)}%</span>
          </div>
          <div className="h-2 w-full rounded-full bg-gray-100">
            <div className="h-2 rounded-full bg-solar" style={{ width: `${val * 100}%` }} />
          </div>
        </div>
      ))}
      {losses && (
        <p className="pt-2 text-sm font-medium text-ink">
          Combined derate: {(losses.combined_derate * 100).toFixed(0)}%
        </p>
      )}
    </div>
  );

  return (
    <Tabs
      items={[
        { key: "system", label: "System", content: systemTab },
        { key: "production", label: "Production", content: productionTab },
        { key: "financial", label: "Financial", content: financialTab },
        { key: "losses", label: "Losses", content: lossesTab },
      ]}
    />
  );
}
