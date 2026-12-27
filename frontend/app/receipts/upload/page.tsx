"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { CheckCircle2, FileImage, Loader2, ScanLine, UploadCloud, X } from "lucide-react";
import { api } from "@/services/api";
import { BentoSurface } from "@/components/MotionPrimitives";
import { useToast } from "@/components/ToastProvider";

const OCR_STEPS = [
  "Mengunggah & memvalidasi foto struk",
  "Preprocessing OpenCV (crop & kontras)",
  "Membaca teks OCR & mengekstrak biaya",
  "Evaluasi kelengkapan hasil (AI Evaluator)",
];

export default function UploadReceiptPage() {
  const router = useRouter();
  const { showToast } = useToast();
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [stepIdx, setStepIdx] = useState(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!file) {
      setPreviewUrl(null);
      return;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  useEffect(() => {
    if (!loading) {
      setStepIdx(0);
      return;
    }
    const timer = setInterval(() => {
      setStepIdx((prev) => Math.min(prev + 1, OCR_STEPS.length - 1));
    }, 900);
    return () => clearInterval(timer);
  }, [loading]);

  function handleSelectFile(selected: File | null) {
    setError(null);
    setFile(selected);
  }

  function handleDrop(e: React.DragEvent) {
    e.preventDefault();
    setDragActive(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) handleSelectFile(dropped);
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!file) {
      setError("Pilih foto struk (.jpg, .jpeg, .png, .webp) terlebih dahulu.");
      return;
    }
    setError(null);
    setLoading(true);
    try {
      const res = await api.uploadReceipt(file);
      showToast("Struk berhasil dipindai. Silakan periksa hasil ekstraksi.", "success");
      router.push(`/receipts/${res.receipt_id}/review`);
    } catch (err) {
      const msg = err instanceof Error ? err.message : "Gagal mengunggah struk.";
      setError(msg);
      showToast(msg, "error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-5">
      <div>
        <span className="inline-flex items-center gap-1.5 rounded-full bg-[#eef5f3] px-3 py-1 text-xs font-semibold text-[#0f3d3e]">
          <ScanLine className="h-3.5 w-3.5 text-[#0d7c66]" />
          Alur Scan Struk Otomatis
        </span>
        <h1 className="mt-2 text-2xl font-bold tracking-tight text-[#0f3d3e] sm:text-3xl">
          Upload & Pindai Foto Struk
        </h1>
        <p className="text-xs text-slate-500 sm:text-sm">
          Seret atau pilih foto struk belanja Anda, periksa pratinjau, lalu proses ekstraksi otomatis.
        </p>
      </div>

      <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-12">
        <BentoSurface className="lg:col-span-7">
          {error && (
            <div
              className="mb-4 rounded-xl border border-red-200 bg-red-50 p-3 text-xs font-medium text-red-700"
              role="alert"
            >
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <label
              onDragOver={(e) => {
                e.preventDefault();
                setDragActive(true);
              }}
              onDragLeave={() => setDragActive(false)}
              onDrop={handleDrop}
              className={`group flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-8 text-center transition ${
                dragActive
                  ? "border-[#0d7c66] bg-[#eef5f3]"
                  : "border-slate-300 bg-slate-50/70 hover:border-[#0d7c66] hover:bg-[#eef5f3]/50"
              }`}
            >
              <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-white text-[#0d7c66] shadow-xs border border-slate-200">
                <UploadCloud className="h-6 w-6" />
              </div>
              <span className="text-sm font-bold text-[#0f3d3e]">
                Seret foto struk ke sini atau klik untuk memilih
              </span>
              <span className="mt-1 text-xs text-slate-500">
                Format JPG, JPEG, PNG, WEBP (maks. 5 MB)
              </span>
              <input
                type="file"
                accept=".jpg,.jpeg,.png,.webp,image/jpeg,image/png,image/webp"
                onChange={(e) => handleSelectFile(e.target.files?.[0] || null)}
                className="sr-only"
              />
            </label>

            {file && (
              <div className="flex items-center justify-between rounded-xl border border-emerald-200 bg-[#eef5f3] px-3.5 py-2.5 text-xs">
                <div className="flex items-center gap-2 text-[#0f3d3e] min-w-0">
                  <FileImage className="h-4 w-4 shrink-0 text-[#0d7c66]" />
                  <span className="truncate font-semibold">{file.name}</span>
                  <span className="font-mono-num shrink-0 text-slate-500">
                    ({Math.round(file.size / 1024)} KB)
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => handleSelectFile(null)}
                  className="rounded-lg p-1 text-slate-500 hover:bg-white hover:text-red-600"
                  aria-label="Hapus file terpilih"
                >
                  <X className="h-4 w-4" />
                </button>
              </div>
            )}

            {loading && (
              <div className="space-y-2 rounded-xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-xs font-bold text-[#0f3d3e]">Tahapan Pemrosesan OCR</p>
                {OCR_STEPS.map((label, idx) => {
                  const done = idx < stepIdx;
                  const active = idx === stepIdx;
                  return (
                    <div key={label} className="flex items-center gap-2 text-xs">
                      {done ? (
                        <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                      ) : active ? (
                        <Loader2 className="h-4 w-4 animate-spin text-[#0d7c66]" />
                      ) : (
                        <span className="h-4 w-4 rounded-full border border-slate-300" />
                      )}
                      <span
                        className={
                          active
                            ? "font-semibold text-[#0f3d3e]"
                            : done
                            ? "text-emerald-700"
                            : "text-slate-400"
                        }
                      >
                        {label}
                      </span>
                    </div>
                  );
                })}
              </div>
            )}

            <div className="flex justify-end">
              <button
                type="submit"
                disabled={loading || !file}
                className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-[#0d7c66] px-6 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-[#0a6351] disabled:opacity-50 sm:w-auto"
              >
                {loading && <Loader2 className="h-4 w-4 animate-spin" />}
                <span>{loading ? "Memproses Struk..." : "Mulai Ekstraksi Struk"}</span>
              </button>
            </div>
          </form>
        </BentoSurface>

        {/* Preview Panel */}
        <BentoSurface className="lg:col-span-5">
          <h2 className="mb-3 text-sm font-bold text-[#0f3d3e]">Pratinjau Foto Struk</h2>
          {previewUrl ? (
            <div className="overflow-hidden rounded-xl border border-slate-200 bg-slate-100">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={previewUrl}
                alt="Pratinjau foto struk"
                className="max-h-[420px] w-full object-contain"
              />
            </div>
          ) : (
            <div className="flex h-64 flex-col items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50/70 p-6 text-center text-xs text-slate-500">
              <FileImage className="mb-2 h-8 w-8 text-slate-300" />
              <p className="font-medium text-slate-600">Belum ada foto dipilih</p>
              <p className="mt-1">
                Pastikan seluruh area struk (nama toko, daftar barang, pajak, dan total) terlihat
                jelas.
              </p>
            </div>
          )}
        </BentoSurface>
      </div>
    </div>
  );
}
