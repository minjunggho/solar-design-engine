import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatMoney(v: number): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 0,
  }).format(v || 0);
}

export function formatNumber(v: number): string {
  return new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 }).format(
    v || 0
  );
}

export const STATUS_LABELS: Record<string, string> = {
  draft: "Draft",
  designed: "Designed",
  proposal_sent: "Proposal Sent",
  won: "Won",
  lost: "Lost",
};

export const STATUS_COLORS: Record<string, string> = {
  draft: "bg-gray-100 text-gray-700",
  designed: "bg-blue-100 text-blue-700",
  proposal_sent: "bg-orange-100 text-orange-700",
  won: "bg-green-100 text-green-700",
  lost: "bg-red-100 text-red-700",
};

export const DESIGN_LABELS: Record<string, string> = {
  max_production: "Max Production",
  best_payback: "Best Payback",
  lowest_cost: "Lowest Cost",
  custom: "Custom",
};
