import type {
  BudgetDebateData,
  BudgetHeadSectionData,
} from '@/api/budgets/getBudget'
import { apiGet } from '@/api/client'
import type { PersonPrintedRangesMembershipData } from '@/api/people/getPersonPrintedRanges'
import type { MinistrySeeAlsoDirection } from '@/constants/offices/enums'
import { useQuery } from '@tanstack/react-query'

export interface MinistryRenameData {
  name: string
  effective_date_printed: string
  source_title: string
  source_url: string
}

export interface MinistryPrintedNameData {
  name: string
  first_sitting_date: string
  last_sitting_date: string
  renamed_to: MinistryRenameData | null
}

export interface MinistrySeeAlsoData {
  direction: MinistrySeeAlsoDirection
  slug: string
  name: string
  effective_date_printed: string
  source_url: string
}

export interface MinistryPageHolderData {
  person_id: number
  person_slug: string
  name: string
  memberships: PersonPrintedRangesMembershipData[]
}

export interface MinistryBudgetHeadData {
  financial_year: number
  head_code: string | null
  body_printed: string | null
  side: BudgetHeadSectionData['side']
  joined_ministry_name: string | null
  debates: BudgetDebateData[]
}

export interface GetMinistryResponse {
  slug: string
  name: string
  is_former: boolean
  names: MinistryPrintedNameData[]
  see_also: MinistrySeeAlsoData[]
  holders: MinistryPageHolderData[]
  is_ministry_with_questions: boolean
  budget_heads: MinistryBudgetHeadData[]
}

export interface GetMinistryRequest {
  ministrySlug: string
}

async function getMinistryResponse(
  request: GetMinistryRequest
): Promise<GetMinistryResponse> {
  return apiGet<GetMinistryResponse>(
    `/offices/ministries/${encodeURIComponent(request.ministrySlug)}`
  )
}

export function useGetMinistry(request: GetMinistryRequest | undefined) {
  return useQuery({
    queryKey: ['offices', 'ministries', request?.ministrySlug],
    queryFn: () => getMinistryResponse(request!),
    enabled: !!request,
  })
}
