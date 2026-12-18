"use client";

import { useState } from "react";
import { simulateTick, type TickResponse } from "@/lib/api";

interface DisruptionSimulatorProps {
  tripId: string;
  onResult: (result: TickResponse) => void;
}

export default function DisruptionSimulator({
  tripId,
  onResult,
}: DisruptionSimulatorProps) {
  const [delay, setDelay] = useState(70);
  const [fog, setFog] = useState(0.7);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function runSimulation() {
    setLoading(true);
    setError("");

    try {
      const result = await simulateTick(tripId, {
        current_delay_min: delay,
        delay_uncertainty_min: 10,
        fog_index: fog,
        stale_minutes: 5,
        remaining_km: 80,
      });

      onResult(result);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to run disruption simulation."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="mt-6 rounded-2xl border border-slate-200 bg-white p-6 sm:p-8">
      <p className="text-sm font-semibold text-[#176b87]">DISRUPTION SIMULATOR</p>
      <h3 className="mt-1 text-xl font-bold">Explore changing conditions</h3>
      <p className="mt-2 text-sm text-slate-500">
        Adjust delay and fog conditions to see how they affect your connection.
      </p>

      <div className="mt-6 space-y-6">
        <div>
          <div className="flex justify-between gap-3">
            <label htmlFor="simulation-delay" className="text-sm font-medium text-slate-700">
              Incoming train delay
            </label>
            <strong className="text-sm tabular-nums">{delay} min</strong>
          </div>
          <input
            id="simulation-delay"
            type="range"
            min="0"
            max="120"
            step="5"
            value={delay}
            onChange={(event) => setDelay(Number(event.target.value))}
            className="mt-3 w-full accent-[#176b87]"
          />
          <div className="flex justify-between text-xs text-slate-400">
            <span>0 min</span>
            <span>120 min</span>
          </div>
        </div>

        <div>
          <div className="flex justify-between gap-3">
            <label htmlFor="simulation-fog" className="text-sm font-medium text-slate-700">
              Fog severity
            </label>
            <strong className="text-sm tabular-nums">{fog.toFixed(1)}</strong>
          </div>
          <input
            id="simulation-fog"
            type="range"
            min="0"
            max="1"
            step="0.1"
            value={fog}
            onChange={(event) => setFog(Number(event.target.value))}
            className="mt-3 w-full accent-[#176b87]"
          />
          <div className="flex justify-between text-xs text-slate-400">
            <span>0.0 - Clear</span>
            <span>1.0 - Dense</span>
          </div>
        </div>
      </div>

      {error && (
        <p role="alert" className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </p>
      )}

      <button
        type="button"
        onClick={runSimulation}
        disabled={loading}
        className="mt-6 w-full rounded-xl bg-[#176b87] px-5 py-3 font-semibold text-white transition hover:bg-[#104e66] disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
      >
        {loading ? "Running simulation..." : "Run simulation"}
      </button>

      <p className="mt-3 text-xs text-slate-400">
        Uses synthetic demonstration telemetry and the FogRail risk engine.
      </p>
    </section>
  );
}
