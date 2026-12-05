import { apiGet } from '@/api/client'
import { canListAttachedFiles } from '@/lib/attachedFiles'
import { useQuery } from '@tanstack/react-query'

export interface GetReportAttachedFilesRequest {
  report_slug: string
  sitting_date: string | undefined
}

export type AttachedFileKind = 'ANNEX' | 'VERNACULAR'

export interface AttachedFileData {
  kind: AttachedFileKind
  printed_title: string
  file_name: string
  section_type: string | null
}

export interface AttachedFilePointerData {
  ordinal: number
  printed_text: string
  url: string | null
  failed_check_date: string | null
  speech_ordinal: number | null
  file: AttachedFileData | null
}

export interface GetReportAttachedFilesResponse {
  pointers: AttachedFilePointerData[]
}

async function getReportAttachedFilesResponse(
  request: GetReportAttachedFilesRequest
): Promise<GetReportAttachedFilesResponse> {
  return apiGet<GetReportAttachedFilesResponse>(
    `/reports/${encodeURIComponent(request.report_slug)}/attached-files`
  )
}

// The sitting date only decides whether to ask, so it stays out of the key.
export function useGetReportAttachedFiles(
  request: GetReportAttachedFilesRequest
) {
  return useQuery({
    queryKey: ['reports', request.report_slug, 'attached-files'],
    queryFn: () => getReportAttachedFilesResponse(request),
    enabled: canListAttachedFiles(request.sitting_date),
  })
}
