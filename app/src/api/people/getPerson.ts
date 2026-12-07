import { apiGet } from '@/api/client'
import type {
  PartyAffiliationData,
  PersonNameSpellingData,
} from '@/types/people/interfaces'
import { queryOptions, useQuery } from '@tanstack/react-query'

export interface GetPersonRequest {
  person_id: number
}

export interface PersonMembershipData {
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
  present_count: number
  absent_count: number
  address_count: number
}

export interface ParliamentCountData {
  parliament_number: number
  legislative_assembly_election_year: number | null
  speech_count: number
  questions_asked_count: number
  present_count: number
  absent_count: number
}

export interface GetPersonResponse {
  person_id: number
  person_slug: string
  canonical_name: string
  name_variants: string[]
  name_spellings: PersonNameSpellingData[]
  memberships: PersonMembershipData[]
  parliament_counts: ParliamentCountData[]
}

async function getPersonResponse(
  request: GetPersonRequest
): Promise<GetPersonResponse> {
  return apiGet<GetPersonResponse>(`/people/${request.person_id}`)
}

export function getPersonQueryOptions(request: GetPersonRequest) {
  return queryOptions({
    queryKey: ['people', request.person_id],
    queryFn: () => getPersonResponse(request),
    enabled: !!request.person_id,
  })
}

export function useGetPerson(request: GetPersonRequest) {
  return useQuery(getPersonQueryOptions(request))
}
