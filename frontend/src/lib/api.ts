const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL;

export interface Station {
  code: string;
  name: string;
  platforms: number;
  base_transfer_min: number;
  fog_severity: number;
  backup_trains: string[];
}

export interface CreateTripRequest {
  user_email: string;
  leg1_train: string;
  leg2_train: string;
  junction_code: string;
  mobility_factor: number;
  scheduled_arr_1: string;
  scheduled_dep_2: string;
}

export interface Trip {
  trip_id: string;
  user_email: string;
  leg1_train: string;
  leg2_train: string;
  junction_code: string;
  mobility_factor: number;
  scheduled_arr_1: string;
  scheduled_dep_2: string;
  current_state: string;
  last_alert_state: string;
}

export interface RiskAssumptions {
  distribution: string;
  base_uncertainty_min: number;
  fog_index: number;
  stale_minutes: number;
  effective_uncertainty_min: number;
  seed: number | null;
}

export interface RiskAnalysis {
  connection_probability: number;
  risk_status: "SAFE" | "AT_RISK" | "CRITICAL";
  p10_arrival_min: number;
  p50_arrival_min: number;
  p90_arrival_min: number;
  estimated_arrival_min: number;
  transfer_time_min: number;
  departure_deadline_min: number;
  simulation_count: number;
  assumptions: RiskAssumptions;
}

export interface Telemetry {
  delay_min: number;
  remaining_km: number;
  fog_index: number;
  stale_minutes: number;
  survival_prob: number;
  p10_arrival_min: number;
  p90_arrival_min: number;
  risk_status: "SAFE" | "AT_RISK" | "CRITICAL";
}

export interface BackupRecommendation {
  train_id: string;
  train_name: string;
  scheduled_departure: string;
  transfer_buffer_min: number;
  feasible: boolean;
  destination: string;
  rank: number;
}

export interface TickResponse {
  trip_id: string;
  risk_analysis: RiskAnalysis;
  telemetry: Telemetry;
  backup_recommendations: BackupRecommendation[];
  recommendation_note: string | null;
}

async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  if (!API_BASE_URL) {
    throw new Error("API URL is not configured. Check frontend/.env.local.");
  }

  let response: Response;

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
      cache: "no-store",
    });
  } catch {
    throw new Error(
      "Unable to reach FogRail API. Check your internet connection and try again.",
    );
  }

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(
      data?.error || `FogRail API request failed (${response.status}).`,
    );
  }

  return data as T;
}

export function getStations(): Promise<Station[]> {
  return request<Station[]>("/stations");
}

export function createTrip(
  payload: CreateTripRequest,
): Promise<Trip> {
  return request<Trip>("/trips", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getTrip(tripId: string): Promise<Trip> {
  return request<Trip>(`/trips/${encodeURIComponent(tripId)}`);
}

export interface TickRequest {
  current_delay_min: number;
  delay_uncertainty_min: number;
  fog_index: number;
  stale_minutes: number;
  remaining_km?: number;
}

export function simulateTick(
  tripId: string,
  payload: TickRequest,
): Promise<TickResponse> {
  return request<TickResponse>(
    `/trips/${encodeURIComponent(tripId)}/tick`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}
