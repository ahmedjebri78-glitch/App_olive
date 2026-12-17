"use client";

import Link from "next/link";
import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { Loader2, Sparkles } from "lucide-react";
import { useTranslations } from "next-intl";
import { useErrorMessage } from "@/components/common/error-state";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi } from "@/lib/api/endpoints";
import { FormError } from "./form-error";
import { useAuthSuccess } from "./use-auth-success";

export function LoginForm() {
  const t = useTranslations("auth");
  const errorMessage = useErrorMessage();
  const onSuccess = useAuthSuccess();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const login = useMutation({ mutationFn: () => authApi.login(email.trim(), password), onSuccess });
  const demo = useMutation({ mutationFn: authApi.demoLogin, onSuccess });
  const busy = login.isPending || demo.isPending;
  const error = login.error ?? demo.error;

  return (
    <div className="space-y-6">
      <div className="space-y-1">
        <h1 className="text-2xl font-bold">{t("loginTitle")}</h1>
        <p className="text-sm text-muted-foreground">{t("loginSubtitle")}</p>
      </div>

      <form
        className="space-y-4"
        onSubmit={(e) => {
          e.preventDefault();
          demo.reset();
          login.mutate();
        }}
      >
        <div className="space-y-2">
          <Label htmlFor="email">{t("email")}</Label>
          <Input id="email" type="email" autoComplete="email" required value={email} onChange={(e) => setEmail(e.target.value)} dir="ltr" />
        </div>
        <div className="space-y-2">
          <Label htmlFor="password">{t("password")}</Label>
          <Input id="password" type="password" autoComplete="current-password" required value={password} onChange={(e) => setPassword(e.target.value)} dir="ltr" />
        </div>
        {error && <FormError message={errorMessage(error)} />}
        <Button type="submit" className="w-full" disabled={busy}>
          {login.isPending && <Loader2 className="animate-spin" />}
          {login.isPending ? t("loggingIn") : t("login")}
        </Button>
      </form>

      <div className="flex items-center gap-3 text-xs text-muted-foreground">
        <span className="h-px flex-1 bg-border" /> {t("or")} <span className="h-px flex-1 bg-border" />
      </div>

      <Button
        variant="soft"
        className="w-full"
        disabled={busy}
        onClick={() => {
          login.reset();
          demo.mutate();
        }}
      >
        {demo.isPending ? <Loader2 className="animate-spin" /> : <Sparkles />} {t("demo")}
      </Button>

      <p className="text-center text-sm text-muted-foreground">
        {t("noAccount")}{" "}
        <Link href="/register" className="font-medium text-primary hover:underline">
          {t("toRegister")}
        </Link>
      </p>
    </div>
  );
}
