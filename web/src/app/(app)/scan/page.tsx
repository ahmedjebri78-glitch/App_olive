import { Suspense } from "react";
import { ScanForm } from "@/features/scan/scan-form";

export default function ScanPage() {
  return (
    <Suspense>
      <ScanForm />
    </Suspense>
  );
}
