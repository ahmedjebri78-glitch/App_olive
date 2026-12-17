"use client";

import { createContext, useCallback, useContext, useEffect, useState, useSyncExternalStore } from "react";
import { useQuery, useQueryClient, type UseQueryResult } from "@tanstack/react-query";
import { ApiError } from "@/lib/api/client";
import { authApi } from "@/lib/api/endpoints";
import { qk } from "@/lib/api/query-keys";
import { tokenStore } from "@/lib/api/token";
import type { AuthTokenResponse, UserProfile } from "@/lib/api/types";

interface AuthContextValue {
  token: string | null;
  /** True once the token has been read from localStorage on the client. */
  hydrated: boolean;
  user: UserProfile | undefined;
  userQuery: UseQueryResult<UserProfile>;
  signIn: (res: AuthTokenResponse) => void;
  signOut: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const token = useSyncExternalStore(tokenStore.subscribe, tokenStore.get, () => null);
  const [hydrated, setHydrated] = useState(false);
  const qc = useQueryClient();

  useEffect(() => setHydrated(true), []);

  const userQuery = useQuery({
    queryKey: qk.me,
    queryFn: authApi.me,
    enabled: !!token,
    staleTime: 5 * 60_000,
  });

  // An expired or invalid token: drop it so the guard sends the user back to login.
  useEffect(() => {
    if (userQuery.error instanceof ApiError && userQuery.error.status === 401) tokenStore.clear();
  }, [userQuery.error]);

  const signIn = useCallback(
    (res: AuthTokenResponse) => {
      tokenStore.set(res.access_token);
      qc.setQueryData(qk.me, res.user);
    },
    [qc],
  );

  const signOut = useCallback(() => {
    tokenStore.clear();
    qc.clear();
  }, [qc]);

  return (
    <AuthContext.Provider value={{ token, hydrated, user: userQuery.data, userQuery, signIn, signOut }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside <AuthProvider>");
  return ctx;
}
