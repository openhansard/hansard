import { apiGet } from '@/api/client'
import { LIST_CACHE_TIME_MILLISECONDS } from '@/constants/constants'
import { buildQueryString } from '@/lib/utils'
import { useQuery } from '@tanstack/react-query'

export interface GetAllSittingsRequest {
  parliament_number?: number
  assembly_election_year?: number
}

export interface SittingChamberTitleData {
  report_slug: string
  title: string
}

export interface SittingData {
  sitting_date: string
  parliament_number: number
  legislative_assembly_election_year: number | null
  volume_number: number
  sitting_number: number | null
  session_number: number | null
  report_count: number
  written_answer_count: number
  written_statement_count: number
  chamber_titles: SittingChamberTitleData[]
}

export interface GetAllSittingsResponse {
  sittings: SittingData[]
}

async function getAllSittingsResponse(
  request: GetAllSittingsRequest
): Promise<GetAllSittingsResponse> {
  return apiGet<GetAllSittingsResponse>(
    `/sittings${buildQueryString({
      parliament_number: request.parliament_number,
      assembly_election_year: request.assembly_election_year,
    })}`
  )
}

export function useGetAllSittings(request: GetAllSittingsRequest | undefined) {
  return useQuery({
    queryKey: [
      'sittings',
      'list',
      request?.parliament_number,
      request?.assembly_election_year,
    ],
    queryFn: () => getAllSittingsResponse(request!),
    enabled: !!request,
    staleTime: LIST_CACHE_TIME_MILLISECONDS,
    gcTime: LIST_CACHE_TIME_MILLISECONDS,
  })
}
