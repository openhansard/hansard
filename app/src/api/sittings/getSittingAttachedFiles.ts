import { apiGet } from '@/api/client'
import type { AttachedFileKind } from '@/api/reports/getReportAttachedFiles'
import { useQuery } from '@tanstack/react-query'

export interface GetSittingAttachedFilesRequest {
  sitting_date: string
}

export interface SittingAttachedFilePointerData {
  report_slug: string
  report_title: string
  ordinal: number
  printed_text: string
  url: string | null
  failed_check_date: string | null
  speech_ordinal: number | null
}

export interface SittingAttachedFileData {
  kind: AttachedFileKind
  printed_title: string
  file_name: string
  section_type: string | null
  url: string | null
  failed_check_date: string | null
  pointers: SittingAttachedFilePointerData[]
}

export interface GetSittingAttachedFilesResponse {
  files: SittingAttachedFileData[]
  unlisted_pointers: SittingAttachedFilePointerData[]
}

async function getSittingAttachedFilesResponse(
  request: GetSittingAttachedFilesRequest
): Promise<GetSittingAttachedFilesResponse> {
  return apiGet<GetSittingAttachedFilesResponse>(
    `/sittings/${encodeURIComponent(request.sitting_date)}/attached-files`
  )
}

export function useGetSittingAttachedFiles(
  request: GetSittingAttachedFilesRequest | undefined
) {
  return useQuery({
    queryKey: ['sittings', request?.sitting_date, 'attached-files'],
    queryFn: () => getSittingAttachedFilesResponse(request!),
    enabled: !!request,
  })
}
