import Link from "next/link";
import { getTranslations } from "next-intl/server";
import { Button } from "@/components/ui/button";

export default async function NotFound() {
  const t = await getTranslations("notFound");
  return (
    <div className="grid min-h-dvh place-items-center p-6 text-center">
      <div className="space-y-3">
        <p className="text-5xl font-bold text-primary">404</p>
        <h1 className="text-xl font-semibold">{t("title")}</h1>
        <p className="text-muted-foreground">{t("text")}</p>
        <Button asChild>
          <Link href="/dashboard">{t("home")}</Link>
        </Button>
      </div>
    </div>
  );
}
