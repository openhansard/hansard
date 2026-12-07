import { apiGet } from '@/api/client'
import type { PrintedRangeData } from '@/api/offices/getOffices'
import { queryOptions, useQuery } from '@tanstack/react-query'

export interface GetPersonPrintedRangesRequest {
  person_id: number
}

export interface PersonPrintedRangesMembershipData {
  membership_id: number
  parliament_number: number
  legislative_assembly_election_year: number | null
  is_continued_into_parliament_1: boolean
  ranges: PrintedRangeData[]
}

export interface GetPersonPrintedRangesResponse {
  person_id: number
  memberships: PersonPrintedRangesMembershipData[]
}

async function getPersonPrintedRangesResponse(
  request: GetPersonPrintedRangesRequest
): Promise<GetPersonPrintedRangesResponse> {
  return apiGet<GetPersonPrintedRangesResponse>(
    `/people/${request.person_id}/printed-ranges`
  )
}

export function getPersonPrintedRangesQueryOptions(
  request: GetPersonPrintedRangesRequest
) {
  return queryOptions({
    queryKey: ['people', request.person_id, 'printed-ranges'],
    queryFn: () => getPersonPrintedRangesResponse(request),
    enabled: !!request.person_id,
  })
}

export function useGetPersonPrintedRanges(
  request: GetPersonPrintedRangesRequest
) {
  return useQuery(getPersonPrintedRangesQueryOptions(request))
}
