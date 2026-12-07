import { apiGet } from '@/api/client'
import { LIST_CACHE_TIME_MILLISECONDS } from '@/constants/constants'
import { buildQueryString } from '@/lib/utils'
import type {
  PartyAffiliationData,
  PersonNameSpellingData,
} from '@/types/people/interfaces'
import { useQuery } from '@tanstack/react-query'

export interface GetAllPersonsRequest {
  parliament_number?: number
  party?: string
  constituency?: string
}

export interface MembershipData {
  parliament_number: number
  legislative_assembly_election_year: number | null
  party: string
  party_affiliations: PartyAffiliationData[]
  is_legislative_assembly: boolean
  is_member: boolean
  is_sitting: boolean
  constituencies: string[]
  first_sitting_date: string | null
  last_sitting_date: string | null
}

export interface PersonData {
  person_id: number
  person_slug: string
  canonical_name: string
  name_variants: string[]
  name_spellings: PersonNameSpellingData[]
  memberships: MembershipData[]
}

export interface GetAllPersonsResponse {
  persons: PersonData[]
}

async function getAllPersonsResponse(
  request: GetAllPersonsRequest
): Promise<GetAllPersonsResponse> {
  return apiGet<GetAllPersonsResponse>(
    `/people${buildQueryString({
      parliament_number: request.parliament_number,
      party: request.party,
      constituency: request.constituency,
    })}`
  )
}

export function useGetAllPersons(request: GetAllPersonsRequest | undefined) {
  return useQuery({
    queryKey: [
      'people',
      'list',
      request?.parliament_number,
      request?.party,
      request?.constituency,
    ],
    queryFn: () => getAllPersonsResponse(request!),
    enabled: !!request,
    staleTime: LIST_CACHE_TIME_MILLISECONDS,
    gcTime: LIST_CACHE_TIME_MILLISECONDS,
  })
}
