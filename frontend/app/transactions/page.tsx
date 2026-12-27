"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  Plus,
  Receipt,
  Search,
  Trash2,
  X,
} from "lucide-react";
import { api, formatRupiah, getToken } from "@/services/api";
import type { Category, Transaction } from "@/types";
import {
  BentoSurface,
  SkeletonBlock,
  SPRING_PHYSICS,
} from "@/components/MotionPrimitives";
import TransactionDrawer from "@/components/TransactionDrawer";
import ConfirmDialog from "@/components/ConfirmDialog";
import { useToast } from "@/components/ToastProvider";

type SortMode = "date_desc" | "date_asc" | "amount_desc" | "amount_asc";
const PAGE_SIZE = 10;

export default function TransactionsPage() {
  const { showToast } = useToast();
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showForm, setShowForm] = useState(false);

  // Filters & search
  const [search, setSearch] = useState("");
  const [filterCat, setFilterCat] = useState<number | "">("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [minAmount, setMinAmount] = useState("");
  const [maxAmount, setMaxAmount] = useState("");
  const [sortBy, setSortBy] = useState<SortMode>("date_desc");
  const [page, setPage] = useState(1);

  // Drawer & Delete modal
  const [selectedTx, setSelectedTx] = useState<Transaction | null>(null);
  const [deleteTarget, setDeleteTarget] = useState<Transaction | null>(null);
  const [deleting, setDeleting] = useState(false);

  // Manual create form
  const [storeName, setStoreName] = useState("");
  const [txDate, setTxDate] = useState("");
  const [categoryId, setCategoryId] = useState<number>(1);
  const [itemName, setItemName] = useState("");
  const [quantity, setQuantity] = useState<number>(1);
  const [unitPrice, setUnitPrice] = useState<number>(0);

  async function loadData() {
    if (!getToken()) {
      setLoading(false);
      setError("Silakan masuk terlebih dahulu untuk melihat daftar transaksi.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const [txs, cats] = await Promise.all([api.getTransactions(), api.getCategories()]);
      setTransactions(txs);
      setCategories(cats);
      if (cats.length > 0) setCategoryId(cats[0].id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal memuat daftar transaksi.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    setTxDate(new Date().toISOString().slice(0, 10));
    loadData();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    try {
      await api.createTransaction({
        category_id: categoryId,
        transaction_date: txDate,
        store_name: storeName,
        items: [{ item_name: itemName, quantity, unit_price: unitPrice }],
      });
      setShowForm(false);
      setStoreName("");
      setItemName("");
      setQuantity(1);
      setUnitPrice(0);
      showToast("Transaksi manual berhasil ditambahkan.", "success");
      await loadData();
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Gagal menambah transaksi.";
      setError(msg);
      showToast(msg, "error");
    }
  }

  async function handleConfirmDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await api.deleteTransaction(deleteTarget.id);
      setTransactions((prev) => prev.filter((t) => t.id !== deleteTarget.id));
      showToast(`Transaksi "${deleteTarget.store_name}" dihapus.`, "success");
      setDeleteTarget(null);
      setSelectedTx(null);
    } catch (err) {
      showToast(err instanceof Error ? err.message : "Gagal menghapus transaksi.", "error");
    } finally {
      setDeleting(false);
    }
  }

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    const min = minAmount ? Number(minAmount) : null;
    const max = maxAmount ? Number(maxAmount) : null;

    const list = transactions.filter((tx) => {
      if (filterCat !== "" && tx.category_id !== filterCat) return false;
      if (startDate && tx.transaction_date < startDate) return false;
      if (endDate && tx.transaction_date > endDate) return false;
      const amt = Number(tx.total_amount || 0);
      if (min !== null && amt < min) return false;
      if (max !== null && amt > max) return false;
      if (q) {
        const hay = [
          tx.store_name,
          tx.category_name || "",
          tx.notes || "",
          ...(tx.items || []).map((i) => i.item_name),
        ]
          .join(" ")
          .toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    return [...list].sort((a, b) => {
      if (sortBy === "date_asc") return a.transaction_date.localeCompare(b.transaction_date);
      if (sortBy === "amount_desc") return Number(b.total_amount) - Number(a.total_amount);
      if (sortBy === "amount_asc") return Number(a.total_amount) - Number(b.total_amount);
      return b.transaction_date.localeCompare(a.transaction_date) || b.id - a.id;
    });
  }, [transactions, search, filterCat, startDate, endDate, minAmount, maxAmount, sortBy]);

  const totalPages = Math.max(1, Math.ceil(filtered.length / PAGE_SIZE));
  const currentPage = Math.min(page, totalPages);
  const paginated = filtered.slice((currentPage - 1) * PAGE_SIZE, currentPage * PAGE_SIZE);

  useEffect(() => {
    setPage(1);
  }, [search, filterCat, startDate, endDate, minAmount, maxAmount, sortBy]);

  function resetFilters() {
    setSearch("");
    setFilterCat("");
    setStartDate("");
    setEndDate("");
    setMinAmount("");
    setMaxAmount("");
    setSortBy("date_desc");
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-[#0f3d3e] sm:text-3xl">
            Daftar Transaksi
          </h1>
          <p className="text-xs text-slate-500 sm:text-sm">
            Cari, filter, urutkan, dan periksa rincian item dari seluruh transaksi Anda.
          </p>
        </div>

        <button
          type="button"
          onClick={() => setShowForm(!showForm)}
          className="inline-flex items-center gap-2 rounded-xl bg-[#0f3d3e] px-4 py-2.5 text-xs font-semibold text-white shadow-xs transition hover:bg-[#0a2c2d] active:scale-[0.98]"
        >
          {showForm ? <X className="h-4 w-4" /> : <Plus className="h-4 w-4" />}
          <span>{showForm ? "Tutup Form" : "Tambah Manual"}</span>
        </button>
      </div>

      {error && (
        <BentoSurface className="border-red-200 bg-red-50/80 p-4">
          <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-red-800">
            <span>{error}</span>
            <Link href="/login" className="font-semibold underline">
              Masuk di sini
            </Link>
          </div>
        </BentoSurface>
      )}

      <AnimatePresence>
        {showForm && (
          <motion.div
            initial={{ opacity: 0, y: -8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={SPRING_PHYSICS}
          >
            <BentoSurface>
              <form onSubmit={handleCreate} className="space-y-4">
                <h2 className="text-sm font-bold text-[#0f3d3e]">Tambah Transaksi Manual</h2>
                <div className="grid gap-3 sm:grid-cols-3">
                  <div className="flex flex-col gap-1.5">
                    <label className="text-xs font-semibold text-slate-600">Nama Toko</label>
                    <input
                      type="text"
                      required
                      placeholder="Contoh: Minimarket Nusantara"
                      value={storeName}
                      onChange={(e) => setStoreName(e.target.value)}
                      className="rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-[#0d7c66]"
                    />
                  </div>
                  <div className="flex flex-col gap-1.5">
                    <label className="text-xs font-semibold text-slate-600">Tanggal</label>
                    <input
                      type="date"
                      required
                      value={txDate}
                      onChange={(e) => setTxDate(e.target.value)}
                      className="font-mono-num rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-[#0d7c66]"
                    />
                  </div>
                  <div className="flex flex-col gap-1.5">
                    <label className="text-xs font-semibold text-slate-600">Kategori</label>
                    <select
                      value={categoryId}
                      onChange={(e) => setCategoryId(Number(e.target.value))}
                      className="rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-[#0d7c66]"
                    >
                      {categories.map((c) => (
                        <option key={c.id} value={c.id}>
                          {c.name}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
                <div className="grid gap-3 sm:grid-cols-3">
                  <div className="flex flex-col gap-1.5">
                    <label className="text-xs font-semibold text-slate-600">Nama Barang</label>
                    <input
                      type="text"
                      required
                      placeholder="Contoh: Kopi Susu"
                      value={itemName}
                      onChange={(e) => setItemName(e.target.value)}
                      className="rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-[#0d7c66]"
                    />
                  </div>
                  <div className="flex flex-col gap-1.5">
                    <label className="text-xs font-semibold text-slate-600">Kuantitas</label>
                    <input
                      type="number"
                      min={1}
                      required
                      value={quantity}
                      onChange={(e) => setQuantity(Number(e.target.value))}
                      className="font-mono-num rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-[#0d7c66]"
                    />
                  </div>
                  <div className="flex flex-col gap-1.5">
                    <label className="text-xs font-semibold text-slate-600">Harga Satuan (Rp)</label>
                    <input
                      type="number"
                      min={0}
                      required
                      value={unitPrice}
                      onChange={(e) => setUnitPrice(Number(e.target.value))}
                      className="font-mono-num rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-[#0d7c66]"
                    />
                  </div>
                </div>
                <div className="flex justify-end">
                  <button
                    type="submit"
                    className="rounded-xl bg-[#0d7c66] px-5 py-2 text-xs font-semibold text-white hover:bg-[#0a6351]"
                  >
                    Simpan Transaksi
                  </button>
                </div>
              </form>
            </BentoSurface>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Search, Filter & Sort Toolbar */}
      {!error && (
        <BentoSurface className="space-y-3 p-4">
          <div className="grid grid-cols-1 gap-3 md:grid-cols-12">
            <div className="relative md:col-span-4">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Cari toko, nama barang, atau catatan..."
                className="w-full rounded-xl border border-slate-200 bg-slate-50 py-2 pl-9 pr-3 text-xs outline-none focus:border-[#0d7c66] focus:bg-white"
              />
            </div>

            <div className="md:col-span-3">
              <select
                value={filterCat}
                onChange={(e) => setFilterCat(e.target.value ? Number(e.target.value) : "")}
                aria-label="Filter kategori"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700 outline-none focus:border-[#0d7c66]"
              >
                <option value="">Semua Kategori</option>
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="flex items-center gap-2 md:col-span-3">
              <ArrowUpDown className="h-3.5 w-3.5 shrink-0 text-slate-400" />
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as SortMode)}
                aria-label="Urutkan transaksi"
                className="w-full rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700 outline-none focus:border-[#0d7c66]"
              >
                <option value="date_desc">Terbaru</option>
                <option value="date_asc">Terlama</option>
                <option value="amount_desc">Nominal Tertinggi</option>
                <option value="amount_asc">Nominal Terendah</option>
              </select>
            </div>

            <div className="flex justify-end md:col-span-2">
              <button
                type="button"
                onClick={resetFilters}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50"
              >
                Reset Filter
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3 border-t border-slate-100 pt-3 sm:grid-cols-4">
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              aria-label="Tanggal mulai"
              className="font-mono-num rounded-xl border border-slate-200 px-3 py-1.5 text-xs outline-none focus:border-[#0d7c66]"
            />
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              aria-label="Tanggal akhir"
              className="font-mono-num rounded-xl border border-slate-200 px-3 py-1.5 text-xs outline-none focus:border-[#0d7c66]"
            />
            <input
              type="number"
              min={0}
              placeholder="Nominal Min (Rp)"
              value={minAmount}
              onChange={(e) => setMinAmount(e.target.value)}
              className="font-mono-num rounded-xl border border-slate-200 px-3 py-1.5 text-xs outline-none focus:border-[#0d7c66]"
            />
            <input
              type="number"
              min={0}
              placeholder="Nominal Maks (Rp)"
              value={maxAmount}
              onChange={(e) => setMaxAmount(e.target.value)}
              className="font-mono-num rounded-xl border border-slate-200 px-3 py-1.5 text-xs outline-none focus:border-[#0d7c66]"
            />
          </div>
        </BentoSurface>
      )}

      {loading && (
        <div className="space-y-3">
          <SkeletonBlock className="h-14 w-full" />
          <SkeletonBlock className="h-14 w-full" />
          <SkeletonBlock className="h-14 w-full" />
        </div>
      )}

      {!loading && !error && (
        <BentoSurface className="overflow-hidden p-0">
          {paginated.length === 0 ? (
            <div className="flex flex-col items-center justify-center p-10 text-center">
              <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-2xl bg-[#eef5f3] text-[#0d7c66]">
                <Receipt className="h-5 w-5" />
              </div>
              <p className="text-sm font-semibold text-slate-700">
                Tidak ada transaksi yang cocok dengan filter
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Coba ubah kata kunci pencarian atau scan foto struk baru.
              </p>
            </div>
          ) : (
            <>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-slate-200 bg-slate-50/80 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                    <tr>
                      <th className="px-4 py-3">Toko / Merchant</th>
                      <th className="px-4 py-3">Tanggal</th>
                      <th className="hidden px-4 py-3 sm:table-cell">Kategori</th>
                      <th className="hidden px-4 py-3 md:table-cell">Rincian Item</th>
                      <th className="px-4 py-3 text-right">Total</th>
                      <th className="px-4 py-3 text-right">Aksi</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {paginated.map((tx) => (
                      <tr
                        key={tx.id}
                        onClick={() => setSelectedTx(tx)}
                        className="cursor-pointer transition hover:bg-[#eef5f3]/60"
                      >
                        <td className="px-4 py-3">
                          <span className="font-semibold text-[#0f3d3e]">{tx.store_name}</span>
                          <p className="text-[11px] text-slate-500 sm:hidden">
                            {tx.category_name || "Lainnya"}
                          </p>
                        </td>
                        <td className="font-mono-num px-4 py-3 text-xs text-slate-600">
                          {tx.transaction_date}
                        </td>
                        <td className="hidden px-4 py-3 sm:table-cell">
                          <span className="rounded-full bg-[#eef5f3] px-2.5 py-0.5 text-xs font-medium text-[#0f3d3e]">
                            {tx.category_name || "Lainnya"}
                          </span>
                        </td>
                        <td className="hidden px-4 py-3 text-xs text-slate-500 md:table-cell">
                          {tx.items?.length || 0} item
                          {tx.items?.[0] ? ` (${tx.items[0].item_name}...)` : ""}
                        </td>
                        <td className="font-mono-num px-4 py-3 text-right font-bold text-[#0f3d3e]">
                          {formatRupiah(tx.total_amount)}
                        </td>
                        <td
                          className="px-4 py-3 text-right"
                          onClick={(e) => e.stopPropagation()}
                        >
                          <button
                            type="button"
                            onClick={() => setDeleteTarget(tx)}
                            aria-label={`Hapus ${tx.store_name}`}
                            className="rounded-lg p-1.5 text-slate-400 hover:bg-red-50 hover:text-red-600"
                          >
                            <Trash2 className="h-4 w-4" />
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Pagination Footer */}
              <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 px-4 py-3 text-xs text-slate-600">
                <span>
                  Menampilkan {(currentPage - 1) * PAGE_SIZE + 1}–
                  {Math.min(currentPage * PAGE_SIZE, filtered.length)} dari {filtered.length}{" "}
                  transaksi
                </span>
                <div className="flex items-center gap-1.5">
                  <button
                    type="button"
                    disabled={currentPage <= 1}
                    onClick={() => setPage((p) => Math.max(1, p - 1))}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-semibold disabled:opacity-40"
                  >
                    <ChevronLeft className="h-3.5 w-3.5" />
                    Prev
                  </button>
                  <span className="font-mono-num px-2 font-semibold">
                    {currentPage} / {totalPages}
                  </span>
                  <button
                    type="button"
                    disabled={currentPage >= totalPages}
                    onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-semibold disabled:opacity-40"
                  >
                    Next
                    <ChevronRight className="h-3.5 w-3.5" />
                  </button>
                </div>
              </div>
            </>
          )}
        </BentoSurface>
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
