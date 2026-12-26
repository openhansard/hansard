import { apiGet } from '@/api/client'
import { SEARCH_STALE_TIME } from '@/constants/constants'
import { buildQueryString } from '@/lib/utils'
import { useQuery } from '@tanstack/react-query'

// The empty list waits for this answer, so a slow one is given up and the general message shows
const ABSENT_WORDS_TIMEOUT_MS = 2_000

export interface GetSearchAbsentWordsRequest {
  q: string
}

export interface AbsentWordData {
  typed_word: string
  suggested_word: string | null
}

export interface GetSearchAbsentWordsResponse {
  absent_words: AbsentWordData[]
}

async function getSearchAbsentWordsResponse(
  request: GetSearchAbsentWordsRequest
): Promise<GetSearchAbsentWordsResponse> {
  return apiGet<GetSearchAbsentWordsResponse>(
    `/search/absent-words${buildQueryString({ q: request.q })}`,
    { signal: AbortSignal.timeout(ABSENT_WORDS_TIMEOUT_MS) }
  )
}

export function useGetSearchAbsentWords(
  request: GetSearchAbsentWordsRequest | undefined
) {
  return useQuery({
    queryKey: ['search', 'absent-words', request?.q],
    queryFn: () => getSearchAbsentWordsResponse(request!),
    staleTime: SEARCH_STALE_TIME,
    enabled: !!request,
  })
}
