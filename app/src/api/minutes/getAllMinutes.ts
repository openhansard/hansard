import { apiGet } from '@/api/client'
import type {
  MinutesFileFormat,
  MinutesStatus,
} from '@/constants/minutes/enums'
import { buildQueryString } from '@/lib/utils'
import { useQuery } from '@tanstack/react-query'

export interface GetAllMinutesRequest {
  date_from: string
  date_to: string
}

export interface MinutesData {
  sitting_date: string
  status: MinutesStatus
  printed_label: string | null
  printed_parliament: string | null
  file_url: string | null
  archive_timestamp: string | null
  file_format: MinutesFileFormat | null
}

export interface GetAllMinutesResponse {
  minutes: MinutesData[]
  page: number
  page_size: number
  has_next_page: boolean
  total_count: number
}

async function getAllMinutesResponse(
  request: GetAllMinutesRequest
): Promise<GetAllMinutesResponse> {
  return apiGet<GetAllMinutesResponse>(
    `/minutes${buildQueryString({ date_from: request.date_from, date_to: request.date_to })}`
  )
}

export function useGetAllMinutes(request: GetAllMinutesRequest | undefined) {
  return useQuery({
    queryKey: ['minutes', request?.date_from, request?.date_to],
    queryFn: () => getAllMinutesResponse(request!),
    enabled: !!request,
  })
}
