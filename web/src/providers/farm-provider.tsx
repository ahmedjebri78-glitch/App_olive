"use client";

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { useQuery, type UseQueryResult } from "@tanstack/react-query";
import { DEFAULT_FARM_ID } from "@/lib/api/config";
import { farmsApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import type { Farm } from "@/lib/api/types";

const FARM_KEY = "oliveshield.farm";

interface FarmContextValue {
  farmId: string;
  farm: Farm | undefined;
  farmsQuery: UseQueryResult<Farm[]>;
  setFarmId: (id: string) => void;
}

const FarmContext = createContext<FarmContextValue | null>(null);

export function FarmProvider({ children }: { children: React.ReactNode }) {
  const farmsQuery = useQuery({ queryKey: qk.farms, queryFn: farmsApi.list, staleTime: 5 * 60_000 });
  const [stored, setStored] = useState<string | null>(null);

  useEffect(() => setStored(window.localStorage.getItem(FARM_KEY)), []);

  const farms = farmsQuery.data;
  const farmId =
    stored && (!farms || farms.some((f) => f.farm_id === stored))
      ? stored
      : (farms?.[0]?.farm_id ?? DEFAULT_FARM_ID);

  const setFarmId = useCallback((id: string) => {
    window.localStorage.setItem(FARM_KEY, id);
    setStored(id);
  }, []);

  return (
    <FarmContext.Provider
      value={{ farmId, farm: farms?.find((f) => f.farm_id === farmId), farmsQuery, setFarmId }}
    >
      {children}
    </FarmContext.Provider>
  );
}

export function useFarm() {
  const ctx = useContext(FarmContext);
  if (!ctx) throw new Error("useFarm must be used inside <FarmProvider>");
  return ctx;
}
