"use client";

import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import { Calendar, ExternalLink, Receipt, Trash2, X } from "lucide-react";
import { formatRupiah } from "@/services/api";
import type { Transaction } from "@/types";
import { SPRING_PHYSICS } from "@/components/MotionPrimitives";

export default function TransactionDrawer({
  transaction,
  onClose,
  onDelete,
}: {
  transaction: Transaction | null;
  onClose: () => void;
  onDelete: (tx: Transaction) => void;
}) {
  return (
    <AnimatePresence>
      {transaction && (
        <div className="fixed inset-0 z-50 flex justify-end">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-[2px]"
          />
          <motion.aside
            initial={{ x: "100%" }}
            animate={{ x: 0 }}
            exit={{ x: "100%" }}
            transition={SPRING_PHYSICS}
            className="relative z-10 flex h-full w-full max-w-md flex-col bg-white shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-slate-100 px-5 py-4">
              <div className="flex items-center gap-2.5">
                <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#eef5f3] text-[#0d7c66]">
                  <Receipt className="h-4 w-4" />
                </span>
                <div>
                  <h3 className="text-sm font-bold text-[#0f3d3e]">{transaction.store_name}</h3>
                  <p className="font-mono-num text-[11px] text-slate-500">
                    Transaksi #{transaction.id}
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={onClose}
                aria-label="Tutup panel"
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="flex-1 space-y-5 overflow-y-auto p-5">
              <div className="rounded-2xl bg-[#0f3d3e] p-4 text-white">
                <p className="text-[11px] font-semibold uppercase tracking-wider text-emerald-200/80">
                  Total Pembayaran
                </p>
                <p className="font-mono-num mt-1 text-2xl font-bold">
                  {formatRupiah(transaction.total_amount)}
                </p>
                <div className="mt-3 flex flex-wrap items-center gap-3 text-xs text-emerald-100">
                  <span className="inline-flex items-center gap-1">
                    <Calendar className="h-3.5 w-3.5" />
                    {transaction.transaction_date}
                  </span>
                  <span className="rounded-full bg-white/15 px-2.5 py-0.5 font-medium">
                    {transaction.category_name || "Lainnya"}
                  </span>
                </div>
              </div>

              <div>
                <h4 className="mb-2 text-xs font-bold uppercase tracking-wider text-slate-500">
                  Rincian Barang ({transaction.items?.length || 0})
                </h4>
                <div className="divide-y divide-slate-100 rounded-2xl border border-slate-200">
                  {(transaction.items || []).map((item, idx) => (
                    <div key={idx} className="flex items-center justify-between px-3.5 py-2.5 text-xs">
                      <div className="min-w-0 pr-2">
                        <p className="truncate font-semibold text-slate-800">{item.item_name}</p>
                        <p className="font-mono-num text-slate-500">
                          {item.quantity} × {formatRupiah(item.unit_price)}
                        </p>
                      </div>
                      <span className="font-mono-num shrink-0 font-bold text-[#0f3d3e]">
                        {formatRupiah(
                          item.subtotal ?? Number(item.quantity) * Number(item.unit_price)
                        )}
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="space-y-1.5 rounded-2xl border border-slate-200 bg-slate-50/70 p-4 text-xs">
                <div className="flex justify-between text-slate-600">
                  <span>Subtotal Item</span>
                  <span className="font-mono-num font-semibold">
                    {formatRupiah(transaction.items_subtotal ?? transaction.total_amount)}
                  </span>
                </div>
                {Number(transaction.discount_amount || 0) > 0 && (
                  <div className="flex justify-between text-emerald-700">
                    <span>Diskon</span>
                    <span className="font-mono-num">
                      -{formatRupiah(transaction.discount_amount || 0)}
                    </span>
                  </div>
                )}
                {Number(transaction.tax_amount || 0) > 0 && (
                  <div className="flex justify-between text-slate-600">
                    <span>Pajak / PPN</span>
                    <span className="font-mono-num">
                      {formatRupiah(transaction.tax_amount || 0)}
                    </span>
                  </div>
                )}
                {Number(transaction.service_charge || 0) > 0 && (
                  <div className="flex justify-between text-slate-600">
                    <span>Service Charge</span>
                    <span className="font-mono-num">
                      {formatRupiah(transaction.service_charge || 0)}
                    </span>
                  </div>
                )}
                {Number(transaction.other_charges || 0) > 0 && (
                  <div className="flex justify-between text-slate-600">
                    <span>Biaya Tambahan</span>
                    <span className="font-mono-num">
                      {formatRupiah(transaction.other_charges || 0)}
                    </span>
                  </div>
                )}
                {Number(transaction.rounding_amount || 0) !== 0 && (
                  <div className="flex justify-between text-slate-600">
                    <span>Pembulatan</span>
                    <span className="font-mono-num">
                      {formatRupiah(transaction.rounding_amount || 0)}
                    </span>
                  </div>
                )}
                <div className="flex justify-between border-t border-slate-200 pt-2 font-bold text-[#0f3d3e]">
                  <span>Grand Total</span>
                  <span className="font-mono-num">{formatRupiah(transaction.total_amount)}</span>
                </div>
              </div>

              {transaction.notes && (
                <div className="rounded-xl border border-slate-200 p-3 text-xs text-slate-600">
                  <span className="font-semibold text-slate-800">Catatan:</span>{" "}
                  {transaction.notes}
                </div>
              )}
            </div>

            <div className="flex items-center justify-between gap-2 border-t border-slate-100 p-4">
              <button
                type="button"
                onClick={() => onDelete(transaction)}
                className="inline-flex items-center gap-1.5 rounded-xl border border-red-200 bg-white px-3.5 py-2 text-xs font-semibold text-red-600 hover:bg-red-50"
              >
                <Trash2 className="h-3.5 w-3.5" />
                <span>Hapus</span>
              </button>
              <Link
                href={`/transactions/${transaction.id}`}
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#0f3d3e] px-4 py-2 text-xs font-semibold text-white hover:bg-[#0a2c2d]"
              >
                <span>Edit Lengkap</span>
                <ExternalLink className="h-3.5 w-3.5" />
              </Link>
            </div>
          </motion.aside>
        </div>
      )}
    </AnimatePresence>
  );
}
