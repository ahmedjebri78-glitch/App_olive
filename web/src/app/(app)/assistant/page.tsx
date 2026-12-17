import { Suspense } from "react";
import { AssistantView } from "@/features/assistant/assistant-view";

export default function AssistantPage() {
  return (
    <Suspense>
      <AssistantView />
    </Suspense>
  );
}
