import type {
  OrganisationData,
  OrganisationGroupData,
} from '@/api/organisations/getAllOrganisations'
import { RANGE_SEPARATOR } from '@/constants/constants'
import { ORGANISATIONS_LAST_YEAR_PREFIX } from '@/constants/organisations/constants'
import { isEveryWordMatched, splitIntoWords } from '@/lib/utils'

const SHORT_FORM_WORD_SEPARATOR = /[ -]/
const PUNCTUATION_INSIDE_WORDS = /['’*.]/g

// NOTE: the same rule as _get_organisation_short_form_text in api/middleware/page_text.py, which leaves out a short form the name already opens with, such as JTC Corporation
export function formatOrganisationShortForm(
  organisation: OrganisationData
): string {
  const [firstWord] = organisation.name.split(SHORT_FORM_WORD_SEPARATOR)
  if (organisation.short_form === firstWord) return ''
  return organisation.short_form
}

export function formatOrganisationYears({
  is_former,
  first_year,
  last_year,
}: OrganisationData): string {
  if (!is_former || last_year === null) return ''
  if (first_year === null)
    return `${ORGANISATIONS_LAST_YEAR_PREFIX} ${last_year}`
  if (first_year === last_year) return `${first_year}`
  return `${first_year}${RANGE_SEPARATOR}${last_year}`
}

// NOTE: each name is read twice, split at its punctuation and with it taken out, so "astar" and "a*star" both find A*STAR
function splitOrganisationNameIntoWords(name: string): string[] {
  return [
    ...splitIntoWords(name),
    ...splitIntoWords(name.replace(PUNCTUATION_INSIDE_WORDS, '')),
  ]
}

function isOrganisationMatch(
  organisation: OrganisationData,
  typedWords: string[]
): boolean {
  return [
    organisation.name,
    organisation.short_form,
    ...organisation.other_names,
  ].some((name) =>
    isEveryWordMatched(typedWords, splitOrganisationNameIntoWords(name))
  )
}

export function filterOrganisationGroups(
  groups: OrganisationGroupData[],
  typedName: string
): OrganisationGroupData[] {
  const typedWords = splitIntoWords(typedName)
  return groups
    .map((group) => ({
      ...group,
      organisations: group.organisations.filter((organisation) =>
        isOrganisationMatch(organisation, typedWords)
      ),
    }))
    .filter((group) => group.organisations.length > 0)
}
