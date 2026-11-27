"use client";

import React, { useCallback, useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Calendar,
  CheckCircle2,
  Clock,
  Filter,
  Layers,
  Package,
  RefreshCw,
  Search,
  ShoppingCart,
  TrendingUp,
  Users,
} from "lucide-react";
import type { DashboardPayload } from "@/types/dashboard";
import {
  AvailabilityImpactChart,
  DailyTrendChart,
  DayOfWeekChart,
  FunnelConversionChart,
  HourlyChart,
  RootCategoryChart,
  SessionDepthChart,
  VisitorSegmentChart,
  fmtCompact,
  fmtNum,
  fmtPct,
} from "@/components/Charts";

type SectionId = "all" | "funnel" | "trends" | "segments" | "categories" | "details";
type TableTab = "subcats_tx" | "subcats_conv" | "top_items" | "bottleneck_items";

const NAV_ITEMS: { id: SectionId; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
  { id: "all", label: "Ringkasan Eksekutif", icon: BarChart3 },
  { id: "funnel", label: "Funnel & Konversi", icon: ShoppingCart },
  { id: "trends", label: "Tren & Pola Waktu", icon: TrendingUp },
  { id: "segments", label: "Segmen & Sesi", icon: Users },
  { id: "categories", label: "Kategori & Stok", icon: Layers },
  { id: "details", label: "Detail & Rekomendasi", icon: Package },
];

