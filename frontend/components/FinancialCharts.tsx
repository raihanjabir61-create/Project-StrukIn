"use client";

import { useState } from "react";
import { formatRupiah } from "@/services/api";

export interface TrendItem {
  period: string;
  total_amount: string;
  transaction_count: number;
}

export interface CategoryChartItem {
  category_id: number;
  category_name: string;
  total_amount: string;
  transaction_count: number;
}

const PALETTE = [
  "#0f3d3e",
  "#0d7c66",
  "#14b8a6",
  "#d97706",
  "#6366f1",
  "#64748b",
];

export function InteractiveTrendChart({
  data,
  emptyLabel = "Belum ada tren pengeluaran pada periode ini.",
}: {
  data: TrendItem[];
  emptyLabel?: string;
}) {
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);

  if (!data || data.length === 0) {
    return (
      <div className="flex h-52 items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50/60 text-xs text-slate-500">
        {emptyLabel}
      </div>
    );
  }

  const values = data.map((d) => Number(d.total_amount || 0));
  const maxVal = Math.max(...values, 1);
  const activeIdx = hoveredIdx !== null && hoveredIdx < data.length ? hoveredIdx : data.length - 1;
  const activePoint = data[activeIdx];

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl bg-[#eef5f3] px-3.5 py-2 text-xs">
        <span className="font-medium text-slate-600">
          Periode: <strong className="font-mono-num text-[#0f3d3e]">{activePoint.period}</strong>
        </span>
        <div className="flex items-center gap-3">
          <span className="text-slate-600">{activePoint.transaction_count} transaksi</span>
          <span className="font-mono-num font-bold text-[#0d7c66]">
            {formatRupiah(activePoint.total_amount)}
          </span>
        </div>
      </div>

      <div className="flex h-44 items-end gap-1.5 sm:gap-2.5 pt-4">
        {data.map((item, idx) => {
          const val = Number(item.total_amount || 0);
          const heightPct = Math.max(8, Math.round((val / maxVal) * 100));
          const isActive = idx === activeIdx;
          return (
            <button
              key={item.period}
              type="button"
              onMouseEnter={() => setHoveredIdx(idx)}
              onFocus={() => setHoveredIdx(idx)}
              onClick={() => setHoveredIdx(idx)}
              className="group flex h-full flex-1 flex-col items-center justify-end gap-1.5 focus:outline-none"
              aria-label={`${item.period}: ${formatRupiah(item.total_amount)}`}
            >
              <div className="relative flex w-full flex-1 items-end justify-center">
                <div
                  style={{ height: `${heightPct}%` }}
                  className={`w-full max-w-[38px] rounded-t-lg transition-all duration-200 ${
                    isActive
                      ? "bg-[#0d7c66] shadow-[0_4px_14px_-2px_rgba(13,124,102,0.45)]"
                      : "bg-[#0f3d3e]/25 group-hover:bg-[#0d7c66]/70"
                  }`}
                />
              </div>
              <span
                className={`font-mono-num truncate text-[10px] ${
                  isActive ? "font-bold text-[#0f3d3e]" : "text-slate-400"
                }`}
              >
                {item.period.length > 7 ? item.period.slice(5) : item.period}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}

export function CategoryDonutChart({
  categories,
  totalExpense,
}: {
  categories: CategoryChartItem[];
  totalExpense: number;
}) {
  const [hoveredId, setHoveredId] = useState<number | null>(null);

  if (!categories || categories.length === 0 || totalExpense <= 0) {
    return (
      <div className="flex h-48 items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50/60 text-xs text-slate-500">
        Belum ada distribusi kategori.
      </div>
    );
  }

  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  let offsetAcc = 0;

  const segments = categories.map((cat, idx) => {
    const val = Number(cat.total_amount || 0);
    const ratio = totalExpense > 0 ? val / totalExpense : 0;
    const length = ratio * circumference;
    const seg = {
      ...cat,
      color: PALETTE[idx % PALETTE.length],
      pct: Math.round(ratio * 100),
      dashArray: `${length} ${circumference - length}`,
      dashOffset: -offsetAcc,
    };
    offsetAcc += length;
    return seg;
  });

  const activeSeg = segments.find((s) => s.category_id === hoveredId) || segments[0];

  return (
    <div className="grid grid-cols-1 items-center gap-4 sm:grid-cols-12">
      <div className="relative mx-auto flex h-40 w-40 items-center justify-center sm:col-span-5">
        <svg viewBox="0 0 140 140" className="h-full w-full -rotate-90">
          <circle
            cx="70"
            cy="70"
            r={radius}
            fill="transparent"
            stroke="#eef2f6"
            strokeWidth="18"
          />
          {segments.map((seg) => (
            <circle
              key={seg.category_id}
              cx="70"
              cy="70"
              r={radius}
              fill="transparent"
              stroke={seg.color}
              strokeWidth={hoveredId === seg.category_id ? 21 : 18}
              strokeDasharray={seg.dashArray}
              strokeDashoffset={seg.dashOffset}
              className="cursor-pointer transition-all duration-200"
              onMouseEnter={() => setHoveredId(seg.category_id)}
              onMouseLeave={() => setHoveredId(null)}
            />
          ))}
        </svg>
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center px-3">
          <span className="text-[10px] font-semibold uppercase tracking-wider text-slate-400">
            {activeSeg.pct}%
          </span>
          <span className="truncate max-w-[90px] text-xs font-bold text-[#0f3d3e]">
            {activeSeg.category_name}
          </span>
        </div>
      </div>

      <ul className="space-y-2 sm:col-span-7">
        {segments.slice(0, 6).map((seg) => (
          <li
            key={seg.category_id}
            onMouseEnter={() => setHoveredId(seg.category_id)}
            onMouseLeave={() => setHoveredId(null)}
            className={`flex items-center justify-between rounded-xl px-2.5 py-1.5 text-xs transition ${
              hoveredId === seg.category_id ? "bg-[#eef5f3]" : ""
            }`}
          >
            <div className="flex items-center gap-2 min-w-0">
              <span
                className="h-2.5 w-2.5 shrink-0 rounded-full"
                style={{ backgroundColor: seg.color }}
              />
              <span className="truncate font-medium text-slate-700">{seg.category_name}</span>
            </div>
            <div className="flex items-center gap-2.5 shrink-0">
              <span className="font-mono-num text-[11px] text-slate-500">{seg.pct}%</span>
              <span className="font-mono-num font-semibold text-[#0f3d3e]">
                {formatRupiah(seg.total_amount)}
              </span>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
