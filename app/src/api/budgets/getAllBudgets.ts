import { apiGet } from '@/api/client'
import { LIST_CACHE_TIME_MILLISECONDS } from '@/constants/constants'
import { useQuery } from '@tanstack/react-query'

export type GetAllBudgetsRequest = Record<string, never>

export interface GetAllBudgetsResponse {
  financial_years: number[]
}

async function getAllBudgetsResponse(): Promise<GetAllBudgetsResponse> {
  return apiGet<GetAllBudgetsResponse>('/budgets')
}

export function useGetAllBudgets(request: GetAllBudgetsRequest | undefined) {
  return useQuery({
    queryKey: ['budgets', 'list'],
    queryFn: getAllBudgetsResponse,
    enabled: !!request,
    staleTime: LIST_CACHE_TIME_MILLISECONDS,
    gcTime: LIST_CACHE_TIME_MILLISECONDS,
  })
}