export default function DashboardApp({ initialData }: { initialData: DashboardPayload }) {
  const [data, setData] = useState<DashboardPayload>(initialData);
  const [activeSection, setActiveSection] = useState<SectionId>("all");
  const [tableTab, setTableTab] = useState<TableTab>("subcats_tx");

  // Filter states
  const [startDate, setStartDate] = useState<string>(initialData.meta.min_date);
  const [endDate, setEndDate] = useState<string>(initialData.meta.max_date);
  const [dayType, setDayType] = useState<"all" | "weekday" | "weekend">("all");
  const [rootCategory, setRootCategory] = useState<string>("all");
  const [excludeExtreme, setExcludeExtreme] = useState<boolean>(false);
  const [search, setSearch] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const fetchFiltered = useCallback(
    async (
      sDate: string,
      eDate: string,
      dType: string,
      rCat: string,
      excl: boolean,
      q: string
    ) => {
      setLoading(true);
      setErrorMsg(null);
      try {
        const params = new URLSearchParams({
          start_date: sDate,
          end_date: eDate,
          day_type: dType,
          root_category: rCat,
          exclude_extreme: String(excl),
          search: q,
        });
        const res = await fetch(`/api/dashboard?${params.toString()}`, { cache: "no-store" });
        if (!res.ok) {
          throw new Error(`HTTP ${res.status}`);
        }
        const json: DashboardPayload = await res.json();
        setData(json);
      } catch {
        setErrorMsg("Gagal memperbarui filter data analitik. Silakan periksa layanan data.");
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    const isDefault =
      startDate === initialData.meta.min_date &&
      endDate === initialData.meta.max_date &&
      dayType === "all" &&
      rootCategory === "all" &&
      !excludeExtreme &&
      search === "";
    if (isDefault) {
      setData(initialData);
      return;
    }
    const t = setTimeout(() => {
      fetchFiltered(startDate, endDate, dayType, rootCategory, excludeExtreme, search);
    }, 180);
    return () => clearTimeout(t);
  }, [startDate, endDate, dayType, rootCategory, excludeExtreme, search, initialData, fetchFiltered]);

  const handleReset = () => {
    setStartDate(initialData.meta.min_date);
    setEndDate(initialData.meta.max_date);
    setDayType("all");
    setRootCategory("all");
    setExcludeExtreme(false);
    setSearch("");
  };

  const showSection = (sec: SectionId) => activeSection === "all" || activeSection === sec;
  const k = data.kpis;
  const stats = data.statistical_tests;
  const ttcView = data.distributions.time_to_convert_view_to_tx_min;
  const ttcCart = data.distributions.time_to_convert_cart_to_tx_min;

  return (
    <div className="flex min-h-screen w-full overflow-x-hidden bg-[#070B14] text-slate-100">
      {/* Left Sidebar Navigation */}
      <aside className="w-64 shrink-0 bg-[#0B1120] border-r border-slate-800/80 flex flex-col justify-between p-5">
        <div className="space-y-6">
          <div className="space-y-1.5 border-b border-slate-800/80 pb-4">
            <div className="inline-flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-indigo-400">
              <Activity className="w-3.5 h-3.5" />
              Retail Behavioral Analytics
            </div>
            <div className="text-sm font-bold text-white leading-snug">
              Funnel & Conversion Monitor
            </div>
            <div className="text-xs text-slate-400">
              Periode: 3 Mei – 18 Sep 2015
            </div>
          </div>

          <nav className="space-y-1" aria-label="Navigasi Bagian Dashboard">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const isActive = activeSection === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setActiveSection(item.id)}
                  className={`w-full flex items-center gap-2.5 px-3 py-2.5 rounded-lg text-xs font-medium transition-colors text-left ${
                    isActive
                      ? "bg-indigo-500/15 text-indigo-300 border border-indigo-500/30"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50 border border-transparent"
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Compact Reference Benchmarks */}
          <div className="rounded-xl border border-slate-800/80 bg-[#0F172A]/70 p-3.5 space-y-2.5">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Cakupan Sumber Data
            </div>
            <div className="space-y-1.5 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-400">Event Bersih</span>
                <span className="font-semibold text-slate-200 tabular-nums">2.755.641</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Sesi (30m gap)</span>
                <span className="font-semibold text-slate-200 tabular-nums">1.761.675</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Katalog Item</span>
                <span className="font-semibold text-slate-200 tabular-nums">235.061</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Kategori Pohon</span>
                <span className="font-semibold text-slate-200 tabular-nums">1.669 (25 Root)</span>
              </div>
            </div>
          </div>
        </div>

        <div className="pt-4 border-t border-slate-800/80 space-y-1.5 text-[11px] text-slate-400">
          <div className="font-medium text-slate-300">Catatan Metodologi</div>
          <p className="leading-relaxed">
            Seluruh metrik bersumber dari log interaksi pengunjung e-commerce. Asosiasi antar variabel bersifat deskriptif dan bukan bukti kausalitas langsung.
          </p>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 p-6 space-y-5">
        {/* Header */}
        <header className="flex flex-col xl:flex-row xl:items-center xl:justify-between gap-4 border-b border-slate-800/80 pb-4">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-emerald-500/10 text-emerald-300 border border-emerald-500/25">
                {k.scope_label}
              </span>
              <span className="text-[11px] px-2.5 py-0.5 rounded-full bg-slate-800/80 text-slate-300 border border-slate-700/70 tabular-nums">
                {data.meta.filtered_days} Hari Aktif · {startDate} s.d. {endDate}
              </span>
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white">
              E-Commerce Funnel &amp; Conversion Behavior Analysis
            </h1>
            <p className="text-sm text-slate-400">
              Pemantauan performa funnel pengunjung, efektivitas konversi sesi, perilaku keranjang belanja, dan dampak ketersediaan stok katalog.
            </p>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            {loading && (
              <span className="inline-flex items-center gap-1.5 text-xs text-indigo-300 px-2.5 py-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/25">
                <RefreshCw className="w-3.5 h-3.5 animate-spin" /> Memperbarui...
              </span>
            )}
            <button
              type="button"
              onClick={handleReset}
              className="inline-flex items-center gap-1.5 text-xs font-medium px-3 py-2 rounded-lg bg-slate-800/80 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              Reset Filter
            </button>
          </div>
        </header>

        {errorMsg && (
          <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-xs text-rose-200 flex items-center gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        {/* Global Interactive Filter Bar */}
        <section
          aria-label="Filter Global Dashboard"
          className="rounded-xl border border-slate-800/80 bg-[#0B1120]/90 p-3.5 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3 items-end"
        >
          <div>
            <label className="block text-[11px] text-slate-400 mb-1 flex items-center gap-1">
              <Calendar className="w-3 h-3" /> Tanggal Mulai
            </label>
            <input
              type="date"
              value={startDate}
              min={initialData.meta.min_date}
              max={endDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-full rounded-lg bg-[#070B14] border border-slate-700/80 px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-[11px] text-slate-400 mb-1 flex items-center gap-1">
              <Calendar className="w-3 h-3" /> Tanggal Akhir
            </label>
            <input
              type="date"
              value={endDate}
              min={startDate}
              max={initialData.meta.max_date}
              onChange={(e) => setEndDate(e.target.value)}
              className="w-full rounded-lg bg-[#070B14] border border-slate-700/80 px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-[11px] text-slate-400 mb-1 flex items-center gap-1">
              <Filter className="w-3 h-3" /> Tipe Hari
            </label>
            <select
              value={dayType}
              onChange={(e) => setDayType(e.target.value as "all" | "weekday" | "weekend")}
              className="w-full rounded-lg bg-[#070B14] border border-slate-700/80 px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
            >
              <option value="all">Semua Hari (Sen–Min)</option>
              <option value="weekday">Hari Kerja (Sen–Jum)</option>
              <option value="weekend">Akhir Pekan (Sab–Min)</option>
            </select>
          </div>
          <div>
            <label className="block text-[11px] text-slate-400 mb-1 flex items-center gap-1">
              <Layers className="w-3 h-3" /> Root Kategori
            </label>
            <select
              value={rootCategory}
              onChange={(e) => setRootCategory(e.target.value)}
              className="w-full rounded-lg bg-[#070B14] border border-slate-700/80 px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
            >
              <option value="all">Semua Root Kategori</option>
              {data.meta.root_category_options.map((opt) => (
                <option key={opt} value={opt}>
                  {opt}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-[11px] text-slate-400 mb-1 flex items-center gap-1">
              <Search className="w-3 h-3" /> Cari ID Item / Kategori
            </label>
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Contoh: 461686 atau 140"
              className="w-full rounded-lg bg-[#070B14] border border-slate-700/80 px-2.5 py-1.5 text-xs text-slate-200 placeholder:text-slate-500 focus:outline-none focus:border-indigo-500"
            />
          </div>
          <div>
            <label className="block text-[11px] text-slate-400 mb-1">Sensitivitas Outlier</label>
            <button
              type="button"
              onClick={() => setExcludeExtreme((v) => !v)}
              className={`w-full rounded-lg px-2.5 py-1.5 text-xs font-medium border transition-colors ${
                excludeExtreme
                  ? "bg-amber-500/15 border-amber-500/40 text-amber-200"
                  : "bg-[#070B14] border-slate-700/80 text-slate-300 hover:border-slate-600"
              }`}
            >
              {excludeExtreme ? "Tanpa Outlier (>=100 ev)" : "Semua Pengunjung"}
            </button>
          </div>
        </section>

        {/* Executive KPI Cards */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3.5">
          <KpiCard
            title="Total Sesi & Pengunjung"
            value={fmtNum(k.total_sessions)}
            sub={`${fmtCompact(k.unique_visitors)} pengunjung unik · Bounce ${fmtPct(k.bounce_rate)}`}
            accent="indigo"
          />
          <KpiCard
            title="Total Product Views"
            value={fmtNum(k.views)}
            sub={`Dari ${fmtCompact(k.total_events)} total event bersih`}
            accent="blue"
          />
          <KpiCard
            title="View-to-Cart Rate"
            value={fmtPct(k.view_to_cart_rate)}
            sub={`${fmtNum(k.addtocarts)} event add-to-cart (Drop-off ${fmtPct(1 - k.view_to_cart_rate)})`}
            accent="cyan"
          />
          <KpiCard
            title="Cart-to-Transaction"
            value={fmtPct(k.cart_to_tx_rate)}
            sub={`Cart Abandonment ${fmtPct(k.cart_abandonment_rate)}`}
            accent="amber"
          />
          <KpiCard
            title="Session Conversion Rate"
            value={fmtPct(k.session_conversion_rate)}
            sub={`${fmtNum(k.unique_transactions)} transaksi unik (${fmtNum(k.transactions)} item-event)`}
            accent="emerald"
          />
        </section>

        {/* Section 1: Funnel & Daily Trend */}
        {showSection("funnel") && (
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <div className="lg:col-span-5 rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div>
                <h2 className="text-base font-semibold text-white">
                  Arsitektur Funnel Event &amp; Titik Kebocoran (Drop-Off)
                </h2>
                <p className="text-xs text-slate-400">
                  Perbandingan volume event dari Product View hingga Transaction serta rasio konversi tiap tahap.
                </p>
              </div>
              <FunnelConversionChart
                views={k.views}
                addtocarts={k.addtocarts}
                transactions={k.transactions}
                v2cRate={k.event_view_to_cart_ratio}
                c2tRate={k.event_cart_to_tx_ratio}
                overallRate={k.event_view_to_tx_ratio}
              />
            </div>

            <div className="lg:col-span-7 rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div>
                <h2 className="text-base font-semibold text-white">
                  Tren Aktivitas Harian &amp; Rasio Konversi View-to-Transaction
                </h2>
                <p className="text-xs text-slate-400">
                  Pergerakan volume views dan rasio konversi harian ({data.daily_trend.length} hari pada cakupan aktif). Arahkan kursor pada grafik untuk detail per tanggal.
                </p>
              </div>
              <DailyTrendChart data={data.daily_trend} />
            </div>
          </section>
        )}

        {/* Section 2: Temporal Patterns */}
        {showSection("trends") && (
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <div className="lg:col-span-6 rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Performa Sesi menurut Hari dalam Seminggu
                  </h2>
                  <p className="text-xs text-slate-400">
                    Konversi hari kerja ({fmtPct(stats.weekday_vs_weekend_conversion.weekday_conv_rate)}) lebih tinggi signifikan dibanding akhir pekan ({fmtPct(stats.weekday_vs_weekend_conversion.weekend_conv_rate)}).
                  </p>
                </div>
                <span className="text-[11px] px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-300 border border-indigo-500/30 tabular-nums">
                  Chi2 = {stats.weekday_vs_weekend_conversion.chi2.toFixed(1)} (p &lt; 0,001)
                </span>
              </div>
              <DayOfWeekChart data={data.day_of_week_pattern} />
            </div>

            <div className="lg:col-span-6 rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div>
                <h2 className="text-base font-semibold text-white">
                  Distribusi Aktivitas &amp; Konversi per Jam (UTC)
                </h2>
                <p className="text-xs text-slate-400">
                  Batang hijau menandai jam dengan Session Conversion Rate &ge; 0,90%. Puncak lalu lintas terjadi pada 17:00–22:00 UTC.
                </p>
              </div>
              <HourlyChart data={data.hourly_pattern} />
              <div className="grid grid-cols-3 gap-2 pt-2 border-t border-slate-800/70 text-xs">
                <div className="rounded-lg bg-[#0D1526] p-2.5 border border-slate-800/70">
                  <div className="text-slate-400 text-[11px] flex items-center gap-1">
                    <Clock className="w-3 h-3" /> Median View → Tx
                  </div>
                  <div className="text-sm font-bold text-white tabular-nums mt-0.5">
                    {ttcView.median.toFixed(1).replace(".", ",")} menit
                  </div>
                  <div className="text-[10px] text-slate-400">P75: {ttcView.p75.toFixed(1).replace(".", ",")} mnt</div>
                </div>
                <div className="rounded-lg bg-[#0D1526] p-2.5 border border-slate-800/70">
                  <div className="text-slate-400 text-[11px] flex items-center gap-1">
                    <Clock className="w-3 h-3" /> Median Cart → Tx
                  </div>
                  <div className="text-sm font-bold text-emerald-400 tabular-nums mt-0.5">
                    {ttcCart.median.toFixed(1).replace(".", ",")} menit
                  </div>
                  <div className="text-[10px] text-slate-400">P75: {ttcCart.p75.toFixed(1).replace(".", ",")} mnt</div>
                </div>
                <div className="rounded-lg bg-[#0D1526] p-2.5 border border-slate-800/70">
                  <div className="text-slate-400 text-[11px]">Ukuran Keranjang</div>
                  <div className="text-sm font-bold text-cyan-300 tabular-nums mt-0.5">
                    {data.basket_summary.mean_items_per_tx.toFixed(2).replace(".", ",")} item/tx
                  </div>
                  <div className="text-[10px] text-slate-400">
                    {fmtPct(data.basket_summary.single_item_tx_share, 1)} single-item
                  </div>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* Section 3: Visitor Segmentation & Session Depth */}
        {showSection("segments") && (
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <div className="lg:col-span-6 rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div>
                <h2 className="text-base font-semibold text-white">
                  Segmentasi Pengunjung: Porsi Populasi vs Kontribusi Transaksi
                </h2>
                <p className="text-xs text-slate-400">
                  70,97% pengunjung hanya melakukan 1 kali view tanpa konversi, sedangkan 0,08% Repeat Converter menyumbang 40,98% total transaksi.
                </p>
              </div>
              <VisitorSegmentChart data={data.visitor_segments} />
            </div>

            <div className="lg:col-span-6 rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Kedalaman Sesi (Jumlah Views) vs Conversion Rate
                  </h2>
                  <p className="text-xs text-slate-400">
                    Median durasi sesi terkonversi adalah 702,3 detik (~11,7 menit) dibanding 0 detik pada sesi non-konversi (Mann-Whitney p &lt; 0,001).
                  </p>
                </div>
                <span className="text-[11px] px-2 py-0.5 rounded bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 tabular-nums">
                  Spearman rho = {stats.spearman_session_correlations.duration_vs_tx_rho.toFixed(3)}
                </span>
              </div>
              <SessionDepthChart data={data.session_view_buckets} />
            </div>
          </section>
        )}

        {/* Section 4: Categories & Stock Availability */}
        {showSection("categories") && (
          <section className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            <div className="lg:col-span-7 rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Performa Root Kategori Produk (Top 10 berdasarkan Volume &amp; Konversi)
                  </h2>
                  <p className="text-xs text-slate-400">
                    Root 140 mendominasi 33,54% transaksi, sedangkan Root 1224 mencatat konversi View-to-Tx tertinggi sebesar 1,91% (Chi2 = {stats.top10_root_category_conversion_chi2.chi2.toFixed(0)}).
                  </p>
                </div>
              </div>
              <RootCategoryChart data={data.root_categories} />
            </div>

            <div className="lg:col-span-5 rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Dampak Status Ketersediaan Stok (Availability)
                  </h2>
                  <p className="text-xs text-slate-400">
                    36,74% views mengarah pada item berstatus Unavailable (0) di snapshot katalog, dengan View-to-Cart turun hampir 10x lipat (0,45% vs 4,46%).
                  </p>
                </div>
                <span className="text-[11px] px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/30 tabular-nums">
                  Chi2 = {stats.availability_vs_conversion_chi2.chi2.toFixed(0)}
                </span>
              </div>
              <AvailabilityImpactChart data={data.availability_breakdown} />
            </div>
          </section>
        )}

        {/* Section 5: Detail Tables + Insights + Recommendations */}
        {showSection("details") && (
          <>
            <section className="rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Tabel Rincian Kategori &amp; Produk Berdampak Tinggi
                  </h2>
                  <p className="text-xs text-slate-400">
                    Gunakan filter Root Kategori atau kotak pencarian di atas untuk menyaring ID item maupun ID kategori.
                  </p>
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {[
                    { id: "subcats_tx", label: "Top Sub-Kategori (Transaksi)" },
                    { id: "subcats_conv", label: "Top Sub-Kategori (Conv. Rate)" },
                    { id: "top_items", label: "Top Produk Terjual" },
                    { id: "bottleneck_items", label: "Bottleneck (High View, 0 Tx)" },
                  ].map((t) => (
                    <button
                      key={t.id}
                      type="button"
                      onClick={() => setTableTab(t.id as TableTab)}
                      className={`px-2.5 py-1 rounded-lg text-xs font-medium border transition-colors ${
                        tableTab === t.id
                          ? "bg-indigo-500/20 text-indigo-200 border-indigo-500/40"
                          : "bg-[#070B14] text-slate-400 border-slate-800 hover:text-slate-200"
                      }`}
                    >
                      {t.label}
                    </button>
                  ))}
                </div>
              </div>

              <div className="overflow-x-auto">
                {(tableTab === "subcats_tx" || tableTab === "subcats_conv") && (
                  <table className="w-full text-xs text-left border-collapse">
                    <thead>
                      <tr className="border-b border-slate-800 text-slate-400">
                        <th className="py-2 px-3">Category ID</th>
                        <th className="py-2 px-3">Root ID</th>
                        <th className="py-2 px-3">Depth</th>
                        <th className="py-2 px-3 text-right">Views</th>
                        <th className="py-2 px-3 text-right">Add-to-Cart</th>
                        <th className="py-2 px-3 text-right">Transactions</th>
                        <th className="py-2 px-3 text-right">View → Cart</th>
                        <th className="py-2 px-3 text-right">View → Tx</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60 tabular-nums">
                      {(tableTab === "subcats_tx"
                        ? data.top_subcategories_by_tx
                        : data.top_subcategories_by_conv_rate
                      )
                        .slice(0, 10)
                        .map((row) => (
                          <tr key={row.categoryid} className="hover:bg-slate-800/30">
                            <td className="py-2 px-3 font-semibold text-slate-100">
                              Cat #{row.categoryid}
                            </td>
                            <td className="py-2 px-3 text-slate-300">
                              {row.root_category_id >= 0 ? `Root ${row.root_category_id}` : "Unmapped"}
                            </td>
                            <td className="py-2 px-3 text-slate-400">
                              {row.category_depth >= 0 ? `Level ${row.category_depth}` : "-"}
                            </td>
                            <td className="py-2 px-3 text-right text-slate-300">{fmtNum(row.views)}</td>
                            <td className="py-2 px-3 text-right text-cyan-300">{fmtNum(row.addtocarts)}</td>
                            <td className="py-2 px-3 text-right font-semibold text-emerald-400">
                              {fmtNum(row.transactions)}
                            </td>
                            <td className="py-2 px-3 text-right text-slate-200">
                              {fmtPct(row.view_to_cart_rate)}
                            </td>
                            <td className="py-2 px-3 text-right font-semibold text-emerald-300">
                              {fmtPct(row.view_to_tx_rate)}
                            </td>
                          </tr>
                        ))}
                    </tbody>
                  </table>
                )}

                {(tableTab === "top_items" || tableTab === "bottleneck_items") && (
                  <table className="w-full text-xs text-left border-collapse">
                    <thead>
                      <tr className="border-b border-slate-800 text-slate-400">
                        <th className="py-2 px-3">Item ID</th>
                        <th className="py-2 px-3">Category ID</th>
                        <th className="py-2 px-3">Root ID</th>
                        <th className="py-2 px-3 text-right">Pengunjung Unik</th>
                        <th className="py-2 px-3 text-right">Views</th>
                        <th className="py-2 px-3 text-right">Add-to-Cart</th>
                        <th className="py-2 px-3 text-right">Transactions</th>
                        <th className="py-2 px-3 text-right">View → Tx</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60 tabular-nums">
                      {(tableTab === "top_items" ? data.top_items_by_tx : data.bottleneck_items)
                        .slice(0, 10)
                        .map((item) => (
                          <tr key={item.itemid} className="hover:bg-slate-800/30">
                            <td className="py-2 px-3 font-semibold text-slate-100">
                              Item #{item.itemid}
                            </td>
                            <td className="py-2 px-3 text-slate-300">
                              {item.categoryid >= 0 ? `Cat #${item.categoryid}` : "Unmapped"}
                            </td>
                            <td className="py-2 px-3 text-slate-400">
                              {item.root_category_id >= 0 ? `Root ${item.root_category_id}` : "Unmapped"}
                            </td>
                            <td className="py-2 px-3 text-right text-slate-300">
                              {fmtNum(item.unique_visitors)}
                            </td>
                            <td className="py-2 px-3 text-right text-slate-300">{fmtNum(item.views)}</td>
                            <td className="py-2 px-3 text-right text-cyan-300">
                              {fmtNum(item.addtocarts)}
                            </td>
                            <td className="py-2 px-3 text-right font-semibold text-emerald-400">
                              {fmtNum(item.transactions)}
                            </td>
                            <td className="py-2 px-3 text-right text-slate-200">
                              {fmtPct(item.view_to_tx_rate)}
                            </td>
                          </tr>
                        ))}
                    </tbody>
                  </table>
                )}
              </div>
            </section>

            {/* Key Insights & Strategic Recommendations */}
            <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <div className="rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  <h2 className="text-base font-semibold text-white">
                    Temuan Utama Berbasis Bukti (Key Insights)
                  </h2>
                </div>
                <ul className="space-y-2.5 text-xs text-slate-300 leading-relaxed">
                  <li className="rounded-lg bg-[#0D1526] border border-slate-800/70 p-3">
                    <strong className="text-white">1. Kebocoran Terbesar di Tahap Discovery (View → Cart):</strong>{" "}
                    Sebanyak 97,50% sesi yang melihat produk tidak berlanjut ke Add-to-Cart, dan 78,28% total sesi adalah single-event bounce. Namun begitu produk masuk keranjang, 32,55% sesi berhasil checkout.
                  </li>
                  <li className="rounded-lg bg-[#0D1526] border border-slate-800/70 p-3">
                    <strong className="text-white">2. Paparan Produk Unavailable Memangkas Konversi ~10x:</strong>{" "}
                    Sebanyak 36,74% (978,8 ribu) product views tertuju pada item berstatus unavailable (0), yang hanya mencatat View-to-Cart 0,45% dibanding 4,46% pada item available (1).
                  </li>
                  <li className="rounded-lg bg-[#0D1526] border border-slate-800/70 p-3">
                    <strong className="text-white">3. Konsentrasi Repeat Converter &amp; Kedalaman Sesi:</strong>{" "}
                    Hanya 1.063 Repeat Converter (0,08% pengunjung) yang menghasilkan 40,98% transaksi. Sesi dengan 11+ views mencatat konversi 15,95% dibanding 0,28% pada sesi 1 view.
                  </li>
                  <li className="rounded-lg bg-[#0D1526] border border-slate-800/70 p-3">
                    <strong className="text-white">4. Efek Hari Kerja &amp; Kesenjangan Kategori:</strong>{" "}
                    Hari kerja (puncak Rabu 0,94%) mengonversi 40% lebih tinggi dibanding akhir pekan (Sabtu 0,60%). Root 140 menyumbang 33,54% transaksi, sedangkan Root 1224 paling efisien (1,91%).
                  </li>
                </ul>
              </div>

              <div className="rounded-xl border border-slate-800/80 bg-[#0B1120] p-4 space-y-3">
                <div className="flex items-center gap-2">
                  <TrendingUp className="w-4 h-4 text-cyan-400" />
                  <h2 className="text-base font-semibold text-white">
                    Rekomendasi Strategis &amp; Rencana Aksi
                  </h2>
                </div>
                <ul className="space-y-2.5 text-xs text-slate-300 leading-relaxed">
                  <li className="rounded-lg bg-[#0D1526] border border-slate-800/70 p-3">
                    <span className="inline-block text-[10px] font-semibold px-1.5 py-0.5 rounded bg-rose-500/20 text-rose-300 mr-1.5">
                      PRIORITAS TINGGI
                    </span>
                    <strong className="text-white">Penanganan Item Out-of-Stock &amp; Substitusi:</strong>{" "}
                    Turunkan peringkat pencarian item unavailable (0) dan tampilkan rekomendasi produk pengganti sejenis dalam kategori yang sama (terutama di Root 140 &amp; 1600) untuk menekan 36,7% view yang sia-sia.
                  </li>
                  <li className="rounded-lg bg-[#0D1526] border border-slate-800/70 p-3">
                    <span className="inline-block text-[10px] font-semibold px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300 mr-1.5">
                      PRIORITAS TINGGI
                    </span>
                    <strong className="text-white">Pemulihan Cart Abandonment Berbasis Waktu Cepat:</strong>{" "}
                    Karena median jeda Cart-to-Transaction hanya 4,4 menit (P75: 9,0 menit), picu pengingat keranjang atau insentif checkout dalam 15–30 menit pertama bagi 27.146 Cart Abandoner.
                  </li>
                  <li className="rounded-lg bg-[#0D1526] border border-slate-800/70 p-3">
                    <span className="inline-block text-[10px] font-semibold px-1.5 py-0.5 rounded bg-cyan-500/20 text-cyan-300 mr-1.5">
                      PRIORITAS MENENGAH
                    </span>
                    <strong className="text-white">Rekomendasi Cross-Sell untuk Mengangkat Basket Size:</strong>{" "}
                    85,04% transaksi masih berisi 1 item (rata-rata 1,26 item/transaksi). Tambahkan bundling di halaman produk dan keranjang untuk mendorong eksplorasi 3+ views per sesi.
                  </li>
                  <li className="rounded-lg bg-[#0D1526] border border-slate-800/70 p-3">
                    <span className="inline-block text-[10px] font-semibold px-1.5 py-0.5 rounded bg-indigo-500/20 text-indigo-300 mr-1.5">
                      PRIORITAS MENENGAH
                    </span>
                    <strong className="text-white">Sinkronisasi Kampanye Akhir Pekan &amp; Audit Katalog Unmapped:</strong>{" "}
                    Jadwalkan promosi aktif pada hari Jumat–Minggu untuk menutup celah konversi akhir pekan serta lengkapi pemetaan kategori bagi 49.815 item yang belum terdaftar di metadata katalog.
                  </li>
                </ul>
              </div>
            </section>
          </>
        )}

        {/* Data Context & Limitations Footer (Business Context Only) */}
        <footer className="rounded-xl border border-slate-800/70 bg-[#0B1120]/70 p-4 text-[11px] text-slate-400 space-y-1">
          <div className="font-semibold text-slate-300">
            Definisi Metrik, Sumber Data &amp; Batasan Analisis
          </div>
          <p>
            Sumber Data: Log Perilaku Pengunjung E-Commerce (3 Mei – 18 September 2015 UTC; 2.755.641 event bersih setelah penghapusan 460 duplikat identik), Pohon Kategori (1.669 kategori), dan Snapshot Properti Item (417.053 item). Sesi dibentuk menggunakan batas jeda tidak aktif 30 menit.
          </p>
          <p>
            Batasan: Nilai transaksi moneter/harga, demografi pelanggan, dan kanal akuisisi tidak tersedia dalam dataset. Snapshot ketersediaan item diperbarui secara periodik (mingguan), sehingga perubahan stok antar-snapshot dapat menjelaskan sebagian kecil transaksi pada item berlabel unavailable (0).
          </p>
        </footer>
      </main>
    </div>
  );
}

function KpiCard({
  title,
  value,
  sub,
  accent,
}: {
  title: string;
  value: string;
  sub: string;
  accent: "indigo" | "blue" | "cyan" | "amber" | "emerald";
}) {
  const accentMap = {
    indigo: "border-t-indigo-500 text-indigo-300",
    blue: "border-t-blue-500 text-blue-300",
    cyan: "border-t-cyan-400 text-cyan-300",
    amber: "border-t-amber-400 text-amber-300",
    emerald: "border-t-emerald-400 text-emerald-400",
  };
  return (
    <div
      className={`rounded-xl border border-slate-800/80 border-t-2 ${accentMap[accent]} bg-[#0B1120] p-4 flex flex-col justify-between gap-1.5`}
    >
      <div className="text-xs font-medium text-slate-400">{title}</div>
      <div className="text-2xl font-bold text-white tabular-nums tracking-tight">{value}</div>
      <div className="text-[11px] text-slate-400 leading-snug">{sub}</div>
    </div>
  );
}
