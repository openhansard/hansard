import type { ReportLinkLineData } from '@/api/reports/getReportLinks'
import type { AddedFormData } from '@/api/search/getSearchSpeeches'
import type { ReportType } from '@/constants/reports/enums'

export interface ReportMatchData {
  report_slug: string
  title: string
  subtitle: string
  report_type: ReportType
  sitting_date: string
  parliament_number: number
  is_text_available: boolean
  snippet: string
  division_count: number
  report_links: ReportLinkLineData[]
}

export interface GetSearchReportsResponse {
  results: ReportMatchData[]
  page: number
  page_size: number
  has_next_page: boolean
  total_count: number
  is_total_capped: boolean
  added_forms: AddedFormData[]
}
