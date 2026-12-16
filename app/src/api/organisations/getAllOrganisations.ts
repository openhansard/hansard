import { apiGet } from '@/api/client'
import { useQuery } from '@tanstack/react-query'

export interface OrganisationData {
  name: string
  short_form: string
  other_names: string[]
  is_former: boolean
  first_year: number | null
  last_year: number | null
  search: string
  date_from: string | null
  date_to: string | null
}

export interface OrganisationGroupData {
  heading: string
  ministry_slug: string | null
  organisations: OrganisationData[]
}

export interface GetAllOrganisationsResponse {
  groups: OrganisationGroupData[]
}

export type GetAllOrganisationsRequest = Record<string, never>

async function getAllOrganisationsResponse(): Promise<GetAllOrganisationsResponse> {
  return apiGet<GetAllOrganisationsResponse>('/organisations')
}

export function useGetAllOrganisations(
  request: GetAllOrganisationsRequest | undefined
) {
  return useQuery({
    queryKey: ['organisations'],
    queryFn: getAllOrganisationsResponse,
    enabled: !!request,
  })
}
