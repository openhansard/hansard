import { apiGet } from '@/api/client'
import type { OfficeClass } from '@/constants/offices/enums'
import type { ReportType } from '@/constants/reports/enums'
import { useQuery } from '@tanstack/react-query'

export interface GetSittingRequest {
  sitting_date: string
}

export interface SittingReportData {
  report_slug: string
  title: string
  subtitle: string
  report_type: ReportType
  speech_number: number
  is_text_available: boolean
  division_count: number
}

export interface AttendanceLeaveNoteData {
  printing_sitting_date: string | null
  start_date: string | null
  end_date: string | null
  end_text: string | null
}

export interface AttendanceOfficeData {
  office_printed: string
  office_class: OfficeClass
}

export interface AttendanceData {
  name: string
  is_present: boolean
  constituency: string
  person_id: number | null
  person_slug: string
  person_name: string
  leave_note: AttendanceLeaveNoteData | null
  offices: AttendanceOfficeData[]
  oath_place: string | null
}

export interface GetSittingResponse {
  sitting_date: string
  parliament_number: number
  volume_number: number
  sitting_number: number | null
  session_number: number | null
  start_time: string | null
  previous_sitting_date: string | null
  next_sitting_date: string | null
  reports: SittingReportData[]
  is_attendance_available: boolean
  attendance: AttendanceData[]
}

async function getSittingResponse(
  request: GetSittingRequest
): Promise<GetSittingResponse> {
  return apiGet<GetSittingResponse>(`/sittings/${request.sitting_date}`)
}

export function useGetSitting(request: GetSittingRequest | undefined) {
  return useQuery({
    queryKey: ['sittings', request?.sitting_date],
    queryFn: () => getSittingResponse(request!),
    enabled: !!request,
  })
}
