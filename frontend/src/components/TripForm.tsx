
"use client";

import { FormEvent, useEffect, useState } from "react";
import {
  createTrip,
  getStations,
  simulateTick,
  type Station,
  type Trip,
  type TickResponse,
} from "@/lib/api";

export default function TripForm({
  onAnalysis,
}: {
  onAnalysis: (trip: Trip | null, result: TickResponse | null) => void;
}) {
  const [stations, setStations] = useState<Station[]>([]);
  const [email, setEmail] = useState("");
  const [junction, setJunction] = useState("CNB");
  const [mobility, setMobility] = useState("1.0");
  const [arrival, setArrival] = useState("2026-12-18T10:00");
  const [departure, setDeparture] = useState("2026-12-18T10:45");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [createdTrip, setCreatedTrip] = useState<Trip | null>(null);
  const [riskError, setRiskError] = useState("");

  useEffect(() => {
    getStations()
      .then(setStations)
      .catch(() => setError("Unable to load transfer stations."));
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setCreatedTrip(null);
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
          current_delay_min: 5,
          delay_uncertainty_min: 10,
          fog_index: 0.7,
          stale_minutes: 15,
          remaining_km: 40,
        });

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
    <section
      id="create-journey"
      className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 sm:p-8"
    >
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
              className="w-full rounded-xl border border-slate-200 px-4 py-3 text-sm"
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
        <div className="mt-6 rounded-xl border border-emerald-200 bg-emerald-50 p-4">
          <p className="font-semibold text-emerald-800">
            Journey created successfully!
          </p>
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
    </section>
  );
}
