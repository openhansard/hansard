import { apiGet } from '@/api/client'
import { DIVISION_PAGE_SIZE } from '@/constants/divisions/constants'
import type {
  DivisionCountSource,
  DivisionListStatus,
  DivisionQuestionSource,
} from '@/constants/divisions/enums'
import type { ReportType } from '@/constants/reports/enums'
import { buildQueryString } from '@/lib/utils'
import { useQuery } from '@tanstack/react-query'

export interface DivisionQuestionData {
  text: string
  source: DivisionQuestionSource
  referred_text: string | null
}

export interface DivisionData {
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
}

export interface GetAllDivisionsResponse {
  divisions: DivisionData[]
  page: number
  page_size: number
  has_next_page: boolean
  total_count: number
}

async function getEveryDivision(): Promise<DivisionData[]> {
  const divisions: DivisionData[] = []
  for (let page = 1; ; page += 1) {
    const response = await apiGet<GetAllDivisionsResponse>(
      `/divisions${buildQueryString({ page, page_size: DIVISION_PAGE_SIZE })}`
    )
    divisions.push(...response.divisions)
    if (!response.has_next_page) return divisions
  }
}

export function useGetAllDivisions() {
  return useQuery({
    queryKey: ['divisions', 'list'],
    queryFn: getEveryDivision,
  })
}
