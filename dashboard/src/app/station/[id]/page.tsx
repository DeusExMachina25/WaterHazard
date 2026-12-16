import { notFound } from "next/navigation";
import { SponsorStationView } from "@/components/SponsorStationView";
import { loadStationById } from "@/lib/data";

export const dynamic = "force-dynamic";

export default async function StationPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const { mode, bundle, allIds } = await loadStationById(id);
  if (!bundle) notFound();
  return <SponsorStationView bundle={bundle} allIds={allIds} mode={mode} />;
}
