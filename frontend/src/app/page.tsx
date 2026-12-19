
"use client";

import { useState } from "react";
import TripForm from "@/components/TripForm";
import DisruptionSimulator from "@/components/DisruptionSimulator";
import StationList from "@/components/StationList";
import type { Trip, TickResponse } from "@/lib/api";

function formatTime(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Unavailable";

  return new Intl.DateTimeFormat("en-IN", {
    timeZone: "Asia/Kolkata",
    hour: "2-digit",
    minute: "2-digit",
    hour12: true,
  }).format(date);
}

const stationNames: Record<string, string> = {
  NDLS: "New Delhi",
  CNB: "Kanpur Central",
  BSB: "Varanasi Junction",
};

export default function Home() {
  const [activeTrip, setActiveTrip] = useState<Trip | null>(null);
  const [analysis, setAnalysis] = useState<TickResponse | null>(null);

  function handleAnalysis(trip: Trip | null, result: TickResponse | null) {
    setActiveTrip(trip);
    setAnalysis(result);
  }

  const probability = analysis
    ? analysis.risk_analysis.connection_probability * 100
    : null;

  const riskStatus = analysis?.risk_analysis.risk_status ?? null;

  const riskColor =
    riskStatus === "SAFE"
      ? "text-emerald-700 bg-emerald-100"
      : riskStatus === "AT_RISK"
        ? "text-amber-700 bg-amber-100"
        : riskStatus === "CRITICAL"
          ? "text-red-700 bg-red-100"
          : "text-slate-500 bg-slate-100";

  const junctionName = activeTrip
    ? stationNames[activeTrip.junction_code] ?? activeTrip.junction_code
    : "Kanpur Central";

  const route = activeTrip
    ? [
        {
          station: "New Delhi",
          code: "NDLS",
          time: "Schedule not provided",
          status: `Incoming train · ${activeTrip.leg1_train}`,
        },
        {
          station: junctionName,
          code: activeTrip.junction_code,
          time: formatTime(activeTrip.scheduled_arr_1),
          status: "Scheduled arrival · Transfer point",
        },
        {
          station: junctionName,
          code: activeTrip.junction_code,
          time: formatTime(activeTrip.scheduled_dep_2),
          status: `Connecting train departure · ${activeTrip.leg2_train}`,
        },
        {
          station: "Destination",
          code: "Final station",
          time: "Arrival schedule unavailable",
          status: "Second train destination",
        },
      ]
    : [
        {
          station: "New Delhi",
          code: "NDLS",
          time: "Demo schedule",
          status: "Origin",
        },
        {
          station: "Kanpur Central",
          code: "CNB",
          time: "Demo schedule",
          status: "Connection",
        },
        {
          station: "Varanasi Junction",
          code: "BSB",
          time: "Demo schedule",
          status: "Destination",
        },
      ];

  return (
    <main className="min-h-screen bg-[#f5f7fb] text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#176b87] text-lg font-bold text-white">
              F
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight">FogRail</h1>
              <p className="text-xs text-slate-500">Smarter railway connections</p>
            </div>
          </div>

          <nav className="hidden items-center gap-8 text-sm font-medium text-slate-600 md:flex">
            <a className="text-[#176b87]" href="#">Dashboard</a>
            <a href="#journey" className="hover:text-[#176b87]">My journey</a>
            <a href="#risk" className="hover:text-[#176b87]">Risk analysis</a>
          </nav>

          <div className="rounded-full bg-slate-100 px-4 py-2 text-xs font-semibold text-slate-600">
            PASSENGER
          </div>
        </div>
      </header>

      <div className="mx-auto max-w-7xl px-6 py-10">
        <section className="mb-8">
          <p className="mb-2 text-sm font-semibold uppercase tracking-[0.18em] text-[#176b87]">
            Passenger dashboard
          </p>
          <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
            Stay ahead of your journey.
          </h2>
          <p className="mt-3 max-w-2xl text-slate-500">
            Understand connection risks, track changing conditions, and make
            informed decisions before your next train.
          </p>
        </section>

        <section className="mb-8 grid gap-4 sm:grid-cols-3">
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">Journey status</p>
            <p className="mt-3 text-2xl font-bold">
              {activeTrip ? "Registered" : "Not started"}
            </p>
            <p className="mt-2 text-xs text-slate-400">
              {activeTrip
                ? `Trip ${activeTrip.trip_id.slice(0, 8)}`
                : "Create a journey to begin"}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">Connection probability</p>
            <p className="mt-3 text-2xl font-bold">
              {probability !== null ? `${probability.toFixed(1)}%` : "--"}
            </p>
            <p className="mt-2 text-xs text-slate-400">
              {analysis ? "Latest backend analysis" : "Awaiting trip analysis"}
            </p>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">Current risk level</p>
            <p className="mt-3 text-2xl font-bold">
              {riskStatus ? riskStatus.replace("_", " ") : "--"}
            </p>
            <p className="mt-2 text-xs text-slate-400">
              {analysis ? "Based on latest simulation" : "Awaiting risk assessment"}
            </p>
          </div>
        </section>

        <section id="journey" className="grid gap-6 lg:grid-cols-[1.5fr_1fr]">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-[#176b87]">YOUR JOURNEY</p>
                <h3 className="mt-1 text-xl font-bold">
                  {activeTrip
                    ? `Connection at ${junctionName}`
                    : "New Delhi to Varanasi"}
                </h3>
              </div>
              <span className="rounded-full bg-slate-100 px-3 py-1.5 text-xs font-medium text-slate-500">
                {activeTrip ? "Active trip" : "Demo route"}
              </span>
            </div>

            <div className="mt-8 space-y-0">
              {route.map((stop, index) => (
                <div key={`${stop.code}-${index}`} className="flex gap-4">
                  <div className="flex flex-col items-center">
                    <div
                      className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-xs font-bold ${
                        index === 0
                          ? "bg-emerald-100 text-emerald-700"
                          : index === route.length - 1
                            ? "bg-slate-100 text-slate-600"
                            : "bg-amber-100 text-amber-700"
                      }`}
                    >
                      {index + 1}
                    </div>
                    {index !== route.length - 1 && (
                      <div className="my-1 h-12 w-px bg-slate-200" />
                    )}
                  </div>

                  <div className="flex flex-1 items-start justify-between gap-3 pb-8">
                    <div>
                      <h4 className="font-semibold">{stop.station}</h4>
                      <p className="mt-1 text-sm text-slate-500">{stop.code}</p>
                    </div>
                    <div className="text-right">
                      <p className="text-sm font-semibold">{stop.time}</p>
                      <p className="mt-1 text-xs text-slate-400">{stop.status}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {activeTrip && (
              <p className="mt-1 text-xs text-slate-400">
                Trip ID: {activeTrip.trip_id}
              </p>
            )}
          </div>

          <div id="risk" className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8">
            <p className="text-sm font-semibold text-[#176b87]">
              CONNECTION INTELLIGENCE
            </p>
            <h3 className="mt-1 text-xl font-bold">Understand your risk</h3>

            <div className="mt-6 rounded-xl bg-slate-50 p-5">
              <div className="flex items-center justify-between gap-2">
                <span className="text-sm text-slate-500">
                  Connection probability
                </span>
                <span className={`rounded-full px-3 py-1 text-xs font-bold ${riskColor}`}>
                  {riskStatus ? riskStatus.replace("_", " ") : "Awaiting analysis"}
                </span>
              </div>

              <p className="mt-3 text-4xl font-bold text-slate-900">
                {probability !== null ? `${probability.toFixed(1)}%` : "--"}
              </p>

              <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-200">
                <div
                  className={`h-full rounded-full transition-all ${
                    riskStatus === "SAFE"
                      ? "bg-emerald-500"
                      : riskStatus === "AT_RISK"
                        ? "bg-amber-500"
                        : riskStatus === "CRITICAL"
                          ? "bg-red-500"
                          : "bg-[#176b87]"
                  }`}
                  style={{ width: `${probability ?? 0}%` }}
                />
              </div>

              <p className="mt-3 text-xs leading-5 text-slate-500">
                FogRail estimates the likelihood of completing your transfer
                using train delays, transfer time, and changing uncertainty.
              </p>
            </div>

            {analysis && (
              <div className="mt-5">
                <p className="font-semibold text-slate-700">
                  Predicted arrival distribution
                </p>
                <div className="mt-3 grid grid-cols-3 gap-2">
                  <div className="rounded-lg bg-slate-50 p-3">
                    <p className="text-xs text-slate-500">P10</p>
                    <p className="mt-1 text-sm font-bold">
                      {analysis.risk_analysis.p10_arrival_min.toFixed(1)}
                    </p>
                    <p className="text-xs text-slate-400">minutes</p>
                  </div>
                  <div className="rounded-lg bg-slate-50 p-3">
                    <p className="text-xs text-slate-500">P50</p>
                    <p className="mt-1 text-sm font-bold">
                      {analysis.risk_analysis.p50_arrival_min.toFixed(1)}
                    </p>
                    <p className="text-xs text-slate-400">minutes</p>
                  </div>
                  <div className="rounded-lg bg-slate-50 p-3">
                    <p className="text-xs text-slate-500">P90</p>
                    <p className="mt-1 text-sm font-bold">
                      {analysis.risk_analysis.p90_arrival_min.toFixed(1)}
                    </p>
                    <p className="text-xs text-slate-400">minutes</p>
                  </div>
                </div>

                <div className="mt-3 space-y-1 text-sm text-slate-600">
                  <p>
                    Transfer time:{" "}
                    <strong>{analysis.risk_analysis.transfer_time_min} min</strong>
                  </p>
                  <p>
                    Simulations:{" "}
                    <strong>
                      {analysis.risk_analysis.simulation_count.toLocaleString()}
                    </strong>
                  </p>
                </div>
              </div>
            )}

            <div className="mt-5 rounded-xl border border-dashed border-slate-300 p-5">
              <p className="font-semibold text-slate-700">
                Backup recommendations
              </p>

              {analysis && analysis.backup_recommendations.length > 0 ? (
                <div className="mt-3 space-y-2">
                  {analysis.backup_recommendations.map((option) => (
                    <div
                      key={option.train_id}
                      className="rounded-lg bg-slate-50 p-3 text-sm"
                    >
                      <p className="font-semibold">
                        {option.train_id} - {option.train_name}
                      </p>
                      <p className="mt-1 text-slate-500">
                        {option.transfer_buffer_min.toFixed(1)} min transfer
                        buffer - {option.feasible ? "Feasible" : "Not feasible"}
                      </p>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="mt-2 text-sm leading-6 text-slate-500">
                  {analysis
                    ? "No backup recommendations available."
                    : "Alternative connections will appear here when a journey is analyzed."}
                </p>
              )}
            </div>
          </div>
        </section>

        {activeTrip && (
          <DisruptionSimulator
            tripId={activeTrip.trip_id}
            onResult={(result) => setAnalysis(result)}
          />
        )}

        <TripForm onAnalysis={handleAnalysis} />

        <StationList />

        <div className="mt-6 rounded-xl border border-slate-200 bg-white p-4">
          <p className="text-xs leading-5 text-slate-500">
            Demonstration platform: FogRail uses synthetic railway schedules,
            station information and disruption telemetry. Predictions are
            probabilistic simulations, not live railway service information.
          </p>
        </div>

        <footer className="mt-10 border-t border-slate-200 py-6 text-center text-xs text-slate-400">
          FogRail | Probabilistic railway connection intelligence | Demo interface
        </footer>
      </div>
    </main>
  );
}
