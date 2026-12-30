import type { GetAllActsResponse } from '@/api/acts/getAllActs'
import { ApiError } from '@/api/client'
import type { GetAllMinistriesResponse } from '@/api/offices/getAllMinistries'
import type { MembershipData, PersonData } from '@/api/people/getAllPersons'
import { ACT_NOT_FOUND_ERROR_CODE } from '@/constants/acts/constants'
import {
  CONTACT_EMAIL,
  FILTER_ALL,
  HTTP_GATEWAY_TIMEOUT,
  HTTP_NOT_FOUND,
  HTTP_SERVICE_UNAVAILABLE,
  NUMBER_LOCALE,
} from '@/constants/constants'
import { MINISTRY_NOT_FOUND_ERROR_CODE } from '@/constants/ministries/constants'
import { CONSTITUENCY_SUFFIX_WORDS } from '@/constants/people/constants'
import { TEXTLESS_ASSENT_FIRST_SITTING } from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import {
  PERSON_NOT_FOUND_ERROR_CODE,
  PROXY_ORIGINAL_STATUS_HEADER,
  SEARCH_BUSY_ERROR_CODE,
  SEARCH_CONNECTOR_WITHOUT_OPERAND_ERROR_CODE,
  SEARCH_CONSTITUENCY_NOT_FOUND_ERROR_CODE,
  SEARCH_EXCLUDED_WORDS_ONLY_ERROR_CODE,
  SEARCH_MINISTRY_NOT_FOUND_ERROR_CODE,
  SEARCH_RATE_LIMITED_ERROR_CODE,
  SEARCH_TIMED_OUT_ERROR_CODE,
  SEARCH_TOO_MANY_ALTERNATIVES_ERROR_CODE,
  SEARCH_TOO_MANY_DISTANCE_CHECKS_ERROR_CODE,
  SEARCH_WILDCARD_IN_NEGATED_PROXIMITY_ERROR_CODE,
  SEARCH_WILDCARD_ROOT_TOO_SHORT_ERROR_CODE,
} from '@/constants/search/constants'
import { SearchSort } from '@/constants/search/enums'
import type { PartyAffiliationData, PartyNote } from '@/types/people/interfaces'
import { clsx, type ClassValue } from 'clsx'
import { isValid, parseISO } from 'date-fns'
import { toast } from 'sonner'
import { twMerge } from 'tailwind-merge'
import { z } from 'zod'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function buildQueryString(
  params: Record<string, string | number | boolean | undefined>
): string {
  const searchParams = new URLSearchParams()
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined) searchParams.set(key, String(value))
  }
  const queryString = searchParams.toString()
  return queryString === '' ? '' : `?${queryString}`
}

export function buildPersonSlug(personId: number, personSlug: string): string {
  return `${personId}-${personSlug}`
}

export function buildPersonFeedPath(personId: number): string {
  return `/people/${personId}/feed.xml`
}

export function buildMinistryFeedPath(ministrySlug: string): string {
  return `/ministries/${ministrySlug}/feed.xml`
}

const PERSON_SLUG = /^(\d+)(?:-(.*))?$/

export function noop() {}

export function parsePersonSlug(personSlug: string): {
  personId: number
  slug: string
} {
  const match = personSlug.match(PERSON_SLUG)
  if (!match) return { personId: NaN, slug: '' }
  return { personId: Number(match[1]), slug: match[2] ?? '' }
}

export function getPartyNoteId(noteNumber: number): string {
  return `party-note-${noteNumber}`
}

export function getSeatNoteId(noteNumber: number): string {
  return `seat-note-${noteNumber}`
}

export function getSeatsNoteId(noteNumber: number): string {
  return `seats-note-${noteNumber}`
}

export function getFootnoteRefId(noteId: string, refLetter = ''): string {
  return refLetter === '' ? `${noteId}-ref` : `${noteId}-ref-${refLetter}`
}

export function groupFootnoteFactsBySource<Fact>(
  facts: Fact[],
  getSourceKey: (fact: Fact) => string
): Fact[][] {
  const runs: Fact[][] = []
  for (const fact of facts) {
    const lastRun = runs[runs.length - 1]
    if (
      lastRun !== undefined &&
      getSourceKey(lastRun[0]) === getSourceKey(fact)
    ) {
      lastRun.push(fact)
    } else {
      runs.push([fact])
    }
  }
  return runs
}

export function getNewestMembershipNote<Membership, Note>(
  memberships: Membership[],
  membershipToNote: Map<Membership, Note>
): Note | undefined {
  return membershipToNote.get(memberships[memberships.length - 1])
}

export function getMembershipToPartyNote<
  Membership extends { party_affiliations: PartyAffiliationData[] },
