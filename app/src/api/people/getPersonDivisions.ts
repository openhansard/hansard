import { apiGet } from '@/api/client'
import type { DivisionData } from '@/api/divisions/getAllDivisions'
import type { DivisionVoteChoice } from '@/constants/divisions/enums'
import { useQuery } from '@tanstack/react-query'

export interface GetPersonDivisionsRequest {
  person_id: number
}

export interface PersonDivisionData {
  division: DivisionData
  vote_choice: DivisionVoteChoice
}

export interface GetPersonDivisionsResponse {
  divisions: PersonDivisionData[]
}

async function getPersonDivisionsResponse(
  request: GetPersonDivisionsRequest
): Promise<GetPersonDivisionsResponse> {
  return apiGet<GetPersonDivisionsResponse>(
    `/people/${request.person_id}/divisions`
  )
}

export function useGetPersonDivisions(request: GetPersonDivisionsRequest) {
  return useQuery({
    queryKey: ['people', request.person_id, 'divisions'],
    queryFn: () => getPersonDivisionsResponse(request),
    enabled: !!request.person_id,
  })
}
