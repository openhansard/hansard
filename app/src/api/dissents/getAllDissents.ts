import { apiGet } from '@/api/client'
import type {
  DissentDecision,
  RecordedDissentChoice,
} from '@/constants/divisions/enums'
import { useQuery } from '@tanstack/react-query'

export interface DissentMemberData {
  printed_name: string
  choice: RecordedDissentChoice
  person_id: number | null
  person_slug: string | null
  person_name: string | null
  constituency: string
  party: string | null
}

export interface DissentMinutesData {
  sitting_date: string
  file_url: string | null
}

export interface DissentData {
  id: number
  sitting_date: string
  parliament_number: number
  report_slug: string | null
  report_title: string | null
  speech_ordinal: number | null
  label: string
  question_count: number
  decision: DissentDecision | null
  dissent_count: number
  abstention_count: number
  members: DissentMemberData[]
  minutes: DissentMinutesData | null
}

export interface GetAllDissentsResponse {
  dissents: DissentData[]
  total_count: number
}

async function getAllDissents(): Promise<GetAllDissentsResponse> {
  return apiGet<GetAllDissentsResponse>('/dissents')
}

export function useGetAllDissents(isEnabled: boolean) {
  return useQuery({
    queryKey: ['dissents'],
    queryFn: getAllDissents,
    enabled: isEnabled,
  })
}
