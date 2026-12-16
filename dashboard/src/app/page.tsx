import { OperatorDashboard } from "@/components/OperatorDashboard";
import { loadFleetData } from "@/lib/data";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const fleet = await loadFleetData();
  return (
    <OperatorDashboard
      initialBundles={fleet.bundles}
      mode={fleet.mode}
      referenceNowIso={fleet.referenceNowIso}
    />
  );
}
