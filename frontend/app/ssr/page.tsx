import BenchmarkDashboardView, {
  type PublicOverviewData,
} from "@/components/BenchmarkDashboardView";
import { API_URL } from "@/services/api";

export const dynamic = "force-dynamic";

async function fetchServerOverview(): Promise<{ data: PublicOverviewData | null; error: string | null }> {
  const ssrApiUrl = process.env.INTERNAL_API_URL || API_URL;
  try {
    const res = await fetch(`${ssrApiUrl}/api/dashboard/public-overview`, {
      cache: "no-store",
      signal: AbortSignal.timeout(5000),
    });
    if (!res.ok) {
      return { data: null, error: `HTTP ${res.status}` };
    }
    const data = (await res.json()) as PublicOverviewData;
    return { data, error: null };
  } catch (err) {
    return {
      data: null,
      error: err instanceof Error ? err.message : "Gagal terhubung ke backend API",
    };
  }
}

export default async function SSRPage() {
  const { data, error } = await fetchServerOverview();

  if (error || !data) {
    return (
      <div className="rounded-xl border border-amber-200 bg-amber-50 p-6 text-sm text-amber-800">
        SSR tidak dapat mengambil data dari backend saat ini ({error}). Pastikan FastAPI berjalan di{" "}
        <code>{API_URL}</code>.
      </div>
    );
  }

  return <BenchmarkDashboardView mode="SSR" data={data} />;
}
