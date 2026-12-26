import { apiGet } from '@/api/client'
import type { AddedFormData } from '@/api/search/getSearchSpeeches'
import { SEARCH_STALE_TIME } from '@/constants/constants'
import { buildQueryString } from '@/lib/utils'
import { useQuery } from '@tanstack/react-query'

export interface GetSearchDivisionsRequest {
  q: string
}

export interface GetSearchDivisionsResponse {
  report_slugs: string[]
  added_forms: AddedFormData[]
}

async function getSearchDivisionsResponse(
  request: GetSearchDivisionsRequest
): Promise<GetSearchDivisionsResponse> {
  return apiGet<GetSearchDivisionsResponse>(
    `/search/divisions${buildQueryString({ q: request.q })}`
  )
}

export function useGetSearchDivisions(
  request: GetSearchDivisionsRequest | undefined
) {
  return useQuery({
    queryKey: ['search', 'divisions', request?.q],
    queryFn: () => getSearchDivisionsResponse(request!),
    staleTime: SEARCH_STALE_TIME,
    enabled: !!request,
  })
}
