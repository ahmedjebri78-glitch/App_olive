"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import type { AuthTokenResponse } from "@/lib/api/types";
import { useAuth } from "@/providers/auth-provider";

/** Stores the session and returns to the page the user wanted (only same-site paths). */
export function useAuthSuccess() {
  const { signIn } = useAuth();
  const router = useRouter();
  const params = useSearchParams();
  const t = useTranslations("auth");

  return (res: AuthTokenResponse) => {
    signIn(res);
    toast.success(t("welcome", { name: res.user.full_name }));
    const next = params.get("next");
    router.replace(next && next.startsWith("/") && !next.startsWith("//") ? next : "/dashboard");
  };
}