>(memberships: Membership[], firstNoteNumber = 1): Map<Membership, PartyNote> {
  const membershipToPartyNote = new Map<Membership, PartyNote>()
  for (const membership of memberships) {
    if (membership.party_affiliations.length === 0) continue
    membershipToPartyNote.set(membership, {
      number: membershipToPartyNote.size + firstNoteNumber,
      partyAffiliations: membership.party_affiliations,
    })
  }
  return membershipToPartyNote
}

export function getMembershipListKey(membership: {
  parliament_number: number
  legislative_assembly_election_year: number | null
  is_member: boolean
  party: string
}): string {
  return [
    membership.parliament_number,
    membership.legislative_assembly_election_year ?? '',
    membership.is_member,
    membership.party,
  ].join('-')
}

export function getPersonsMembershipToPartyNote(
  persons: PersonData[]
): Map<MembershipData, PartyNote> {
  return getMembershipToPartyNote(
    persons.flatMap((person) => person.memberships)
  )
}

export function isSittingMember(
  memberships: { is_sitting: boolean }[]
): boolean {
  return memberships.some((membership) => membership.is_sitting)
}

export function isDateInRange(
  date: string,
  from: string | undefined,
  to: string | undefined
): boolean {
  return (
    (from === undefined || date >= from) && (to === undefined || date <= to)
  )
}

export function mapFilterToSearchValue(value: string): string | undefined {
  return value === FILTER_ALL || value === '' ? undefined : value
}

const WORD_SEPARATOR = /[^\p{L}\p{N}]+/u

export function splitIntoWords(text: string): string[] {
  return text
    .toLowerCase()
    .split(WORD_SEPARATOR)
    .filter((word) => word !== '')
}

export function formatCount(
  count: number,
  singular: string,
  plural: string
): string {
  return `${count.toLocaleString(NUMBER_LOCALE)} ${count === 1 ? singular : plural}`
}

export function sortBySittingDateOldestFirst<
  T extends { sitting_date: string },
>(reports: T[]): T[] {
  return [...reports].sort((a, b) =>
    a.sitting_date.localeCompare(b.sitting_date)
  )
}

export function splitQueryIntoWords(query: string): string[] {
  return query.split(/\s+/).filter((word) => word !== '')
}

export const LEADING_THE_PATTERN = /^the\s+/i

export const YEAR_PATTERN = /^\d{4}$/

export const QUOTE = '"'

export function createListenerStore() {
  const listeners = new Set<() => void>()
  return {
    subscribe(listener: () => void) {
      listeners.add(listener)
      return () => listeners.delete(listener)
    },
    notify() {
      listeners.forEach((listener) => listener())
    },
  }
}

export function isEveryWordMatched(
  searchWords: string[],
  textWords: string[]
): boolean {
  return searchWords.every((searchWord) =>
    textWords.some((textWord) => textWord.startsWith(searchWord))
  )
}

export function getCodeLetters(ssoCode: string): string {
  return ssoCode.split(/\d/)[0].toLowerCase()
}

export function isActCodeMatch(typedText: string, ssoCode: string): boolean {
  const typedCode = typedText.trim().toLowerCase()
  if (typedCode === '') return false
  return (
    typedCode === ssoCode.toLowerCase() || typedCode === getCodeLetters(ssoCode)
  )
}

export function removeConstituencySuffix(constituency: string): string {
  const words = constituency.trim().split(/\s+/)
  const lastWord = words[words.length - 1].toLowerCase()
  if (words.length === 1 || !CONSTITUENCY_SUFFIX_WORDS.has(lastWord)) {
    return words.join(' ')
  }
  return words.slice(0, -1).join(' ')
}

export function getSortWithoutWords(sort: SearchSort | undefined): SearchSort {
  return sort === SearchSort.OLDEST ? SearchSort.OLDEST : SearchSort.DATE
}

export async function copyTextWithToast(
  text: string,
  successMessage: string,
  failureMessage: string
): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text)
    toast(successMessage)
    return true
  } catch {
    toast.error(failureMessage)
    return false
  }
}

// The Parliament website's newer system publishes assent records with no
// text, so their text is not missing from the archive.
export function isTextPublished(
  reportType: string,
  sittingDate: string
): boolean {
  return !(
    reportType === ReportType.ATBP &&
    sittingDate >= TEXTLESS_ASSENT_FIRST_SITTING
  )
}

export function buildErrorEmailHref(subject: string, pageUrl: string): string {
  const body = `${pageUrl}\n\nWhat is wrong:\n`
  return `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`
}

const apiErrorBodySchema = z.object({
  detail: z.object({ error_code: z.string() }),
})

export function hasApiErrorCode(body: unknown, errorCode: string): boolean {
  const parsed = apiErrorBodySchema.safeParse(body)
  return parsed.success && parsed.data.detail.error_code === errorCode
}

