import { apiGet } from '@/api/client'
import type { GetAllSittingsResponse } from '@/api/sittings/getAllSittings'
import { buildQueryString } from '@/lib/utils'
import { useInfiniteQuery } from '@tanstack/react-query'

export interface GetAllSittingsByYearRequest {
  year: number
  newest_year: number
  oldest_year: number
}

async function getAllSittingsByYearResponse(
  year: number
): Promise<GetAllSittingsResponse> {
  return apiGet<GetAllSittingsResponse>(
    `/sittings${buildQueryString({ year })}`
  )
}

export function useGetAllSittingsByYear(
  request: GetAllSittingsByYearRequest | undefined
) {
  return useInfiniteQuery({
    queryKey: ['sittings', 'years', request?.year],
    queryFn: ({ pageParam }) => getAllSittingsByYearResponse(pageParam),
    initialPageParam: request?.year ?? 0,
    getPreviousPageParam: (_firstPage, _pages, firstYear) =>
      request !== undefined && firstYear < request.newest_year
        ? firstYear + 1
        : undefined,
    getNextPageParam: (_lastPage, _pages, lastYear) =>
      request !== undefined && lastYear > request.oldest_year
        ? lastYear - 1
        : undefined,
    enabled: !!request,
  })
}
