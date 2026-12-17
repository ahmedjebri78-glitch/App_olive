"use client";

import Link from "next/link";
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Loader2 } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { useErrorMessage } from "@/components/common/error-state";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi } from "@/lib/api/endpoints";
import type { Language, RegisterRequest } from "@/lib/api/types";
import { FormError } from "./form-error";
import { useAuthSuccess } from "./use-auth-success";

export function RegisterForm() {
  const t = useTranslations("auth");
  const locale = useLocale() as Language;
  const errorMessage = useErrorMessage();
  const onSuccess = useAuthSuccess();
  const [form, setForm] = useState({ full_name: "", email: "", password: "", farm_name: "", farm_location: "" });

  const register = useMutation({
    mutationFn: () => {
      const payload: RegisterRequest = {
        full_name: form.full_name.trim(),
        email: form.email.trim(),
        password: form.password,
        preferred_language: locale,
      };
      // Let the backend apply its own defaults for omitted farm fields.
      if (form.farm_name.trim()) payload.farm_name = form.farm_name.trim();
      if (form.farm_location.trim()) payload.farm_location = form.farm_location.trim();
      return authApi.register(payload);
    },
    onSuccess,
  });

  const field = (key: keyof typeof form) => ({
    id: key,
    value: form[key],
    onChange: (e: React.ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, [key]: e.target.value })),
  });

  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <h1 className="text-2xl font-bold">{t("registerTitle")}</h1>
        <p className="text-sm text-muted-foreground">{t("registerSubtitle")}</p>
      </div>

      <form
        className="space-y-4"
        onSubmit={(e) => {
          e.preventDefault();
          register.mutate();
        }}
      >
        <div className="space-y-2">
          <Label htmlFor="full_name">{t("fullName")}</Label>
          <Input {...field("full_name")} autoComplete="name" required minLength={2} maxLength={120} />
        </div>
        <div className="space-y-2">
          <Label htmlFor="email">{t("email")}</Label>
          <Input {...field("email")} type="email" autoComplete="email" required dir="ltr" />
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">{t("password")}</Label>
          <Input {...field("password")} type="password" autoComplete="new-password" required minLength={6} maxLength={128} dir="ltr" />
          <p className="text-xs text-muted-foreground">{t("passwordHint")}</p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="farm_name">{t("farmName")}</Label>
            <Input {...field("farm_name")} maxLength={160} />
          </div>
          <div className="space-y-2">
            <Label htmlFor="farm_location">{t("farmLocation")}</Label>
            <Input {...field("farm_location")} maxLength={160} />
          </div>
        </div>
        {register.error && <FormError message={errorMessage(register.error)} />}
        <Button type="submit" className="w-full" disabled={register.isPending}>
          {register.isPending && <Loader2 className="animate-spin" />}
          {register.isPending ? t("registering") : t("register")}
        </Button>
      </form>

      <p className="text-center text-sm text-muted-foreground">
        {t("haveAccount")}{" "}
        <Link href="/login" className="font-medium text-primary hover:underline">
          {t("toLogin")}
        </Link>
      </p>
    </div>
  );
}
