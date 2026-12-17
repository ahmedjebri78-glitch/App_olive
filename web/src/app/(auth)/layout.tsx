import { getTranslations } from "next-intl/server";
import { OliveBranchArt } from "@/components/brand/olive-branch-art";
import { OliveMark } from "@/components/brand/olive-mark";
import { LanguageSwitcher } from "@/components/common/language-switcher";
import { Logo } from "@/components/layout/logo";

export default async function AuthLayout({ children }: { children: React.ReactNode }) {
  const t = await getTranslations("auth");
  return (
    <div className="grid min-h-dvh lg:grid-cols-[1.1fr_1fr]">
      <section className="hero-surface relative hidden flex-col justify-between overflow-hidden p-12 text-white lg:flex">
        <OliveBranchArt className="absolute -bottom-10 -end-10 h-[30rem] w-[38rem] text-[#C7DA74] opacity-70 rtl:-scale-x-100" />
        <div className="relative flex items-center gap-3">
          <OliveMark className="size-12" />
          <div>
            <p className="text-xl font-extrabold">
              Sen<span className="text-[#C7DA74]">ya</span>
            </p>
            <p className="text-xs uppercase tracking-[0.2em] text-white/55">Smart olive farming</p>
          </div>
        </div>
        <div className="relative max-w-md space-y-5">
          <h2 className="text-5xl font-extrabold leading-[1.1]">{t("heroTitle")}</h2>
          <p className="text-lg text-white/75">{t("heroText")}</p>
          <div className="flex flex-wrap gap-2 text-sm">
            {["🫒 YOLO", "🎙️ Derja", "🛰️ Drone", "🌦️ Météo"].map((x) => (
              <span key={x} className="rounded-full border border-white/20 bg-white/10 px-3 py-1 backdrop-blur">
                {x}
              </span>
            ))}
          </div>
        </div>
        <p className="relative text-sm text-white/50">© Senya</p>
      </section>
      <section className="flex flex-col p-6 sm:p-10">
        <div className="flex items-center justify-between">
          <Logo className="lg:invisible" />
          <LanguageSwitcher />
        </div>
        <div className="flex flex-1 items-center justify-center py-10">
          <div className="w-full max-w-sm rounded-3xl border border-border/60 bg-card/90 p-7 shadow-card backdrop-blur">{children}</div>
        </div>
      </section>
    </div>
  );
}
