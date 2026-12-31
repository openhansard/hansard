import { apiGet } from '@/api/client'
import type { DivisionQuestionData } from '@/api/divisions/getAllDivisions'
import type { BillReportPart, BillStage } from '@/constants/bills/enums'
import type {
  DivisionVoteChoice,
  DivisionVoteListSource,
} from '@/constants/divisions/enums'
import type {
  ColumnNote,
  PictureKind,
  RepeatKind,
  ReportType,
  SpeechKind,
  SpeechLinkStatus,
} from '@/constants/reports/enums'
import { buildQueryString } from '@/lib/utils'
import { useQuery } from '@tanstack/react-query'

export interface GetReportRequest {
  report_slug: string
  s?: number
  q?: string
}

export interface SpeechData {
  ordinal: number
  speaker_label: string
  language_note: string | null
  transcript: string
  kind: SpeechKind | null
  person_id: number | null
  person_slug: string
  person_name: string
  is_shared_role_credit: boolean
  anchor: string
  column_start: number | null
  column_note: ColumnNote | null
  column_suggested: number | null
}

export interface SpeechLinkData {
  status: SpeechLinkStatus
  ordinal: number | null
}

export interface ReferencedReportData {
  report_slug: string
  title: string
}

export interface AskerRepeatData {
  kind: RepeatKind
  report_slug: string
  title: string
  sitting_date: string
}

export interface ContinuedReportData {
  report_slug: string
  title: string
  sitting_date: string
}

export interface AskerData {
  person_id: number
  person_slug: string
  person_name: string
  printed_name: string
  reader_person_name: string
  repeat_of: AskerRepeatData[]
}

export interface ReportBillReportData {
  report_slug: string
  title: string
  sitting_date: string
  stages: BillStage[]
}

export interface ReportBillActData {
  sso_code: string
  title: string
  is_made_by_bill: boolean
}

export interface SelectCommitteeReportData {
  parliament_report_id: number
  presentation_date: string
  pdf_url: string
}

export interface ReportLinkedBillData {
  title: string
  bill_text_url: string | null
  reports: ReportBillReportData[]
  select_committee_reports: SelectCommitteeReportData[]
  acts: ReportBillActData[]
}

export interface ReportBillData extends ReportLinkedBillData {
  report_part: BillReportPart | null
  passed_bill: ReportLinkedBillData | null
  lapsed_bills: ReportLinkedBillData[]
}

export interface ReportDebateReportData {
  report_slug: string
  sitting_date: string
  title: string
  report_type: ReportType
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without this field
  first_speaker_name?: string | null
}

export interface ReportDivisionNoteData {
  count_line_ordinal: number
  non_chair_speech_ordinal: number | null
  is_list_before_count_line: boolean
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without this field
  question_text?: string | null
}

export interface ReportDivisionVoteData {
  printed_name: string
  vote_choice: DivisionVoteChoice
  party: string | null
  is_party_uncertain: boolean
  person_id: number | null
  person_slug: string | null
  person_name: string | null
  constituency: string
}

export interface ReportDivisionData {
  count_line_ordinal: number
  list_source: DivisionVoteListSource
  minutes_sitting_date: string | null
  minutes_file_url: string | null
  question: DivisionQuestionData | null
  votes: ReportDivisionVoteData[]
}

export interface ReportDivisionWithoutNamesData {
  count_line_ordinal: number
  question_text: string | null
}

export interface TypedTableData {
  caption: string
  header_rows: string[][]
  body_rows: string[][]
  notes: string[]
}

export interface TypedCopyData {
  heading: string
  tables: TypedTableData[]
}

export interface ReportPictureData {
  picture_index: number
  kind: PictureKind
  follows_ordinal: number | null
  sha256: string
  typed_copy: TypedCopyData | null
}

export interface GetReportResponse {
  report_slug: string
  title: string
  subtitle: string
  report_type: ReportType
  parliament_number: number
  volume_number: number
  sitting_number: number | null
  sitting_date: string
  official_record_url: string
  is_text_available: boolean
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without the column range
  column_start?: number | null
  column_end?: number | null
  speeches: SpeechData[]
  askers: AskerData[]
  continued_reports: ContinuedReportData[]
  speech_link: SpeechLinkData | null
  text_change_found_date: string | null
  referenced_written_answer: ReferencedReportData | null
  referencing_oral_answer: ReferencedReportData | null
  previous_report: ReferencedReportData | null
  next_report: ReferencedReportData | null
  bill: ReportBillData | null
  debate_reports: ReportDebateReportData[] | null
  division_notes: ReportDivisionNoteData[]
  divisions: ReportDivisionData[]
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without this field
  divisions_without_names?: ReportDivisionWithoutNamesData[]
  pictures: ReportPictureData[]
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without this field
  budget_financial_year?: number | null
  // NOTE: API answers are cached for an hour, so just after a release one can arrive without this field
  budget_head_code?: string | null
}

async function getReportResponse(
  request: GetReportRequest
): Promise<GetReportResponse> {
  return apiGet<GetReportResponse>(
    `/reports/${encodeURIComponent(request.report_slug)}${buildQueryString({ s: request.s, q: request.q })}`
  )
}

export function useGetReport(request: GetReportRequest, isFetchEnabled = true) {
  return useQuery({
    queryKey: ['reports', request.report_slug, request.s, request.q],
    queryFn: () => getReportResponse(request),
    enabled: isFetchEnabled,
  })
}
