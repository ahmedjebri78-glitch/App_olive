"use client";

import { useQuery } from "@tanstack/react-query";
import { useLocale } from "next-intl";
import { weatherApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import { useFarm } from "@/providers/farm-provider";

export function useWeather() {
  const { farmId } = useFarm();
  const lang = useLocale();
  return useQuery({
    queryKey: qk.weather(farmId, lang),
    queryFn: () => weatherApi.get(farmId, lang),
    staleTime: 5 * 60_000, // the server caches OpenWeatherMap for 10 min anyway
  });
}

export const owmIcon = (icon: string) => (icon ? `https://openweathermap.org/img/wn/${icon}@2x.png` : "");
