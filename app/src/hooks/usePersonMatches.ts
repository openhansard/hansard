import { useGetAllPersons } from '@/api/people/getAllPersons'

const PERSON_MATCHES_MIN_WORDS_LENGTH = 2

const SEARCH_OPERATOR_PATTERN = /"|\sOR\s|(^|\s)-/

export function usePersonMatches(words: string, hasPerson: boolean) {
  const canMatchPeople =
    !hasPerson &&
    words.length >= PERSON_MATCHES_MIN_WORDS_LENGTH &&
    !SEARCH_OPERATOR_PATTERN.test(words)
  const allPersons = useGetAllPersons(canMatchPeople ? {} : undefined)
  const personsByConstituency = useGetAllPersons(
    canMatchPeople ? { constituency: words } : undefined
  )
  const isLoadingPersonMatches =
    canMatchPeople && (allPersons.isLoading || personsByConstituency.isLoading)

  return {
    canMatchPeople,
    allPersons,
    personsByConstituency,
    isLoadingPersonMatches,
  }
}
