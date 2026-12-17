const route = [
  { station: "New Delhi", code: "NDLS", time: "08:00 AM", status: "Completed" },
  { station: "Kanpur Central", code: "CNB", time: "10:00 AM", status: "Connection" },
  { station: "Varanasi Junction", code: "BSB", time: "12:45 PM", status: "Destination" },
];

export default function Home() {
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
            <p className="mt-3 text-2xl font-bold">Ready to monitor</p>
            <p className="mt-2 text-xs text-slate-400">Waiting for a journey</p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">Connection probability</p>
            <p className="mt-3 text-2xl font-bold">—</p>
            <p className="mt-2 text-xs text-slate-400">Calculated after trip analysis</p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <p className="text-sm text-slate-500">Monitoring</p>
            <p className="mt-3 text-2xl font-bold">Event-driven</p>
            <p className="mt-2 text-xs text-slate-400">Designed for changing conditions</p>
          </div>
        </section>

        <section id="journey" className="grid gap-6 lg:grid-cols-[1.5fr_1fr]">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-[#176b87]">YOUR JOURNEY</p>
                <h3 className="mt-1 text-xl font-bold">New Delhi to Varanasi</h3>
              </div>
              <span className="rounded-full bg-slate-100 px-3 py-1.5 text-xs font-medium text-slate-500">
                Demo route
              </span>
            </div>

            <div className="mt-8 space-y-0">
              {route.map((stop, index) => (
                <div key={stop.code} className="flex gap-4">
                  <div className="flex flex-col items-center">
                    <div className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-xs font-bold ${
                      index === 0 ? "bg-emerald-100 text-emerald-700" :
                      index === 1 ? "bg-amber-100 text-amber-700" :
                      "bg-slate-100 text-slate-600"
                    }`}>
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
          </div>

          <div id="risk" className="rounded-2xl border border-slate-200 bg-white p-6 sm:p-8">
            <p className="text-sm font-semibold text-[#176b87]">CONNECTION INTELLIGENCE</p>
            <h3 className="mt-1 text-xl font-bold">Understand your risk</h3>
            <div className="mt-6 rounded-xl bg-slate-50 p-5">
              <div className="flex items-center justify-between">
                <span className="text-sm text-slate-500">Connection probability</span>
                <span className="text-xs text-slate-400">Awaiting analysis</span>
              </div>
              <p className="mt-3 text-4xl font-bold text-slate-300">—%</p>
              <div className="mt-4 h-2 overflow-hidden rounded-full bg-slate-200">
                <div className="h-full w-0 rounded-full bg-[#176b87]" />
              </div>
              <p className="mt-3 text-xs leading-5 text-slate-500">
                FogRail estimates the likelihood of completing your transfer
                using train delays, transfer time, and changing uncertainty.
              </p>
            </div>
            <div className="mt-5 rounded-xl border border-dashed border-slate-300 p-5">
              <p className="font-semibold text-slate-700">Backup recommendations</p>
              <p className="mt-2 text-sm leading-6 text-slate-500">
                Alternative connections will appear here when a journey is analyzed.
              </p>
            </div>
          </div>
        </section>

        <footer className="mt-10 border-t border-slate-200 py-6 text-center text-xs text-slate-400">
          FogRail · Probabilistic railway connection intelligence · Demo interface
        </footer>
      </div>
    </main>
  );
}
