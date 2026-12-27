"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { Calendar, Download, FileText, Filter, Loader2, TrendingUp } from "lucide-react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { Category, CategoryBreakdownItem, DashboardSummary } from "@/types";
import { BentoSurface, SkeletonBlock } from "@/components/MotionPrimitives";
import {
  CategoryDonutChart,
  InteractiveTrendChart,
  type TrendItem,
} from "@/components/FinancialCharts";
import { useToast } from "@/components/ToastProvider";

type ReportPreset = "this_month" | "last_month" | "3m" | "6m" | "this_year" | "custom";

function resolvePresetParams(
  preset: ReportPreset,
  customStart: string,
  customEnd: string
): { month?: number; year?: number; start_date?: string; end_date?: string } {
  const now = new Date();
  if (preset === "this_month") {
    return { month: now.getMonth() + 1, year: now.getFullYear() };
  }
  if (preset === "last_month") {
    const prev = new Date(now.getFullYear(), now.getMonth() - 1, 1);
    return { month: prev.getMonth() + 1, year: prev.getFullYear() };
  }
  if (preset === "3m") {
    const start = new Date(now.getFullYear(), now.getMonth() - 2, 1);
    return { start_date: start.toISOString().slice(0, 10), end_date: now.toISOString().slice(0, 10) };
  }
  if (preset === "6m") {
    const start = new Date(now.getFullYear(), now.getMonth() - 5, 1);
    return { start_date: start.toISOString().slice(0, 10), end_date: now.toISOString().slice(0, 10) };
  }
  if (preset === "this_year") {
    return { year: now.getFullYear() };
  }
  return {
    start_date: customStart || undefined,
    end_date: customEnd || undefined,
  };
}

