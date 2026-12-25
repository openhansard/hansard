import type { GetBudgetHeadResponse } from '@/api/budgets/getBudgetHead'
import { apiGet } from '@/api/client'
import { useQuery } from '@tanstack/react-query'

export interface GetBudgetHeadRequest {
  financialYear: number
  headCode: string
}

async function getBudgetHeadResponse(
  request: GetBudgetHeadRequest
): Promise<GetBudgetHeadResponse> {
  return apiGet<GetBudgetHeadResponse>(
    `/budgets/${request.financialYear}/heads/${request.headCode}`
  )
}

export function useGetBudgetHead(request: GetBudgetHeadRequest) {
  return useQuery({
    queryKey: ['budgets', request.financialYear, 'heads', request.headCode],
    queryFn: () => getBudgetHeadResponse(request),
  })
}
