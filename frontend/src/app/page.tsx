import Link from "next/link";
import { Sun, Zap, FileText, MapPin } from "lucide-react";

export default function Landing() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-white to-surface">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <div className="flex items-center gap-2 text-xl font-bold text-navy">
          <Sun className="text-solar" /> SolarPlatform
        </div>
        <nav className="flex items-center gap-3">
          <Link href="/login" className="text-sm font-medium text-ink hover:text-solar">
            Log in
          </Link>
          <Link
            href="/register"
            className="rounded-lg bg-solar px-4 py-2 text-sm font-medium text-white hover:bg-solar-dark"
          >
            Get started
          </Link>
        </nav>
      </header>

      <section className="mx-auto max-w-4xl px-6 py-24 text-center">
        <h1 className="text-5xl font-bold tracking-tight text-navy">
          Design rooftop solar in{" "}
          <span className="text-solar">minutes</span>, not days.
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-gray-600">
          Enter an address and instantly generate a panel layout, energy
          estimate, financial analysis, and a branded PDF proposal — powered by
          the Google Maps Solar API and NREL.
        </p>
        <div className="mt-8 flex justify-center gap-4">
          <Link
            href="/register"
            className="rounded-lg bg-solar px-6 py-3 font-medium text-white hover:bg-solar-dark"
          >
            Start designing free
          </Link>
          <Link
            href="/login"
            className="rounded-lg border border-gray-300 px-6 py-3 font-medium text-ink hover:bg-gray-50"
          >
            Log in
          </Link>
        </div>
      </section>

      <section className="mx-auto grid max-w-5xl grid-cols-1 gap-6 px-6 pb-24 md:grid-cols-4">
        {[
          { icon: MapPin, title: "Auto roof analysis", desc: "Satellite-based segmentation" },
          { icon: Zap, title: "3 design modes", desc: "Production, payback, cost" },
          { icon: Sun, title: "Live panel layout", desc: "Interactive map overlay" },
          { icon: FileText, title: "PDF proposals", desc: "Branded, customer-ready" },
        ].map((f) => (
          <div key={f.title} className="rounded-xl border border-gray-200 bg-white p-5">
            <f.icon className="text-solar" />
            <h3 className="mt-3 font-semibold text-ink">{f.title}</h3>
            <p className="mt-1 text-sm text-gray-500">{f.desc}</p>
          </div>
        ))}
      </section>
    </main>
  );
}
