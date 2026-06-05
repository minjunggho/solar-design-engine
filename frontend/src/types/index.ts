export interface User {
  id: string;
  email: string;
  full_name: string;
  company_name?: string | null;
  is_active: boolean;
  created_at: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export type ProjectStatus =
  | "draft"
  | "designed"
  | "proposal_sent"
  | "won"
  | "lost";

export interface Project {
  id: string;
  customer_name: string;
  customer_email?: string | null;
  address: string;
  latitude: number;
  longitude: number;
  status: ProjectStatus;
  notes?: string | null;
  design_count: number;
  created_at: string;
  updated_at: string;
}

export interface LossFactors {
  inverter_efficiency: number;
  wiring_losses: number;
  temperature_losses: number;
  soiling_losses: number;
  shading_losses: number;
  mismatch_losses: number;
  availability: number;
  combined_derate: number;
}

export interface YearlyRow {
  year: number;
  energy_kwh: number;
  savings: number;
  cumulative_savings: number;
}

export interface Financials {
  system_cost_total: number;
  federal_itc: number;
  net_cost_after_incentives: number;
  annual_savings_year1: number;
  monthly_savings_year1: number;
  payback_period_years: number;
  lifetime_savings_25yr: number;
  roi_25yr_pct: number;
  npv_25yr: number;
  lcoe: number;
  co2_offset_kg_per_year: number;
  trees_equivalent: number;
  monthly_production_kwh: number[];
  assumptions: Record<string, number>;
  yearly_breakdown: YearlyRow[];
}

export interface SolarPanel {
  panel_index: number;
  segment_index: number;
  latitude: number;
  longitude: number;
  orientation: string;
  azimuth_degrees: number;
  yearly_energy_dc_kwh: number;
  energy_tier?: "top" | "mid" | "bottom";
}

export interface RoofSegment {
  segment_index: number;
  pitch_degrees: number;
  azimuth_degrees: number;
  azimuth_label?: string;
  panel_count: number;
  yearly_energy_dc_kwh: number;
  center_latitude?: number;
  center_longitude?: number;
  area_m2?: number;
}

export type DesignType =
  | "max_production"
  | "best_payback"
  | "lowest_cost"
  | "custom";

export interface Design {
  id: string;
  project_id: string;
  design_type: DesignType;
  panel_count: number;
  panel_model: string;
  panel_watt: number;
  system_kw: number;
  annual_kwh: number;
  losses_json?: LossFactors | null;
  financials_json?: Financials | null;
  panels_json?: SolarPanel[] | null;
  roof_segments_json?: RoofSegment[] | null;
  inverter_recommendation?: string | null;
  is_active: boolean;
  created_at: string;
}

export interface AutoDesignResponse {
  designs: Design[];
  roof_segments: RoofSegment[];
  panels: SolarPanel[];
}
