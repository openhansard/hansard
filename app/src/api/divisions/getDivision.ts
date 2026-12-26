import { apiGet } from '@/api/client'
import type { DivisionQuestionData } from '@/api/divisions/getAllDivisions'
import type {
  DivisionCountSource,
  DivisionListStatus,
  DivisionVoteChoice,
  DivisionVoteListSource,
  MinutesDivisionPairing,
} from '@/constants/divisions/enums'
import type { ReportType } from '@/constants/reports/enums'
import { useQuery } from '@tanstack/react-query'

export interface DivisionVoteData {
  printed_name: string
  vote_choice: DivisionVoteChoice
  list_source: DivisionVoteListSource
  membership_id: number | null
  person_id: number | null
  person_slug: string | null
  person_name: string | null
  constituency: string
  party: string | null
  is_party_uncertain: boolean
}

export interface DivisionPartyCountData {
  list_source: DivisionVoteListSource
  vote_choice: DivisionVoteChoice
  party: string | null
  member_count: number
  uncertain_member_count: number
}

export interface DivisionMinutesData {
  sitting_date: string
  printed_counts: string
  printed_label: string | null
  file_url: string | null
  pairing: MinutesDivisionPairing
  list_status: DivisionListStatus
  printed_list: string | null
}

export interface GetDivisionRequest {
  report_slug: string
  division_number: number
}

export interface GetDivisionResponse {
  id: number
  sitting_date: string
  parliament_number: number
  report_slug: string | null
  report_title: string | null
  report_type: ReportType | null
  division_number: number | null
  speech_ordinal: number | null
  count_source: DivisionCountSource
  printed_counts: string
  ayes: number | null
  noes: number | null
  abstentions: number | null
  absent: number | null
  paired: number | null
  list_status: DivisionListStatus
  question: DivisionQuestionData | null
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without these fields
  label?: string
  is_names_listed?: boolean
  is_same_votes_as_second_reading?: boolean
  printed_list: string | null
  votes: DivisionVoteData[]
  party_counts: DivisionPartyCountData[]
  minutes: DivisionMinutesData | null
}

async function getDivisionResponse(
  request: GetDivisionRequest
): Promise<GetDivisionResponse> {
  return apiGet<GetDivisionResponse>(
    `/divisions/${encodeURIComponent(request.report_slug)}/${request.division_number}`
  )
}

export function useGetDivision(
  request: GetDivisionRequest,
  isFetchEnabled: boolean
) {
  return useQuery({
    queryKey: [
      'divisions',
      'item',
      request.report_slug,
      request.division_number,
    ],
    queryFn: () => getDivisionResponse(request),
    enabled: isFetchEnabled,
  })
}
