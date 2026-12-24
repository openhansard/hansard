import type { GetBudgetResponse } from '@/api/budgets/getBudget'
import { apiGet } from '@/api/client'
import { useQuery } from '@tanstack/react-query'

export interface GetBudgetRequest {
  financialYear: number
}

async function getBudgetResponse(
  request: GetBudgetRequest
): Promise<GetBudgetResponse> {
  return apiGet<GetBudgetResponse>(`/budgets/${request.financialYear}`)
}

export function useGetBudget(request: GetBudgetRequest | undefined) {
  return useQuery({
    queryKey: ['budgets', request?.financialYear],
    queryFn: () => getBudgetResponse(request!),
    enabled: !!request,
  })
}
