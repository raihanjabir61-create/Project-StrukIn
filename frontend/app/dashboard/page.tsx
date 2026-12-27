"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  Plus,
  Receipt,
  ScanLine,
  Sparkles,
  TrendingUp,
  Wallet,
} from "lucide-react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { CategoryBreakdownItem, DashboardSummary, Transaction } from "@/types";
import {
  BentoSurface,
  LivePulseDot,
  SkeletonBlock,
} from "@/components/MotionPrimitives";
import { CategoryDonutChart, InteractiveTrendChart, type TrendItem } from "@/components/FinancialCharts";
import TransactionDrawer from "@/components/TransactionDrawer";
import ConfirmDialog from "@/components/ConfirmDialog";
import { useToast } from "@/components/ToastProvider";

type PeriodPreset = "all" | "month" | "3m";

function computePresetDates(preset: PeriodPreset): { start_date?: string; end_date?: string; month?: number; year?: number } {
  const now = new Date();
  if (preset === "month") {
    return { month: now.getMonth() + 1, year: now.getFullYear() };
  }
  if (preset === "3m") {
    const start = new Date(now.getFullYear(), now.getMonth() - 2, 1);
    return {
      start_date: start.toISOString().slice(0, 10),
      end_date: now.toISOString().slice(0, 10),
    };
  }
  return {};
}

