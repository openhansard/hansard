import { apiGet } from '@/api/client'
import { FIRST_PAGE } from '@/constants/constants'
import type { ReportType } from '@/constants/reports/enums'
import { buildQueryString } from '@/lib/utils'
import type { InfiniteData } from '@tanstack/react-query'
import { useInfiniteQuery } from '@tanstack/react-query'

export interface GetMinistryReportsRequest {
  ministrySlug: string
}

export interface MinistryReportData {
  report_slug: string
  title: string
  subtitle: string
  report_type: ReportType
  sitting_date: string
  parliament_number: number
  paragraph_count: number
  division_count: number
  is_text_available: boolean
}

export interface GetMinistryReportsResponse {
  reports: MinistryReportData[]
  page: number
  page_size: number
  has_next_page: boolean
  total_count: number
}

async function getMinistryReportsResponse(
  request: GetMinistryReportsRequest,
  page: number
): Promise<GetMinistryReportsResponse> {
  return apiGet<GetMinistryReportsResponse>(
    `/offices/ministries/${encodeURIComponent(request.ministrySlug)}/reports${buildQueryString({ page })}`
  )
}

export function useGetMinistryReports(
  request: GetMinistryReportsRequest | undefined
) {
  return useInfiniteQuery({
    queryKey: ['offices', 'ministries', request?.ministrySlug, 'reports'],
    placeholderData: (
      previousData:
        InfiniteData<GetMinistryReportsResponse, number> | undefined,
      previousQuery
    ) =>
      previousQuery?.queryKey[2] === request?.ministrySlug
        ? previousData
        : undefined,
    queryFn: ({ pageParam }) => getMinistryReportsResponse(request!, pageParam),
    initialPageParam: FIRST_PAGE,
    getNextPageParam: (lastPage) =>
      lastPage.has_next_page ? lastPage.page + 1 : undefined,
    enabled: !!request,
  })
}
