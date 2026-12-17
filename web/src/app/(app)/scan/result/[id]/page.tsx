import { ResultView } from "@/features/scan/result-view";

export default async function ScanResultPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <ResultView id={decodeURIComponent(id)} />;
}
