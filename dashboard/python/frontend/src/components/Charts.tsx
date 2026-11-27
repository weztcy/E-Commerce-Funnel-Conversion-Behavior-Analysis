"use client";

import React, { useState } from "react";
import type {
  AvailabilityRow,
  DailyPoint,
  DowPoint,
  HourlyPoint,
  RootCategory,
  ViewBucket,
  VisitorSegment,
} from "@/types/dashboard";

export function fmtNum(n: number): string {
  return new Intl.NumberFormat("id-ID").format(Math.round(n));
}

export function fmtPct(r: number, decimals = 2): string {
  return `${(r * 100).toFixed(decimals).replace(".", ",")}%`;
}

export function fmtCompact(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(2).replace(".", ",")} Jt`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(1).replace(".", ",")} Rb`;
  return fmtNum(n);
}

/* 1. Horizontal Funnel Conversion & Drop-Off */
export function FunnelConversionChart({
  views,
  addtocarts,
  transactions,
  v2cRate,
  c2tRate,
  overallRate,
}: {
  views: number;
  addtocarts: number;
  transactions: number;
  v2cRate: number;
  c2tRate: number;
  overallRate: number;
}) {
  const stages = [
    {
      label: "1. Product View",
      sub: "Pengunjung melihat halaman produk",
      count: views,
      pctOfTop: 100,
      stepRate: "Baseline 100%",
      dropoff: null as string | null,
      color: "from-indigo-500 to-blue-500",
      badgeBg: "bg-indigo-500/15 text-indigo-300 border-indigo-500/30",
    },
    {
      label: "2. Add-to-Cart",
      sub: "Produk dimasukkan ke keranjang",
      count: addtocarts,
      pctOfTop: views > 0 ? Math.max(4, (addtocarts / views) * 100) : 0,
      stepRate: `View-to-Cart: ${fmtPct(v2cRate)}`,
      dropoff: `Drop-off: ${fmtPct(1 - v2cRate)}`,
      color: "from-cyan-500 to-teal-400",
      badgeBg: "bg-cyan-500/15 text-cyan-300 border-cyan-500/30",
    },
    {
      label: "3. Transaction",
      sub: "Checkout & pembelian selesai",
      count: transactions,
      pctOfTop: views > 0 ? Math.max(2.2, (transactions / views) * 100) : 0,
      stepRate: `Cart-to-Tx: ${fmtPct(c2tRate)}`,
      dropoff: `Cart Abandonment: ${fmtPct(1 - c2tRate)}`,
      color: "from-emerald-500 to-green-400",
      badgeBg: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
    },
  ];

  return (
    <div className="space-y-4">
      {stages.map((st) => (
        <div
          key={st.label}
          className="rounded-xl border border-slate-800/80 bg-[#0D1526]/80 p-3.5"
        >
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
            <div>
              <div className="text-sm font-semibold text-slate-100">{st.label}</div>
              <div className="text-xs text-slate-400">{st.sub}</div>
            </div>
            <div className="flex items-center gap-2">
              <span className={`text-xs px-2 py-0.5 rounded-md border ${st.badgeBg}`}>
                {st.stepRate}
              </span>
              {st.dropoff && (
                <span className="text-xs px-2 py-0.5 rounded-md border border-rose-500/30 bg-rose-500/10 text-rose-300">
                  {st.dropoff}
                </span>
              )}
              <span className="text-base font-bold text-white tabular-nums ml-1">
                {fmtNum(st.count)}
              </span>
            </div>
          </div>
          <div className="h-3 w-full rounded-full bg-slate-900/90 overflow-hidden border border-slate-800/70">
            <div
              className={`h-full rounded-full bg-gradient-to-r ${st.color} transition-all duration-500`}
              style={{ width: `${Math.min(100, st.pctOfTop)}%` }}
            />
          </div>
        </div>
      ))}
      <div className="flex items-center justify-between text-xs text-slate-400 pt-1 border-t border-slate-800/70">
        <span>Rasio Konversi Keseluruhan (View → Transaction)</span>
        <span className="font-semibold text-emerald-400 tabular-nums">
          {fmtPct(overallRate)}
        </span>
      </div>
    </div>
  );
}

