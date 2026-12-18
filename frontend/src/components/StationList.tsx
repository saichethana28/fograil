"use client";

import { useEffect, useState } from "react";
import { getStations, type Station } from "@/lib/api";

export default function StationList() {
  const [stations, setStations] = useState<Station[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadStations() {
      try {
        const data = await getStations();
        if (active) setStations(data);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : "Unable to load stations.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadStations();

    return () => {
      active = false;
    };
  }, []);

  return (
    <section className="mt-6 rounded-2xl border border-slate-200 bg-white p-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-sm font-semibold text-[#176b87]">LIVE API CONNECTION</p>
          <h3 className="mt-1 text-xl font-bold">Available stations</h3>
        </div>
        <span className="rounded-full bg-slate-100 px-3 py-1.5 text-xs font-medium text-slate-600">
          AWS · ap-southeast-2
        </span>
      </div>

      {loading && (
        <p className="mt-5 text-sm text-slate-500">Loading stations from FogRail API...</p>
      )}

      {error && (
        <p role="alert" className="mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-700">
          {error}
        </p>
      )}

      {!loading && !error && (
        <div className="mt-5 grid gap-3 sm:grid-cols-3">
          {stations.map((station) => (
            <div key={station.code} className="rounded-xl bg-slate-50 p-4">
              <p className="text-xs font-semibold text-[#176b87]">{station.code}</p>
              <p className="mt-1 font-semibold">{station.name}</p>
              <p className="mt-2 text-xs text-slate-500">
                {station.platforms} platforms · {station.base_transfer_min} min base transfer
              </p>
            </div>
          ))}
        </div>
      )}

      {!loading && !error && stations.length === 0 && (
        <p className="mt-4 text-sm text-slate-500">No stations are currently available.</p>
      )}
    </section>
  );
}
