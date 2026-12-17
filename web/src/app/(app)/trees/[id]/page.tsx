import { TreeView } from "@/features/tree/tree-view";

export default async function TreePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <TreeView id={decodeURIComponent(id)} />;
}