/* 2. Daily Trend SVG Area & Conversion Rate Chart */
export function DailyTrendChart({ data }: { data: DailyPoint[] }) {
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);
  if (!data || data.length === 0) {
    return <div className="text-sm text-slate-400 py-8 text-center">Tidak ada data tren pada rentang filter ini.</div>;
  }

  const w = 780;
  const h = 230;
  const padL = 48;
  const padR = 46;
  const padT = 18;
  const padB = 30;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  const maxViews = Math.max(...data.map((d) => d.views), 1);
  const maxConv = Math.max(...data.map((d) => d.view_to_tx_rate), 0.015);

  const xAt = (i: number) =>
    data.length === 1 ? padL + plotW / 2 : padL + (i / (data.length - 1)) * plotW;
  const yViews = (v: number) => padT + plotH - (v / maxViews) * plotH;
  const yConv = (r: number) => padT + plotH - (r / maxConv) * plotH;

  const viewsPath = data
    .map((d, i) => `${i === 0 ? "M" : "L"}${xAt(i).toFixed(1)},${yViews(d.views).toFixed(1)}`)
    .join(" ");
  const viewsArea = `${viewsPath} L${xAt(data.length - 1).toFixed(1)},${(padT + plotH).toFixed(1)} L${xAt(0).toFixed(1)},${(padT + plotH).toFixed(1)} Z`;

  const convPath = data
    .map((d, i) => `${i === 0 ? "M" : "L"}${xAt(i).toFixed(1)},${yConv(d.view_to_tx_rate).toFixed(1)}`)
    .join(" ");

  const active = hoverIdx !== null && data[hoverIdx] ? data[hoverIdx] : data[data.length - 1];
  const tickIndices = [0, Math.floor(data.length * 0.25), Math.floor(data.length * 0.5), Math.floor(data.length * 0.75), data.length - 1];

  return (
    <div className="space-y-2">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex items-center gap-4">
          <span className="inline-flex items-center gap-1.5 text-indigo-300">
            <span className="w-2.5 h-2.5 rounded-sm bg-indigo-500" /> Product Views Harian
          </span>
          <span className="inline-flex items-center gap-1.5 text-emerald-300">
            <span className="w-2.5 h-0.5 bg-emerald-400" /> Rasio View-to-Tx (%)
          </span>
        </div>
        <div className="text-slate-300 tabular-nums bg-slate-900/90 border border-slate-800 px-2.5 py-1 rounded-md">
          <span className="text-slate-400 mr-2">{active.event_date}:</span>
          <span className="text-indigo-300 font-medium mr-2">{fmtNum(active.views)} views</span>
          <span className="text-cyan-300 font-medium mr-2">{fmtNum(active.addtocarts)} cart</span>
          <span className="text-emerald-400 font-semibold">
            {fmtNum(active.transactions)} tx ({fmtPct(active.view_to_tx_rate)})
          </span>
        </div>
      </div>

      <svg viewBox={`0 0 ${w} ${h}`} className="w-full h-auto overflow-hidden">
        <defs>
          <linearGradient id="viewsAreaGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#6366f1" stopOpacity="0.38" />
            <stop offset="100%" stopColor="#6366f1" stopOpacity="0.02" />
          </linearGradient>
        </defs>

        {/* Horizontal grid lines */}
        {[0, 0.25, 0.5, 0.75, 1].map((frac) => {
          const y = padT + plotH - frac * plotH;
          return (
            <g key={frac}>
              <line x1={padL} x2={w - padR} y1={y} y2={y} stroke="#1e293b" strokeDasharray="3 3" />
              <text x={padL - 6} y={y + 3} textAnchor="end" fontSize="10" fill="#94a3b8">
                {fmtCompact(maxViews * frac)}
              </text>
              <text x={w - padR + 6} y={y + 3} textAnchor="start" fontSize="10" fill="#34d399">
                {(maxConv * frac * 100).toFixed(1)}%
              </text>
            </g>
          );
        })}

        <path d={viewsArea} fill="url(#viewsAreaGrad)" />
        <path d={viewsPath} fill="none" stroke="#818cf8" strokeWidth="1.8" />
        <path d={convPath} fill="none" stroke="#34d399" strokeWidth="1.8" />

        {/* X-axis dates */}
        {Array.from(new Set(tickIndices)).map((idx) => (
          <text
            key={idx}
            x={xAt(idx)}
            y={h - 8}
            textAnchor="middle"
            fontSize="10"
            fill="#94a3b8"
          >
            {data[idx].event_date.slice(5)}
          </text>
        ))}

        {/* Interactive hover hit zones */}
        {data.map((d, i) => (
          <rect
            key={d.event_date}
            x={xAt(i) - plotW / Math.max(data.length * 2, 2)}
            y={padT}
            width={plotW / Math.max(data.length, 1)}
            height={plotH}
            fill="transparent"
            onMouseEnter={() => setHoverIdx(i)}
            onMouseLeave={() => setHoverIdx(null)}
          />
        ))}
        {hoverIdx !== null && data[hoverIdx] && (
          <line
            x1={xAt(hoverIdx)}
            x2={xAt(hoverIdx)}
            y1={padT}
            y2={padT + plotH}
            stroke="#475569"
            strokeDasharray="2 2"
          />
        )}
      </svg>
    </div>
  );
}

