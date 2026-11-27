import DashboardApp from "@/components/DashboardApp";
import type { DashboardPayload } from "@/types/dashboard";

export const dynamic = "force-dynamic";

async function getInitialDashboard(): Promise<DashboardPayload> {
  const apiBase = process.env.INTERNAL_API_URL || "http://127.0.0.1:8000";
  const res = await fetch(`${apiBase}/api/dashboard`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`Failed to load dashboard data (${res.status})`);
  }
  return res.json();
}

export default async function HomePage() {
  const initialData = await getInitialDashboard();
  return <DashboardApp initialData={initialData} />;
}
