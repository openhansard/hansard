import { apiGet } from '@/api/client'
import type {
  PutForwardKind,
  PutForwardOutcome,
  PutForwardRole,
} from '@/constants/putForward/enums'
import { useQuery } from '@tanstack/react-query'

export interface GetPersonPutForwardRequest {
  person_id: number
}

export interface PutForwardPersonData {
  person_id: number
  person_slug: string
  person_name: string
}

export interface PutForwardResultData {
  outcome: PutForwardOutcome
  printed_text: string | null
  report_slug: string
  speech_ordinal: number
  sitting_date: string
  is_some: boolean
  is_several: boolean
}

export interface PersonPutForwardData {
  id: number
  kind: PutForwardKind
  role: PutForwardRole
  title: string
  report_slug: string
  sitting_date: string
  last_sitting_date: string | null
  parliament_number: number
  on_behalf_of: string | null
  extract: string | null
  also_named: PutForwardPersonData[]
  mover: PutForwardPersonData | null
  second_reading_mover: PutForwardPersonData | null
  minister: PutForwardPersonData | null
  results: PutForwardResultData[]
  amended_by: PutForwardPersonData[]
}

export interface GetPersonPutForwardResponse {
  put_forward: PersonPutForwardData[]
}

async function getPersonPutForwardResponse(
  request: GetPersonPutForwardRequest
): Promise<GetPersonPutForwardResponse> {
  return apiGet<GetPersonPutForwardResponse>(
    `/people/${request.person_id}/put-forward`
  )
}

export function useGetPersonPutForward(request: GetPersonPutForwardRequest) {
  return useQuery({
    queryKey: ['people', request.person_id, 'put-forward'],
    queryFn: () => getPersonPutForwardResponse(request),
    enabled: !!request.person_id,
  })
}
