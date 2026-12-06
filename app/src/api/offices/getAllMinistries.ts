import { apiGet } from '@/api/client'
import { useQuery } from '@tanstack/react-query'

export interface MinistryIndexHolderData {
  name: string
  role: string
}

export interface MinistryIndexRenameData {
  earlier_name: string
  later_name: string
  effective_date_printed: string
  source_url: string
}

export interface MinistryIndexEntryData {
  slug: string
  name: string
  first_sitting_date: string
  last_sitting_date: string
  holders: MinistryIndexHolderData[]
  vacant_since: string | null
  renames: MinistryIndexRenameData[]
  is_ministry_with_questions: boolean
}

export interface GetAllMinistriesResponse {
  ministries: MinistryIndexEntryData[]
  portfolios: MinistryIndexEntryData[]
  offices: MinistryIndexEntryData[]
  former_ministries: MinistryIndexEntryData[]
  former_offices: MinistryIndexEntryData[]
}

export type GetAllMinistriesRequest = Record<string, never>

async function getAllMinistriesResponse(): Promise<GetAllMinistriesResponse> {
  return apiGet<GetAllMinistriesResponse>('/offices/ministries')
}

export function useGetAllMinistries(
  request: GetAllMinistriesRequest | undefined
) {
  return useQuery({
    queryKey: ['offices', 'ministries'],
    queryFn: getAllMinistriesResponse,
    enabled: !!request,
  })
}