function isServiceUnavailableReplacedByProxy(error: ApiError): boolean {
  return (
    error.status === HTTP_GATEWAY_TIMEOUT &&
    error.headers.get(PROXY_ORIGINAL_STATUS_HEADER) ===
      String(HTTP_SERVICE_UNAVAILABLE)
  )
}

export function isSearchTimedOutError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  if (isServiceUnavailableReplacedByProxy(error)) return true
  return hasApiErrorCode(error.body, SEARCH_TIMED_OUT_ERROR_CODE)
}

export function isSearchBusyError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, SEARCH_BUSY_ERROR_CODE)
}

export function isSearchRateLimitedError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, SEARCH_RATE_LIMITED_ERROR_CODE)
}

export function isSearchExcludedWordsOnlyError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, SEARCH_EXCLUDED_WORDS_ONLY_ERROR_CODE)
}

export function isSearchTooManyAlternativesError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, SEARCH_TOO_MANY_ALTERNATIVES_ERROR_CODE)
}

export function isSearchConnectorWithoutOperandError(
  error: Error | null
): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(
    error.body,
    SEARCH_CONNECTOR_WITHOUT_OPERAND_ERROR_CODE
  )
}

export function isSearchWildcardRootTooShortError(
  error: Error | null
): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, SEARCH_WILDCARD_ROOT_TOO_SHORT_ERROR_CODE)
}

export function isSearchTooManyDistanceChecksError(
  error: Error | null
): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, SEARCH_TOO_MANY_DISTANCE_CHECKS_ERROR_CODE)
}

export function isSearchWildcardInNegatedProximityError(
  error: Error | null
): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(
    error.body,
    SEARCH_WILDCARD_IN_NEGATED_PROXIMITY_ERROR_CODE
  )
}

export function isSearchConstituencyNotFoundError(
  error: Error | null
): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, SEARCH_CONSTITUENCY_NOT_FOUND_ERROR_CODE)
}

export function isSearchMinistryNotFoundError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, SEARCH_MINISTRY_NOT_FOUND_ERROR_CODE)
}

export function isSearchPersonNotFoundError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, PERSON_NOT_FOUND_ERROR_CODE)
}

export function isNotFoundError(error: Error | null): boolean {
  return error instanceof ApiError && error.status === HTTP_NOT_FOUND
}

// NOTE: a release renames the page code files, so a tab opened before it asks for names that are gone, and only a reload of the document reads the new ones. Chrome, Firefox and Safari each word the failed import() their own way
const FAILED_IMPORT_MESSAGE_STARTS = [
  'Failed to fetch dynamically imported module',
  'error loading dynamically imported module',
  'Importing a module script failed',
]

export function isFailedImportError(error: unknown): boolean {
  return (
    error instanceof Error &&
    FAILED_IMPORT_MESSAGE_STARTS.some((start) =>
      error.message.startsWith(start)
    )
  )
}

export function isActNotFoundError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, ACT_NOT_FOUND_ERROR_CODE)
}

export function isMinistryNotFoundError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, MINISTRY_NOT_FOUND_ERROR_CODE)
}

export function getActTitle(
  actList: GetAllActsResponse | undefined,
  ssoCode: string
): string | undefined {
  return actList?.acts.find((act) => act.sso_code === ssoCode)?.title
}

const MINISTRY_SLUG_APOSTROPHES = /['’]/g
const MINISTRY_SLUG_NON_LETTER_RUN = /[^a-z]+/g
const MINISTRY_SLUG_EDGE_HYPHENS = /^-+|-+$/g

function getMinistrySlug(name: string): string {
  return name
    .toLowerCase()
    .replace(MINISTRY_SLUG_APOSTROPHES, '')
    .replace(MINISTRY_SLUG_NON_LETTER_RUN, '-')
    .replace(MINISTRY_SLUG_EDGE_HYPHENS, '')
}

export function getMinistryName(
  ministryList: GetAllMinistriesResponse | undefined,
  slug: string
): string | undefined {
  const ministries = [
    ...(ministryList?.ministries ?? []),
    ...(ministryList?.former_ministries ?? []),
  ]
  const ministry = ministries.find((entry) => entry.slug === slug)
  if (ministry !== undefined) return ministry.name
  const renamedMinistries = ministries.filter((entry) =>
    entry.renames.some(
      (rename) => getMinistrySlug(rename.earlier_name) === slug
    )
  )
  return renamedMinistries.length === 1 ? renamedMinistries[0].name : undefined
}

export function buildSpeechAnchorId(ordinal: number): string {
  return `s${ordinal}`
}

const ISO_DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/

export function isIsoDate(value: string): boolean {
  return ISO_DATE_PATTERN.test(value) && isValid(parseISO(value))
}

export function getIsoDateYear(isoDate: string): number {
  return Number(isoDate.slice(0, 4))
}
