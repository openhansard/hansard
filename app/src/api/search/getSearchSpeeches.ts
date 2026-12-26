import { apiGet } from '@/api/client'
import type { ReportLinkLineData } from '@/api/reports/getReportLinks'
import { FIRST_PAGE, SEARCH_STALE_TIME } from '@/constants/constants'
import type { ReportType, SpeechKind } from '@/constants/reports/enums'
import { VISIBLE_SPEECH_MATCHES_PER_REPORT } from '@/constants/search/constants'
import type { SearchSort } from '@/constants/search/enums'
import { buildQueryString } from '@/lib/utils'
import type { SearchReportType } from '@/types/search/interfaces'
import { keepPreviousData, useInfiniteQuery } from '@tanstack/react-query'

export interface GetSearchSpeechesRequest {
  q?: string
  parliament_number?: number
  date_from?: string
  date_to?: string
  report_type?: SearchReportType
  person_id?: number
  asked_by?: number
  constituency?: string
  act?: string
  ministry?: string
  sort?: SearchSort
}

export interface SpeechMatchData {
  report_slug: string
  title: string
  subtitle: string
  report_type: ReportType
  sitting_date: string
  parliament_number: number
  ordinal: number
  speaker_label: string
  kind: SpeechKind | null
  person_id: number | null
  person_slug: string
  person_name: string
  snippet: string
  anchor: string
  report_match_count: number
  division_count: number
  reading_label: string
  report_links: ReportLinkLineData[]
}

export interface AddedFormData {
  typed_word: string
  added_form: string
  is_added_form_more_common: boolean
}

export interface GetSearchSpeechesResponse {
  results: SpeechMatchData[]
  page: number
  page_size: number
  has_next_page: boolean
  total_count: number
  is_total_capped: boolean
  added_forms: AddedFormData[]
}

async function getSearchSpeechesResponse(
  request: GetSearchSpeechesRequest,
  page: number
): Promise<GetSearchSpeechesResponse> {
  return apiGet<GetSearchSpeechesResponse>(
    `/search/speeches${buildQueryString({
      q: request.q === '' ? undefined : request.q,
      parliament_number: request.parliament_number,
      date_from: request.date_from,
      date_to: request.date_to,
      report_type: request.report_type,
      person_id: request.person_id,
      asked_by: request.asked_by,
      constituency: request.constituency,
      act: request.act,
      ministry: request.ministry,
      sort: request.sort,
      page,
      matches_per_report: VISIBLE_SPEECH_MATCHES_PER_REPORT,
    })}`
  )
}

export function useGetSearchSpeeches(
  request: GetSearchSpeechesRequest | undefined
) {
  return useInfiniteQuery({
    queryKey: [
      'search',
      'speeches',
      request?.q,
      request?.parliament_number,
      request?.date_from,
      request?.date_to,
      request?.report_type,
      request?.person_id,
      request?.asked_by,
      request?.constituency,
      request?.act,
      request?.ministry,
      request?.sort,
    ],
    placeholderData: keepPreviousData,
    queryFn: ({ pageParam }) => getSearchSpeechesResponse(request!, pageParam),
    initialPageParam: FIRST_PAGE,
    getNextPageParam: (lastPage) =>
      lastPage.has_next_page ? lastPage.page + 1 : undefined,
    staleTime: SEARCH_STALE_TIME,
    enabled: !!request,
  })
}