/* 3. Day of Week Conversion & Volume Chart */
export function DayOfWeekChart({ data }: { data: DowPoint[] }) {
  const maxSessions = Math.max(...data.map((d) => d.sessions), 1);
  const maxRate = Math.max(...data.map((d) => d.session_conversion_rate), 0.01);

  return (
    <div className="space-y-2.5">
      {data.map((d) => {
        const isPeak = d.start_dow === 2;
        const isWeekend = d.start_dow >= 5;
        return (
          <div key={d.start_dow} className="grid grid-cols-12 items-center gap-2 text-xs">
            <div className="col-span-2 font-medium text-slate-200 flex items-center gap-1.5">
              <span>{d.day_name}</span>
              {isWeekend && (
                <span className="text-[10px] px-1 rounded bg-amber-500/15 text-amber-300">Wkd</span>
              )}
            </div>
            <div className="col-span-5">
              <div className="h-2.5 w-full rounded-full bg-slate-900 overflow-hidden">
                <div
                  className="h-full rounded-full bg-indigo-500/80"
                  style={{ width: `${(d.sessions / maxSessions) * 100}%` }}
                />
              </div>
              <div className="text-[11px] text-slate-400 tabular-nums mt-0.5">
                {fmtCompact(d.sessions)} sesi
              </div>
            </div>
            <div className="col-span-5">
              <div className="h-2.5 w-full rounded-full bg-slate-900 overflow-hidden">
                <div
                  className={`h-full rounded-full ${isPeak ? "bg-emerald-400" : isWeekend ? "bg-amber-400/80" : "bg-cyan-400/85"}`}
                  style={{ width: `${(d.session_conversion_rate / maxRate) * 100}%` }}
                />
              </div>
              <div className="text-[11px] text-slate-300 tabular-nums mt-0.5 flex justify-between">
                <span>Conv: <strong className={isPeak ? "text-emerald-400" : "text-slate-100"}>{fmtPct(d.session_conversion_rate)}</strong></span>
                <span className="text-slate-400">Cart→Tx {fmtPct(d.cart_to_tx_rate, 1)}</span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

/* 4. Hourly Activity & Conversion Chart */
export function HourlyChart({ data }: { data: HourlyPoint[] }) {
  const maxEvents = Math.max(...data.map((d) => d.total_events), 1);
  return (
    <div className="space-y-3">
      <div className="flex items-end gap-1 h-36 pt-4">
        {data.map((d) => {
          const hPct = (d.total_events / maxEvents) * 100;
          const isHighConv = d.session_conversion_rate >= 0.009;
          return (
            <div key={d.event_hour} className="flex-1 flex flex-col items-center group relative h-full justify-end">
              <div className="opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none absolute -top-9 z-10 whitespace-nowrap bg-slate-950 border border-slate-700 text-[10px] text-slate-200 px-2 py-1 rounded shadow-lg">
                Jam {String(d.event_hour).padStart(2, "0")}:00 UTC · {fmtCompact(d.total_events)} ev · Conv {fmtPct(d.session_conversion_rate)}
              </div>
              <div
                className={`w-full rounded-t transition-all ${
                  isHighConv ? "bg-emerald-400/85 hover:bg-emerald-300" : "bg-indigo-500/75 hover:bg-indigo-400"
                }`}
                style={{ height: `${Math.max(4, hPct)}%` }}
              />
            </div>
          );
        })}
      </div>
      <div className="flex justify-between text-[10px] text-slate-400 tabular-nums border-t border-slate-800/80 pt-1.5">
        <span>00:00 UTC</span>
        <span>06:00 UTC</span>
        <span>12:00 UTC</span>
        <span>18:00 UTC</span>
        <span>23:00 UTC</span>
      </div>
    </div>
  );
}

/* 5. Visitor Segments Distribution */
export function VisitorSegmentChart({ data }: { data: VisitorSegment[] }) {
  return (
    <div className="space-y-3">
      {data.map((seg) => (
        <div key={seg.visitor_segment} className="rounded-lg border border-slate-800/70 bg-[#0D1526]/60 p-2.5">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs mb-1.5">
            <span className="font-semibold text-slate-100">{seg.visitor_segment}</span>
            <span className="text-slate-300 tabular-nums">
              {fmtNum(seg.visitors)} pengunjung ({fmtPct(seg.visitor_share)})
            </span>
          </div>
          <div className="grid grid-cols-2 gap-2 text-[11px]">
            <div>
              <div className="flex justify-between text-slate-400 mb-0.5">
                <span>Porsi Pengunjung</span>
                <span className="tabular-nums text-indigo-300">{fmtPct(seg.visitor_share)}</span>
              </div>
              <div className="h-1.5 rounded-full bg-slate-900 overflow-hidden">
                <div className="h-full bg-indigo-500" style={{ width: `${Math.max(1.5, seg.visitor_share * 100)}%` }} />
              </div>
            </div>
            <div>
              <div className="flex justify-between text-slate-400 mb-0.5">
                <span>Kontribusi Transaksi</span>
                <span className="tabular-nums text-emerald-400">{fmtPct(seg.tx_share)}</span>
              </div>
              <div className="h-1.5 rounded-full bg-slate-900 overflow-hidden">
                <div className="h-full bg-emerald-400" style={{ width: `${Math.max(seg.tx_share > 0 ? 2 : 0, seg.tx_share * 100)}%` }} />
              </div>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

/* 6. Session View Depth vs Conversion */
export function SessionDepthChart({ data }: { data: ViewBucket[] }) {
  const maxConv = Math.max(...data.map((d) => d.conversion_rate), 0.1);
  return (
    <div className="space-y-2.5">
      {data.map((b) => (
        <div key={b.view_bucket} className="space-y-1 text-xs">
          <div className="flex justify-between items-center">
            <span className="text-slate-200 font-medium">{b.view_bucket}</span>
            <span className="tabular-nums text-slate-400">
              {fmtCompact(b.sessions)} sesi ({fmtPct(b.session_share, 1)}) ·{" "}
              <strong className="text-emerald-400">Conv {fmtPct(b.conversion_rate)}</strong>
            </span>
          </div>
          <div className="h-2.5 w-full rounded-full bg-slate-900 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-cyan-500 to-emerald-400"
              style={{ width: `${Math.max(1.5, (b.conversion_rate / maxConv) * 100)}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

/* 7. Availability Impact Chart */
export function AvailabilityImpactChart({ data }: { data: AvailabilityRow[] }) {
  const totalViews = data.reduce((acc, r) => acc + r.views, 0) || 1;
  return (
    <div className="space-y-3">
      {data.map((row) => {
        const viewShare = row.views / totalViews;
        const isAvail = row.avail_label.startsWith("Available");
        const isUnavail = row.avail_label.startsWith("Unavailable");
        return (
          <div
            key={row.avail_label}
            className="rounded-xl border border-slate-800/80 bg-[#0D1526]/75 p-3"
          >
            <div className="flex items-center justify-between text-xs mb-1.5">
              <span className={`font-semibold ${isAvail ? "text-emerald-300" : isUnavail ? "text-rose-300" : "text-slate-300"}`}>
                {row.avail_label}
              </span>
              <span className="text-slate-300 tabular-nums">
                {fmtCompact(row.views)} views ({fmtPct(viewShare, 1)})
              </span>
            </div>
            <div className="grid grid-cols-3 gap-2 text-[11px] pt-1 border-t border-slate-800/70">
              <div>
                <div className="text-slate-400">View → Cart</div>
                <div className="font-semibold text-cyan-300 tabular-nums">{fmtPct(row.view_to_cart_rate)}</div>
              </div>
              <div>
                <div className="text-slate-400">Cart → Tx</div>
                <div className="font-semibold text-slate-200 tabular-nums">{fmtPct(row.cart_to_tx_rate)}</div>
              </div>
              <div>
                <div className="text-slate-400">View → Tx</div>
                <div className="font-semibold text-emerald-400 tabular-nums">{fmtPct(row.view_to_tx_rate)}</div>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

/* 8. Root Category Performance Chart */
export function RootCategoryChart({ data }: { data: RootCategory[] }) {
  const top10 = data.slice(0, 10);
  const maxTx = Math.max(...top10.map((d) => d.transactions), 1);

  return (
    <div className="space-y-2.5">
      {top10.map((c) => (
        <div key={c.root_cat_label} className="grid grid-cols-12 items-center gap-2 text-xs">
          <div className="col-span-3 truncate font-medium text-slate-200" title={c.root_cat_label}>
            {c.root_cat_label}
          </div>
          <div className="col-span-6">
            <div className="h-2.5 w-full rounded-full bg-slate-900 overflow-hidden">
              <div
                className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-cyan-400"
                style={{ width: `${Math.max(2, (c.transactions / maxTx) * 100)}%` }}
              />
            </div>
          </div>
          <div className="col-span-3 text-right tabular-nums text-[11px]">
            <span className="text-slate-100 font-semibold">{fmtNum(c.transactions)} tx</span>
            <span className="text-emerald-400 ml-1.5">({fmtPct(c.view_to_tx_rate)})</span>
          </div>
        </div>
      ))}
    </div>
  );
}
