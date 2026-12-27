"use client";

import { useEffect, useState } from "react";
import BenchmarkDashboardView, {
  type PublicOverviewData,
} from "@/components/BenchmarkDashboardView";
import { BenchmarkSkeleton } from "@/components/MotionPrimitives";
import { API_URL } from "@/services/api";

export default function CSRPage() {
  const [data, setData] = useState<PublicOverviewData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    async function load() {
      try {
        const res = await fetch(`${API_URL}/api/dashboard/public-overview`);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const json = (await res.json()) as PublicOverviewData;
        if (active) setData(json);
      } catch (err) {
        if (active) {
          setError(err instanceof Error ? err.message : "Gagal memuat data CSR.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    load();
    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return <BenchmarkSkeleton />;
  }

  if (error || !data) {
    return (
      <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-sm text-red-700" role="alert">
        Gagal mengambil data CSR dari backend API: {error || "Data kosong"}
      </div>
    );
  }

  return <BenchmarkDashboardView mode="CSR" data={data} />;
}
