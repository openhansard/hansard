import { apiGet } from '@/api/client'
import type { SelectCommitteeReportData } from '@/api/reports/getReport'
import type {
  ActHistoryEntryKind,
  BillLinkSource,
  BillStage,
} from '@/constants/bills/enums'
import type { ReportType } from '@/constants/reports/enums'
import { useQuery } from '@tanstack/react-query'

export interface ActEntryReportData {
  report_slug: string
  title: string
  subtitle: string
  report_type: ReportType
  sitting_date: string
  stages: BillStage[]
}

export interface ActEntryLinkedBillData {
  bill_key: string
  title: string
  first_sitting_date: string
  last_sitting_date: string
  is_passed: boolean
  bill_text_url: string | null
  act_count: number
  reports: ActEntryReportData[]
  select_committee_reports: SelectCommitteeReportData[]
}

export interface ActEntryBillData extends ActEntryLinkedBillData {
  lapsed_bills: ActEntryLinkedBillData[]
}

export interface ActEntryData {
  ordinal: number
  kind: ActHistoryEntryKind
  printed_title: string
  printed_law_number: string
  printed_bill_number: string | null
  first_reading_date: string | null
  second_reading_date: string | null
  third_reading_date: string | null
  commencement_date: string | null
  bill_link_source: BillLinkSource | null
  bill: ActEntryBillData | null
}

export interface GetActResponse {
  sso_code: string
  title: string
  sso_url: string
  repeal_status: string | null
  repeal_date: string | null
  entries: ActEntryData[]
  bill: ActEntryBillData | null
  bills: ActEntryBillData[]
}

export interface GetActRequest {
  sso_code: string
}

async function getActResponse(request: GetActRequest): Promise<GetActResponse> {
  return apiGet<GetActResponse>(`/acts/${encodeURIComponent(request.sso_code)}`)
}

export function useGetAct(request: GetActRequest) {
  return useQuery({
    queryKey: ['acts', request.sso_code],
    queryFn: () => getActResponse(request),
  })
}
