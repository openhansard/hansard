import { apiGet } from '@/api/client'
import type { ReportLinkRelation, ReportType } from '@/constants/reports/enums'
import { useQuery } from '@tanstack/react-query'

export interface GetReportLinksRequest {
  report_slug: string
}

export interface ReportLinkData {
  relation: ReportLinkRelation
  report_slug: string
  title: string
  subtitle: string
  report_type: ReportType
  sitting_date: string
  printed_citation: string
}

export interface ReportLinkLineData {
  relation: ReportLinkRelation
  report_slug: string
  title: string
}

export interface GetReportLinksResponse {
  links: ReportLinkData[]
}

async function getReportLinksResponse(
  request: GetReportLinksRequest
): Promise<GetReportLinksResponse> {
  return apiGet<GetReportLinksResponse>(
    `/reports/${encodeURIComponent(request.report_slug)}/links`
  )
}

export function useGetReportLinks(request: GetReportLinksRequest) {
  return useQuery({
    queryKey: ['reports', request.report_slug, 'links'],
    queryFn: () => getReportLinksResponse(request),
  })
}