export default function ReportsPage() {
  const { showToast } = useToast();
  const [mounted, setMounted] = useState(false);
  const [preset, setPreset] = useState<ReportPreset>("this_month");
  const [customStart, setCustomStart] = useState("");
  const [customEnd, setCustomEnd] = useState("");
  const [categoryId, setCategoryId] = useState<number | undefined>(undefined);
  const [categoriesList, setCategoriesList] = useState<Category[]>([]);

  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [byCategory, setByCategory] = useState<CategoryBreakdownItem[]>([]);
  const [trends, setTrends] = useState<TrendItem[]>([]);
  const [rows, setRows] = useState<
    Array<{
      id: number;
      transaction_date: string;
      store_name: string;
      category_name: string;
      total_amount: string;
    }>
  >([]);
  const [loading, setLoading] = useState(true);
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const now = new Date();
    const start = new Date(now.getFullYear(), now.getMonth(), 1);
    setCustomStart(start.toISOString().slice(0, 10));
    setCustomEnd(now.toISOString().slice(0, 10));
    setMounted(true);
  }, []);

  const loadReport = useCallback(async () => {
    if (!getToken()) {
      setLoading(false);
      setError("Silakan masuk terlebih dahulu untuk melihat laporan pengeluaran.");
      return;
    }
    if (preset === "custom" && customStart && customEnd && customStart > customEnd) {
      setError("Tanggal mulai tidak boleh lebih besar dari tanggal akhir.");
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const params = {
        ...resolvePresetParams(preset, customStart, customEnd),
        category_id: categoryId,
      };
      const [sumRes, catRes, trendRes, txRes, catsMeta] = await Promise.all([
        api.getDashboardSummary(params),
        api.getDashboardCategories(params),
        api.getDashboardTrends(params),
        api.getReportTransactions(params),
        api.getCategories(),
      ]);
      setSummary(sumRes);
      setByCategory(catRes);
      setTrends(trendRes);
      setRows(txRes);
      setCategoriesList(catsMeta);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memuat laporan keuangan.");
    } finally {
      setLoading(false);
    }
  }, [preset, customStart, customEnd, categoryId]);

  useEffect(() => {
    if (!mounted) return;
    loadReport();
  }, [mounted, loadReport]);

  async function handleExportPdf() {
    if (!getToken()) {
      showToast("Silakan login terlebih dahulu untuk mengekspor PDF.", "error");
      return;
    }
    setExporting(true);
    try {
      const params = {
        ...resolvePresetParams(preset, customStart, customEnd),
        category_id: categoryId,
      };
      const { blob, filename } = await api.exportReportPdf(params);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      showToast(`Berhasil mengunduh ${filename}`, "success");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "Gagal mengekspor laporan PDF.", "error");
    } finally {
      setExporting(false);
    }
  }

  const totalNum = Number(summary?.total_expense || 0);
  const topCat = byCategory[0] || null;
  const highestTx = rows.reduce(
    (max, r) => (Number(r.total_amount) > Number(max?.total_amount || 0) ? r : max),
    null as (typeof rows)[number] | null
  );

  return (
    <div className="space-y-5">
      {/* Header + Export PDF CTA */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#0f3d3e] sm:text-3xl">
            Laporan Keuangan & Export PDF
          </h1>
          <p className="text-xs text-slate-500 sm:text-sm">
            Analisis tren, distribusi kategori, pengeluaran tertinggi, dan unduh laporan PDF resmi.
          </p>
        </div>

        <button
          type="button"
          onClick={handleExportPdf}
          disabled={exporting || loading || Boolean(error)}
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-[#0d7c66] px-4 py-2.5 text-xs font-semibold text-white shadow-sm transition hover:bg-[#0a6351] disabled:opacity-50 active:scale-[0.98]"
        >
          {exporting ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Download className="h-4 w-4" />
          )}
          <span>{exporting ? "Membuat PDF..." : "Export PDF"}</span>
        </button>
      </div>

      {/* Filter Toolbar */}
      {mounted && (
        <BentoSurface className="space-y-3 p-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="mr-1 inline-flex items-center gap-1 text-xs font-semibold text-slate-500">
                <Calendar className="h-3.5 w-3.5" />
                Periode:
              </span>
              {(
                [
                  { id: "this_month", label: "Bulan Ini" },
                  { id: "last_month", label: "Bulan Lalu" },
                  { id: "3m", label: "3 Bulan" },
                  { id: "6m", label: "6 Bulan" },
                  { id: "this_year", label: "Tahun Ini" },
                  { id: "custom", label: "Rentang Khusus" },
                ] as const
              ).map((item) => (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setPreset(item.id)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                    preset === item.id
                      ? "bg-[#0f3d3e] text-white"
                      : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                  }`}
                >
                  {item.label}
                </button>
              ))}
            </div>

            <div className="flex items-center gap-2">
              <Filter className="h-3.5 w-3.5 text-slate-400" />
              <select
                value={categoryId ?? ""}
                onChange={(e) =>
                  setCategoryId(e.target.value ? Number(e.target.value) : undefined)
                }
                aria-label="Filter kategori laporan"
                className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-[#0f3d3e] outline-none focus:border-[#0d7c66]"
              >
                <option value="">Semua Kategori</option>
                {categoriesList.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {preset === "custom" && (
            <div className="flex flex-wrap items-center gap-3 border-t border-slate-100 pt-3 text-xs">
              <div className="flex items-center gap-2">
                <label className="font-semibold text-slate-600">Dari:</label>
                <input
                  type="date"
                  value={customStart}
                  onChange={(e) => setCustomStart(e.target.value)}
                  className="font-mono-num rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs outline-none focus:border-[#0d7c66]"
                />
              </div>
              <div className="flex items-center gap-2">
                <label className="font-semibold text-slate-600">Sampai:</label>
                <input
                  type="date"
                  value={customEnd}
                  onChange={(e) => setCustomEnd(e.target.value)}
                  className="font-mono-num rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs outline-none focus:border-[#0d7c66]"
                />
              </div>
            </div>
          )}
        </BentoSurface>
      )}

      {error && (
        <BentoSurface className="border-red-200 bg-red-50/80">
          <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-red-800">
            <span>{error}</span>
            <Link href="/login" className="font-semibold underline">
              Masuk di sini
            </Link>
          </div>
        </BentoSurface>
      )}

      {loading && <SkeletonBlock className="h-72 w-full" />}

      {summary && !loading && (
        <>
          {/* Summary Preview Strip before Export */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <BentoSurface>
              <p className="text-xs font-semibold text-slate-500">Total Pengeluaran</p>
              <p className="font-mono-num mt-1.5 text-2xl font-bold text-[#0f3d3e]">
                {formatRupiah(summary.total_expense)}
              </p>
            </BentoSurface>
            <BentoSurface>
              <p className="text-xs font-semibold text-slate-500">Jumlah Transaksi</p>
              <p className="font-mono-num mt-1.5 text-2xl font-bold text-[#0f3d3e]">
                {summary.transaction_count}
              </p>
            </BentoSurface>
            <BentoSurface>
              <p className="text-xs font-semibold text-slate-500">Rata-Rata Transaksi</p>
              <p className="font-mono-num mt-1.5 text-2xl font-bold text-[#0f3d3e]">
                {formatRupiah(summary.average_expense)}
              </p>
            </BentoSurface>
            <BentoSurface className="bg-[#eef5f3] border-emerald-200/70">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold text-[#0f3d3e]">Pengeluaran Tertinggi</p>
                <TrendingUp className="h-4 w-4 text-[#0d7c66]" />
              </div>
              <p className="font-mono-num mt-1.5 text-xl font-bold text-[#0d7c66]">
                {highestTx ? formatRupiah(highestTx.total_amount) : "Rp 0"}
              </p>
              <p className="mt-1 truncate text-[11px] text-slate-600">
                {highestTx
                  ? `${highestTx.store_name} (${highestTx.transaction_date})`
                  : "Belum ada transaksi"}
              </p>
            </BentoSurface>
          </div>

          {/* Charts */}
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
            <BentoSurface className="lg:col-span-7">
              <h2 className="mb-3 text-sm font-bold text-[#0f3d3e]">
                Grafik Pengeluaran Periode
              </h2>
              <InteractiveTrendChart data={trends} />
            </BentoSurface>
            <BentoSurface className="lg:col-span-5">
              <h2 className="mb-3 text-sm font-bold text-[#0f3d3e]">
                Proporsi Kategori ({byCategory.length} kategori)
              </h2>
              <CategoryDonutChart categories={byCategory} totalExpense={totalNum} />
            </BentoSurface>
          </div>

          {/* Table Ready for Export */}
          <BentoSurface>
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-[#0d7c66]" />
                <h2 className="text-sm font-bold text-[#0f3d3e]">
                  Pratinjau Data Laporan ({rows.length} transaksi)
                </h2>
              </div>
              {topCat && (
                <span className="rounded-full bg-[#eef5f3] px-3 py-1 text-xs font-semibold text-[#0f3d3e]">
                  Terbesar: {topCat.category_name} ({formatRupiah(topCat.total_amount)})
                </span>
              )}
            </div>

            {rows.length === 0 ? (
              <div className="rounded-xl border border-dashed border-slate-200 py-8 text-center text-xs text-slate-500">
                Tidak ada transaksi pada periode dan filter kategori yang dipilih.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-200 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    <tr>
                      <th className="py-2.5 pr-3">No.</th>
                      <th className="px-3 py-2.5">Tanggal</th>
                      <th className="px-3 py-2.5">Nama Toko</th>
                      <th className="px-3 py-2.5">Kategori</th>
                      <th className="py-2.5 pl-3 text-right">Total</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {rows.map((tx, idx) => (
                      <tr key={tx.id} className="hover:bg-slate-50">
                        <td className="font-mono-num py-2.5 pr-3 text-xs text-slate-400">
                          {idx + 1}
                        </td>
                        <td className="font-mono-num px-3 py-2.5 text-xs text-slate-600">
                          {tx.transaction_date}
                        </td>
                        <td className="px-3 py-2.5 font-semibold text-[#0f3d3e]">
                          <Link href={`/transactions/${tx.id}`} className="hover:underline">
                            {tx.store_name}
                          </Link>
                        </td>
                        <td className="px-3 py-2.5 text-xs text-slate-600">{tx.category_name}</td>
                        <td className="font-mono-num py-2.5 pl-3 text-right font-bold text-[#0f3d3e]">
                          {formatRupiah(tx.total_amount)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </BentoSurface>
        </>
      )}
    </div>
  );
}
