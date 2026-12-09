import { apiGet } from '@/api/client'
import type { AttendanceOfficeData } from '@/api/sittings/getSitting'
import { LIST_CACHE_TIME_MILLISECONDS } from '@/constants/constants'
import { useQuery } from '@tanstack/react-query'

export interface OpeningSittingMemberData {
  name: string
  constituency: string
  person_id: number | null
  person_slug: string
  person_name: string
  // The party on the opening day, empty for a member with no membership of the House, such as a Speaker chosen from outside it
  party: string
  offices: AttendanceOfficeData[]
  oath_place: string | null
}

export interface OpeningSittingNominatedMemberData {
  person_id: number
  person_slug: string
  person_name: string
  first_sitting_date: string
}

export interface OpeningSittingData {
  sitting_date: string
  parliament_number: number
  legislative_assembly_election_year: number | null
  // The opening list, then any member the next sitting's list adds
  members: OpeningSittingMemberData[]
  // Every Nominated Member of the Parliament, with the day each first sat
  nominated_members: OpeningSittingNominatedMemberData[]
}

export interface GetAllOpeningSittingsResponse {
  opening_sittings: OpeningSittingData[]
}

async function getAllOpeningSittingsResponse(): Promise<GetAllOpeningSittingsResponse> {
  return apiGet<GetAllOpeningSittingsResponse>('/sittings/openings')
}

export function useGetAllOpeningSittings() {
  return useQuery({
    queryKey: ['sittings', 'openings'],
    queryFn: getAllOpeningSittingsResponse,
    staleTime: LIST_CACHE_TIME_MILLISECONDS,
    gcTime: LIST_CACHE_TIME_MILLISECONDS,
  })
}
