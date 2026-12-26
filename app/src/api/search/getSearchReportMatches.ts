import { apiGet } from '@/api/client'
import type { ReportMatchData } from '@/api/search/getSearchReports'
import type { AddedFormData } from '@/api/search/getSearchSpeeches'
import { FIRST_PAGE, SEARCH_STALE_TIME } from '@/constants/constants'
import type { SearchSort } from '@/constants/search/enums'
import { buildQueryString } from '@/lib/utils'
import type { SearchReportType } from '@/types/search/interfaces'
import { keepPreviousData, useInfiniteQuery } from '@tanstack/react-query'

export interface GetSearchReportMatchesRequest {
  q?: string
  parliament_number?: number
  date_from?: string
  date_to?: string
  report_type?: SearchReportType
  ministry?: string
  person_id?: number
  asked_by?: number
  act?: string
  sort?: SearchSort
}

export interface ReportTextMatchData extends ReportMatchData {
  reading_label: string
  speech_ordinal: number | null
  speaker_label: string
  speech_snippet: string
}

export interface GetSearchReportMatchesResponse {
  results: ReportTextMatchData[]
  page: number
  page_size: number
  has_next_page: boolean
  total_count: number
  is_total_capped: boolean
  added_forms: AddedFormData[]
}

async function getSearchReportMatchesResponse(
  request: GetSearchReportMatchesRequest,
  page: number
): Promise<GetSearchReportMatchesResponse> {
  return apiGet<GetSearchReportMatchesResponse>(
    `/search/report-matches${buildQueryString({
      q: request.q === '' ? undefined : request.q,
      parliament_number: request.parliament_number,
      date_from: request.date_from,
      date_to: request.date_to,
      report_type: request.report_type,
      ministry: request.ministry,
      person_id: request.person_id,
      asked_by: request.asked_by,
      act: request.act,
      sort: request.sort,
      page,
    })}`
  )
}

export function useGetSearchReportMatches(
  request: GetSearchReportMatchesRequest | undefined,
  isWaiting: boolean
) {
  return useInfiniteQuery({
    queryKey: [
      'search',
      'report-matches',
      request?.q,
      request?.parliament_number,
      request?.date_from,
      request?.date_to,
      request?.report_type,
      request?.ministry,
      request?.person_id,
      request?.asked_by,
      request?.act,
      request?.sort,
    ],
    placeholderData: keepPreviousData,
    queryFn: ({ pageParam }) =>
      getSearchReportMatchesResponse(request!, pageParam),
    initialPageParam: FIRST_PAGE,
    getNextPageParam: (lastPage) =>
      lastPage.has_next_page ? lastPage.page + 1 : undefined,
    staleTime: SEARCH_STALE_TIME,
    enabled: !!request && !isWaiting,
  })
}
