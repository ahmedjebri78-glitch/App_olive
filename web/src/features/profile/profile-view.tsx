"use client";

import { useEffect, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Loader2, LogOut, UserRound } from "lucide-react";
import { useTranslations } from "next-intl";
import { toast } from "sonner";
import { ErrorState, useErrorMessage } from "@/components/common/error-state";
import { PageHeader } from "@/components/common/page-header";
import { CardSkeleton } from "@/components/common/skeletons";
import { useFormat } from "@/components/common/use-format";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { UserProfile } from "@/lib/api/types";
import { useAuth } from "@/providers/auth-provider";

export function ProfileView() {
  const t = useTranslations("profile");
  const { userQuery } = useAuth();

  return (
    <>
      <PageHeader title={t("title")} description={t("subtitle")} />
      {userQuery.isPending ? (
        <CardSkeleton lines={5} />
      ) : userQuery.isError ? (
        <ErrorState error={userQuery.error} onRetry={() => userQuery.refetch()} />
      ) : (
        <ProfileForm user={userQuery.data} />
      )}
    </>
  );
}

function ProfileForm({ user }: { user: UserProfile }) {
  const t = useTranslations("profile");
  const ta = useTranslations("auth");
  const tn = useTranslations("nav");
  const tc = useTranslations("common");
  const fmt = useFormat();
  const errorMessage = useErrorMessage();
  const { signOut } = useAuth();
  const qc = useQueryClient();
  const [form, setForm] = useState({ full_name: user.full_name, farm_name: user.farm_name, farm_location: user.farm_location });

  useEffect(() => {
    setForm({ full_name: user.full_name, farm_name: user.farm_name, farm_location: user.farm_location });
  }, [user]);

  const save = useMutation({
    mutationFn: () =>
      authApi.updateProfile({
        full_name: form.full_name.trim(),
        farm_name: form.farm_name.trim(),
        farm_location: form.farm_location.trim(),
      }),
    onSuccess: (u) => {
      qc.setQueryData(qk.me, u);
      toast.success(t("saved"));
    },
    onError: (e) => toast.error(errorMessage(e)),
  });

  const dirty =
    form.full_name !== user.full_name || form.farm_name !== user.farm_name || form.farm_location !== user.farm_location;

  const field = (key: keyof typeof form) => ({
    id: key,
    value: form[key],
    onChange: (e: React.ChangeEvent<HTMLInputElement>) => setForm((f) => ({ ...f, [key]: e.target.value })),
  });

  return (
    <div className="grid gap-4 lg:grid-cols-3">
      <Card>
        <CardContent className="flex flex-col items-center gap-3 pt-6 text-center">
          <span className="grid size-20 place-items-center rounded-full bg-leaf text-2xl font-bold text-primary">
            {user.full_name.trim().charAt(0).toUpperCase() || <UserRound />}
          </span>
          <div>
            <p className="text-lg font-semibold">{user.full_name}</p>
            <p className="text-sm text-muted-foreground" dir="ltr">{user.email}</p>
          </div>
          {user.is_demo_user && <Badge variant="demo">{t("demoAccount")}</Badge>}
          <p className="text-xs text-muted-foreground">{t("memberSince", { date: fmt.date(user.created_at) })}</p>
          <Button variant="outline" className="mt-2 w-full" onClick={signOut}>
            <LogOut className="rtl:rotate-180" /> {tn("logout")}
          </Button>
        </CardContent>
      </Card>

      <Card className="lg:col-span-2">
        <CardHeader />
        <CardContent>
          <form
            className="space-y-4"
            onSubmit={(e) => {
              e.preventDefault();
              save.mutate();
            }}
          >
            <div className="space-y-2">
              <Label htmlFor="full_name">{ta("fullName")}</Label>
              <Input {...field("full_name")} required minLength={2} maxLength={120} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="email">{ta("email")}</Label>
              <Input id="email" value={user.email} disabled dir="ltr" />
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="farm_name">{ta("farmName")}</Label>
                <Input {...field("farm_name")} maxLength={160} />
              </div>
              <div className="space-y-2">
                <Label htmlFor="farm_location">{ta("farmLocation")}</Label>
                <Input {...field("farm_location")} maxLength={160} />
              </div>
            </div>
            <div className="flex justify-end">
              <Button type="submit" disabled={!dirty || save.isPending}>
                {save.isPending && <Loader2 className="animate-spin" />}
                {save.isPending ? tc("saving") : tc("save")}
              </Button>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
