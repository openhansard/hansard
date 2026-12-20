import { apiGet } from '@/api/client'
import { LIST_CACHE_TIME_MILLISECONDS } from '@/constants/constants'
import { useQuery } from '@tanstack/react-query'

export interface ActSummaryData {
  sso_code: string
  title: string
  repeal_status: string | null
}

export interface GetAllActsResponse {
  acts: ActSummaryData[]
}

export type GetAllActsRequest = Record<string, never>

async function getAllActsResponse(): Promise<GetAllActsResponse> {
  return apiGet<GetAllActsResponse>('/acts')
}

export function useGetAllActs(request: GetAllActsRequest | undefined) {
  return useQuery({
    queryKey: ['acts', 'list'],
    queryFn: getAllActsResponse,
    enabled: !!request,
    gcTime: LIST_CACHE_TIME_MILLISECONDS,
  })
}
