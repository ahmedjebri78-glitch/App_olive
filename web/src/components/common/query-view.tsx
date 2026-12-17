"use client";

import type { UseQueryResult } from "@tanstack/react-query";
import { ErrorState } from "./error-state";

/** Renders skeleton → error (with retry) → content for a TanStack query. */
export function QueryView<T>({
  query,
  skeleton,
  children,
  compactError,
}: {
  query: UseQueryResult<T>;
  skeleton: React.ReactNode;
  children: (data: T) => React.ReactNode;
  compactError?: boolean;
}) {
  if (query.isPending) return <>{skeleton}</>;
  if (query.isError) return <ErrorState error={query.error} onRetry={() => query.refetch()} compact={compactError} />;
  return <>{children(query.data)}</>;
}
