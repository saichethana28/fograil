"use client";

import { FormEvent, useEffect, useState } from "react";
import DisruptionSimulator from "@/components/DisruptionSimulator";
import { createTrip, getStations, simulateTick, type Station, type Trip, type TickResponse } from "@/lib/api";

export default function TripForm({ onAnalysis }: { onAnalysis: (trip: Trip | null, result: TickResponse | null) => void }) {
  const [stations, setStations] = useState<Station[]>([]);
  const [email, setEmail] = useState("");
  const [junction, setJunction] = useState("CNB");
  const [mobility, setMobility] = useState("1.0");
  const [arrival, setArrival] = useState("2026-12-18T10:00");
  const [departure, setDeparture] = useState("2026-12-18T10:45");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [createdTrip, setCreatedTrip] = useState<Trip | null>(null);
  const [tickResult, setTickResult] = useState<TickResponse | null>(null);
  const [riskError, setRiskError] = useState("");
  const [simulating, setSimulating] = useState(false);
  const [simulationError, setSimulationError] = useState("");
  const [simulationDelay, setSimulationDelay] = useState(70);
  const [simulationFog, setSimulationFog] = useState(0.7);

  useEffect(() => {
    getStations()
      .then(setStations)
      .catch(() => setError("Unable to load transfer stations."));
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setCreatedTrip(null);
    setTickResult(null);
    onAnalysis(null, null);
    setRiskError("");

    if (new Date(departure).getTime() <= new Date(arrival).getTime()) {
      setError("Connecting train departure must be after incoming train arrival.");
      return;
    }

    setLoading(true);

    try {
      const trip = await createTrip({
        user_email: email,
        leg1_train: "FR101",
        leg2_train: "FR202",
        junction_code: junction,
        mobility_factor: Number(mobility),
        scheduled_arr_1: `${arrival}:00+05:30`,
        scheduled_dep_2: `${departure}:00+05:30`,
      });

      setCreatedTrip(trip);

      try {
        const result = await simulateTick(trip.trip_id, {
          current_delay_min: 70,
          delay_uncertainty_min: 10,
          fog_index: 0.7,
          stale_minutes: 5,
          remaining_km: 80,
        });
        setTickResult(result);
        onAnalysis(trip, result);
      } catch (riskErr) {
        onAnalysis(trip, null);
        setRiskError(
          riskErr instanceof Error
            ? riskErr.message
            : "Journey created, but risk analysis could not be completed."
        );
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to create journey.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section id="create-journey" className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 sm:p-8">
      <p className="text-sm font-semibold text-[#176b87]">PLAN YOUR JOURNEY</p>
      <h3 className="mt-1 text-xl font-bold">Create a monitored connection</h3>
      <p className="mt-2 text-sm text-slate-500">
        Register your journey to start monitoring its connection risk.
      </p>

      <form onSubmit={handleSubmit} className="mt-6 space-y-5">
        <div>
          <label htmlFor="email" className="mb-2 block text-sm font-medium text-slate-700">
            Passenger email
          </label>
          <input
            id="email"
            type="email"
            required
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="you@example.com"
            className="w-full rounded-xl border border-slate-200 px-4 py-3 text-sm outline-none focus:border-[#176b87]"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">
              Incoming train
            </label>
            <div className="rounded-xl bg-slate-50 px-4 py-3 text-sm">
              <span className="font-semibold">FR101</span>
              <span className="ml-2 text-slate-500">FogRail Express 1</span>
            </div>
          </div>

          <div>
            <label className="mb-2 block text-sm font-medium text-slate-700">
              Connecting train
            </label>
            <div className="rounded-xl bg-slate-50 px-4 py-3 text-sm">
              <span className="font-semibold">FR202</span>
              <span className="ml-2 text-slate-500">FogRail Express 2</span>
            </div>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="junction" className="mb-2 block text-sm font-medium text-slate-700">
              Transfer station
            </label>
            <select
              id="junction"
              value={junction}
              onChange={(event) => setJunction(event.target.value)}
              required
              className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm"
            >
              {stations.map((station) => (
                <option key={station.code} value={station.code}>
                  {station.name} ({station.code})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="mobility" className="mb-2 block text-sm font-medium text-slate-700">
              Passenger mobility profile
            </label>
            <select
              id="mobility"
              value={mobility}
              onChange={(event) => setMobility(event.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm"
            >
              <option value="1.0">Standard</option>
              <option value="1.4">Heavy luggage</option>
              <option value="1.8">Assisted mobility</option>
            </select>
          </div>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label htmlFor="arrival" className="mb-2 block text-sm font-medium text-slate-700">
              Incoming train arrival
            </label>
            <input
              id="arrival"
              type="datetime-local"
              required
              value={arrival}
              onChange={(event) => setArrival(event.target.value)}
              className="w-full rounded-xl border border-slate-200 px-4 py-3 text-sm"
            />
          </div>

          <div>
            <label htmlFor="departure" className="mb-2 block text-sm font-medium text-slate-700">
              Connecting train departure
            </label>
            <input
              id="departure"
              type="datetime-local"
              required
              value={departure}
              onChange={(event) => setDeparture(event.target.value)}
              className="w-full rounded-xl border border-slate-200 px-4 py-3 text-sm"
            />
          </div>
        </div>

        {error && (
          <p role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
            {error}
          </p>
        )}

        <button
          type="submit"
          disabled={loading || stations.length === 0}
          className="w-full rounded-xl bg-[#176b87] px-5 py-3 font-semibold text-white transition hover:bg-[#104e66] disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
        >
          {loading ? "Creating journey..." : "Create monitored journey"}
        </button>
      </form>

      {createdTrip && (
        <DisruptionSimulator
          tripId={createdTrip.trip_id}
          onResult={(result) => {
            setTickResult(result);
            onAnalysis(createdTrip, result);
          }}
        />
      )}

      {createdTrip && (
        <div className="mt-6 rounded-xl border border-emerald-200 bg-emerald-50 p-4">
          <p className="font-semibold text-emerald-800">Journey created successfully!</p>
          <p className="mt-2 text-sm text-emerald-700">
            Trip ID: {createdTrip.trip_id}
          </p>
          <p className="mt-1 text-xs text-emerald-700">
            Your journey has been registered with FogRail.
          </p>
        </div>
      )}

      {riskError && (
        <p role="alert" className="mt-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
          Journey created, but risk analysis failed: {riskError}
        </p>
      )}

      {tickResult && (
        <div className="mt-6 rounded-xl border border-slate-200 bg-slate-50 p-5">
          <p className="text-sm font-semibold text-[#176b87]">LIVE BACKEND RISK ANALYSIS</p>
          <div className="mt-3 flex flex-wrap items-center justify-between gap-3">
            <h4 className="text-lg font-bold">Connection probability</h4>
            <span className={`rounded-full px-3 py-1 text-sm font-bold ${
              tickResult.risk_analysis.risk_status === "SAFE"
                ? "bg-emerald-100 text-emerald-800"
                : tickResult.risk_analysis.risk_status === "AT_RISK"
                  ? "bg-amber-100 text-amber-800"
                  : "bg-red-100 text-red-800"
            }`}>
              {tickResult.risk_analysis.risk_status.replace("_", " ")}
            </span>
          </div>

          <p className="mt-2 text-4xl font-bold text-slate-900">
            {(tickResult.risk_analysis.connection_probability * 100).toFixed(1)}%
          </p>

          <div className="mt-5 grid gap-3 sm:grid-cols-3">
            <div className="rounded-lg bg-white p-3">
              <p className="text-xs text-slate-500">P10 arrival</p>
              <p className="mt-1 font-semibold">
                {tickResult.risk_analysis.p10_arrival_min.toFixed(1)} min
              </p>
            </div>
            <div className="rounded-lg bg-white p-3">
              <p className="text-xs text-slate-500">Median arrival (P50)</p>
              <p className="mt-1 font-semibold">
                {tickResult.risk_analysis.p50_arrival_min.toFixed(1)} min
              </p>
            </div>
            <div className="rounded-lg bg-white p-3">
              <p className="text-xs text-slate-500">P90 arrival</p>
              <p className="mt-1 font-semibold">
                {tickResult.risk_analysis.p90_arrival_min.toFixed(1)} min
              </p>
            </div>
          </div>

          <div className="mt-4 grid gap-2 text-sm sm:grid-cols-2">
            <p>
              Transfer time: <strong>{tickResult.risk_analysis.transfer_time_min} min</strong>
            </p>
            <p>
              Simulations: <strong>{tickResult.risk_analysis.simulation_count.toLocaleString()}</strong>
            </p>
          </div>

          <div className="mt-5 border-t border-slate-200 pt-4">
            <h5 className="font-semibold">Backup train recommendations</h5>
            {tickResult.backup_recommendations.length > 0 ? (
              <div className="mt-3 space-y-2">
                {tickResult.backup_recommendations.map((option) => (
                  <div key={option.train_id} className="rounded-lg bg-white p-3 text-sm">
                    <div className="flex flex-wrap justify-between gap-2">
                      <strong>{option.train_id} - {option.train_name}</strong>
                      <span className={option.feasible ? "font-semibold text-emerald-700" : "font-semibold text-red-700"}>
                        {option.feasible ? "Feasible" : "Not feasible"}
                      </span>
                    </div>
                    <p className="mt-1 text-slate-600">
                      Transfer buffer: {option.transfer_buffer_min.toFixed(1)} min
                    </p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="mt-2 text-sm text-slate-500">
                No backup train recommendations available.
              </p>
            )}
          </div>

          <p className="mt-4 text-xs text-slate-500">
            Demonstration analysis using synthetic telemetry and {tickResult.risk_analysis.simulation_count.toLocaleString()} Monte Carlo simulations.
          </p>
        </div>
      )}
    </section>
  );
}
