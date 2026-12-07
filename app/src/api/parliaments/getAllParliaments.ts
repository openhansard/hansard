import { apiGet } from '@/api/client'
import { LIST_CACHE_TIME_MILLISECONDS } from '@/constants/constants'
import { queryOptions, useQuery } from '@tanstack/react-query'

export interface ParliamentData {
  parliament_number: number
  sitting_count: number
  report_count: number
  text_report_count: number
  first_sitting_date: string
  last_sitting_date: string
}

export interface LegislativeAssemblyData {
  election_year: number
  polling_day: string
  first_sitting_date: string
  last_sitting_date: string
  sitting_count: number
  report_count: number
  text_report_count: number
}

export interface GetAllParliamentsResponse {
  parliaments: ParliamentData[]
  legislative_assemblies: LegislativeAssemblyData[]
}

async function getAllParliamentsResponse(): Promise<GetAllParliamentsResponse> {
  return apiGet<GetAllParliamentsResponse>('/parliaments')
}

export function getAllParliamentsQueryOptions() {
  return queryOptions({
    queryKey: ['parliaments'],
    queryFn: getAllParliamentsResponse,
    staleTime: LIST_CACHE_TIME_MILLISECONDS,
    gcTime: LIST_CACHE_TIME_MILLISECONDS,
  })
}

export function useGetAllParliaments() {
  return useQuery(getAllParliamentsQueryOptions())
}
