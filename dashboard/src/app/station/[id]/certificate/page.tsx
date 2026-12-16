import { notFound } from "next/navigation";
import { CertificateView } from "@/components/CertificateView";
import { loadStationById } from "@/lib/data";

export const dynamic = "force-dynamic";

export default async function CertificatePage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const { mode, bundle } = await loadStationById(id);
  if (!bundle) notFound();
  return <CertificateView bundle={bundle} mode={mode} />;
}