export default function DashboardPage() {
  const { showToast } = useToast();
  const [periodMode, setPeriodMode] = useState<PeriodPreset>("all");
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [prevMonthSummary, setPrevMonthSummary] = useState<DashboardSummary | null>(null);
  const [categories, setCategories] = useState<CategoryBreakdownItem[]>([]);
  const [trends, setTrends] = useState<TrendItem[]>([]);
  const [recent, setRecent] = useState<Transaction[]>([]);
  const [selectedTx, setSelectedTx] = useState<Transaction | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Transaction | null>(null);
  const [deleting, setDeleting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadDashboard(mode: PeriodPreset) {
    if (!getToken()) {
      setLoading(false);
      setError("Masuk terlebih dahulu untuk melihat ringkasan keuangan pribadi Anda.");
      return;
    }

    setLoading(true);
    try {
      const params = computePresetDates(mode);
      const now = new Date();
      const prevDate = new Date(now.getFullYear(), now.getMonth() - 1, 1);

      const [sumRes, catRes, trendRes, txRes, prevRes] = await Promise.all([
        api.getDashboardSummary(params),
        api.getDashboardCategories(params),
        api.getDashboardTrends(params),
        api.getTransactions(
          params.month && params.year ? { month: params.month, year: params.year } : undefined
        ),
        mode === "month"
          ? api.getDashboardSummary({
              month: prevDate.getMonth() + 1,
              year: prevDate.getFullYear(),
            })
          : Promise.resolve(null),
      ]);

      setSummary(sumRes);
      setCategories(catRes);
      setTrends(trendRes);
      setRecent(txRes.slice(0, 7));
      setPrevMonthSummary(prevRes);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memuat dashboard.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard(periodMode);
  }, [periodMode]);

  async function handleConfirmDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await api.deleteTransaction(deleteTarget.id);
      showToast(`Transaksi "${deleteTarget.store_name}" berhasil dihapus.`, "success");
      setDeleteTarget(null);
      setSelectedTx(null);
      await loadDashboard(periodMode);
    } catch (err) {
      showToast(err instanceof Error ? err.message : "Gagal menghapus transaksi.", "error");
    } finally {
      setDeleting(false);
    }
  }

  const totalNum = Number(summary?.total_expense || 0);
  const topCategory = categories[0] || null;
  const topPct =
    totalNum > 0 && topCategory ? Math.round((Number(topCategory.total_amount) / totalNum) * 100) : 0;

  const prevTotal = Number(prevMonthSummary?.total_expense || 0);
  const deltaPct =
    periodMode === "month" && prevTotal > 0
      ? Math.round(((totalNum - prevTotal) / prevTotal) * 100)
      : null;

  return (
    <div className="space-y-5">
      {/* Page Header */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-[#0d7c66]">
            <LivePulseDot active={!error && !loading} />
            <span>Pusat Analitik Keuangan</span>
          </div>
          <h1 className="mt-0.5 text-2xl font-bold tracking-tight text-[#0f3d3e] sm:text-3xl">
            Dashboard Pengeluaran
          </h1>
          <p className="text-xs text-slate-500 sm:text-sm">
            Ringkasan transaksi, tren periode, dan distribusi kategori dari data struk terverifikasi.
          </p>
        </div>

        <div className="inline-flex rounded-xl border border-slate-200 bg-white p-1 shadow-xs">
          {(
            [
              { id: "all", label: "Semua Periode" },
              { id: "month", label: "Bulan Ini" },
              { id: "3m", label: "3 Bulan" },
            ] as const
          ).map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setPeriodMode(item.id)}
              className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                periodMode === item.id
                  ? "bg-[#0f3d3e] text-white"
                  : "text-slate-600 hover:text-[#0f3d3e]"
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </div>

      {loading && (
        <div className="space-y-4">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <SkeletonBlock className="h-28" />
            <SkeletonBlock className="h-28" />
            <SkeletonBlock className="h-28" />
            <SkeletonBlock className="h-28" />
          </div>
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
            <SkeletonBlock className="h-72 lg:col-span-7" />
            <SkeletonBlock className="h-72 lg:col-span-5" />
          </div>
        </div>
      )}

      {error && (
        <BentoSurface className="border-amber-200 bg-amber-50/80">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-sm font-medium text-amber-900">{error}</p>
            <Link
              href="/login"
              className="rounded-xl bg-[#0f3d3e] px-4 py-2 text-xs font-semibold text-white hover:bg-[#0a2c2d]"
            >
              Masuk ke Akun
            </Link>
          </div>
        </BentoSurface>
      )}

      {summary && !loading && (
        <>
          {/* KPI Row (Clickable Cards) */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <Link
              href="/reports"
              className="group rounded-2xl border border-slate-200/90 bg-white p-4 shadow-xs transition hover:border-[#0d7c66]/50 hover:shadow-md"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-500">Total Pengeluaran</span>
                <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#eef5f3] text-[#0d7c66]">
                  <Wallet className="h-4 w-4" />
                </span>
              </div>
              <p className="font-mono-num mt-2 text-2xl font-bold text-[#0f3d3e]">
                {formatRupiah(summary.total_expense)}
              </p>
              <div className="mt-2 flex items-center justify-between text-[11px] text-slate-500">
                {deltaPct !== null ? (
                  <span
                    className={`inline-flex items-center gap-0.5 font-semibold ${
                      deltaPct > 0 ? "text-amber-600" : "text-emerald-600"
                    }`}
                  >
                    {deltaPct > 0 ? (
                      <ArrowUpRight className="h-3.5 w-3.5" />
                    ) : (
                      <ArrowDownRight className="h-3.5 w-3.5" />
                    )}
                    {Math.abs(deltaPct)}% vs bulan lalu
                  </span>
                ) : (
                  <span>Lihat detail laporan</span>
                )}
                <ArrowUpRight className="h-3.5 w-3.5 opacity-0 transition group-hover:opacity-100" />
              </div>
            </Link>

            <Link
              href="/transactions"
              className="group rounded-2xl border border-slate-200/90 bg-white p-4 shadow-xs transition hover:border-[#0d7c66]/50 hover:shadow-md"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-500">Jumlah Transaksi</span>
                <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-slate-100 text-[#0f3d3e]">
                  <Receipt className="h-4 w-4" />
                </span>
              </div>
              <p className="font-mono-num mt-2 text-2xl font-bold text-[#0f3d3e]">
                {summary.transaction_count}
              </p>
              <p className="mt-2 text-[11px] text-slate-500">Klik untuk kelola daftar transaksi</p>
            </Link>

            <Link
              href="/transactions"
              className="group rounded-2xl border border-slate-200/90 bg-white p-4 shadow-xs transition hover:border-[#0d7c66]/50 hover:shadow-md"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-500">Rata-Rata / Struk</span>
                <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-slate-100 text-[#0f3d3e]">
                  <TrendingUp className="h-4 w-4" />
                </span>
              </div>
              <p className="font-mono-num mt-2 text-2xl font-bold text-[#0f3d3e]">
                {formatRupiah(summary.average_expense)}
              </p>
              <p className="mt-2 text-[11px] text-slate-500">Dihitung deterministik oleh backend</p>
            </Link>

            <Link
              href="/reports"
              className="group rounded-2xl border border-[#0f3d3e]/15 bg-[#0f3d3e] p-4 text-white shadow-xs transition hover:bg-[#134e4f]"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-emerald-200/80">
                  Kategori Terbesar
                </span>
                <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-white/15 text-emerald-200">
                  <BarChart3 className="h-4 w-4" />
                </span>
              </div>
              <p className="mt-2 truncate text-xl font-bold">
                {topCategory ? topCategory.category_name : "Belum Ada Data"}
              </p>
              <p className="font-mono-num mt-2 text-[11px] text-emerald-200">
                {topCategory
                  ? `${topPct}% • ${formatRupiah(topCategory.total_amount)}`
                  : "Scan struk pertama Anda"}
              </p>
            </Link>
          </div>

          {/* Insight Strip */}
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-emerald-200/70 bg-[#eef5f3] px-4 py-3 text-xs text-[#0f3d3e]">
            <div className="flex items-center gap-2.5">
              <Sparkles className="h-4 w-4 shrink-0 text-[#0d7c66]" />
              <span>
                {topCategory
                  ? `Insight: Pengeluaran terbesar Anda berada di kategori "${topCategory.category_name}" (${topPct}% dari total periode ini, ${topCategory.transaction_count} transaksi).`
                  : "Mulai catat pengeluaran pertama Anda dengan memindai foto struk belanja."}
              </span>
            </div>
            <Link
              href="/receipts/upload"
              className="inline-flex items-center gap-1.5 font-semibold text-[#0d7c66] hover:underline"
            >
              <ScanLine className="h-3.5 w-3.5" />
              <span>Scan Struk Baru</span>
            </Link>
          </div>

          {/* Interactive Charts Row */}
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
            <BentoSurface className="lg:col-span-7">
              <div className="mb-3 flex items-center justify-between">
                <div>
                  <h2 className="text-sm font-bold text-[#0f3d3e]">Tren Pengeluaran Periode</h2>
                  <p className="text-xs text-slate-500">
                    Arahkan kursor atau sentuh batang grafik untuk melihat nominal per periode.
                  </p>
                </div>
              </div>
              <InteractiveTrendChart data={trends} />
            </BentoSurface>

            <BentoSurface className="lg:col-span-5">
              <div className="mb-3">
                <h2 className="text-sm font-bold text-[#0f3d3e]">Distribusi per Kategori</h2>
                <p className="text-xs text-slate-500">
                  Proporsi pengeluaran berdasarkan kategori transaksi.
                </p>
              </div>
              <CategoryDonutChart categories={categories} totalExpense={totalNum} />
            </BentoSurface>
          </div>

          {/* Recent Transactions */}
          <BentoSurface>
            <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-sm font-bold text-[#0f3d3e]">Aktivitas Transaksi Terbaru</h2>
                <p className="text-xs text-slate-500">
                  Klik baris transaksi untuk membuka rincian barang dan komponen biaya.
                </p>
              </div>
              <Link
                href="/transactions"
                className="text-xs font-semibold text-[#0d7c66] hover:underline"
              >
                Lihat Semua →
              </Link>
            </div>

            {recent.length === 0 ? (
              <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 py-8 text-center">
                <p className="text-sm font-medium text-slate-600">
                  Belum ada transaksi pada periode ini.
                </p>
                <Link
                  href="/receipts/upload"
                  className="mt-3 inline-flex items-center gap-1.5 rounded-xl bg-[#0d7c66] px-4 py-2 text-xs font-semibold text-white"
                >
                  <Plus className="h-3.5 w-3.5" />
                  <span>Upload Struk</span>
                </Link>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-200 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    <tr>
                      <th className="py-2.5 pr-3">Merchant / Toko</th>
                      <th className="px-3 py-2.5">Tanggal</th>
                      <th className="hidden px-3 py-2.5 sm:table-cell">Kategori</th>
                      <th className="hidden px-3 py-2.5 text-right md:table-cell">Item</th>
                      <th className="py-2.5 pl-3 text-right">Total</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {recent.map((tx) => (
                      <tr
                        key={tx.id}
                        onClick={() => setSelectedTx(tx)}
                        className="cursor-pointer transition hover:bg-[#eef5f3]/60"
                      >
                        <td className="py-3 pr-3">
                          <span className="font-semibold text-[#0f3d3e]">{tx.store_name}</span>
                          <p className="text-[11px] text-slate-500 sm:hidden">
                            {tx.category_name || "Lainnya"}
                          </p>
                        </td>
                        <td className="font-mono-num px-3 py-3 text-xs text-slate-600">
                          {tx.transaction_date}
                        </td>
                        <td className="hidden px-3 py-3 sm:table-cell">
                          <span className="rounded-full bg-[#eef5f3] px-2.5 py-0.5 text-xs font-medium text-[#0f3d3e]">
                            {tx.category_name || "Lainnya"}
                          </span>
                        </td>
                        <td className="font-mono-num hidden px-3 py-3 text-right text-xs text-slate-500 md:table-cell">
                          {tx.items?.length || 1}
                        </td>
                        <td className="font-mono-num py-3 pl-3 text-right font-bold text-[#0f3d3e]">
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

      <TransactionDrawer
        transaction={selectedTx}
        onClose={() => setSelectedTx(null)}
        onDelete={(tx) => setDeleteTarget(tx)}
      />

      <ConfirmDialog
        open={Boolean(deleteTarget)}
        title="Hapus Transaksi?"
        message={`Transaksi "${deleteTarget?.store_name}" akan dihapus permanen dari PostgreSQL.`}
        confirmLabel="Ya, Hapus"
        loading={deleting}
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteTarget(null)}
      />
    </div>
  );
}
