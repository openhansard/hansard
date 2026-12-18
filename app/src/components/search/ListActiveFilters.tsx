import { useGetAllActs } from '@/api/acts/getAllActs'
import { useGetAllMinistries } from '@/api/offices/getAllMinistries'
import { useGetPerson } from '@/api/people/getPerson'
import { BadgeActiveFilter } from '@/components/search/BadgeActiveFilter'
import { Button } from '@/components/ui/button'
import { SEARCH_REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import {
  CLEAR_FILTERS_LABEL,
  MINISTRY_NAME_FALLBACK,
  NO_PERSON_ID,
  SEARCH_WORDS_INPUT_ID,
} from '@/constants/search/constants'
import { formatParliament, formatSittingDate } from '@/lib/format'
import { getActTitle, getMinistryName } from '@/lib/utils'
import { useNavigate, useSearch } from '@tanstack/react-router'
import { useRef } from 'react'

const PERSON_NAME_FALLBACK = 'this person'

const ACT_TITLE_FALLBACK = 'this Act'

const ASKED_FILTER_LABEL = 'Questions asked'

type FilterKey =
  | 'parliament'
  | 'type'
  | 'from'
  | 'to'
  | 'person'
  | 'asked'
  | 'constituency'
  | 'act'
  | 'ministry'

interface ActiveFilter {
  key: FilterKey
  label: string
}

interface ListActiveFiltersProps {
  onClearFilters: () => void
}

export function ListActiveFilters({ onClearFilters }: ListActiveFiltersProps) {
  const navigate = useNavigate()
  const {
    parliament,
    type,
    from,
    to,
    person,
    asked,
    constituency,
    act,
    ministry,
  } = useSearch({
    from: '/search',
  })
  const { data: personDetail } = useGetPerson({
    person_id: person ?? NO_PERSON_ID,
  })
  const { data: actList } = useGetAllActs(act === undefined ? undefined : {})
  const { data: ministryList } = useGetAllMinistries(
    ministry === undefined ? undefined : {}
  )
  const removeButtons = useRef<Map<FilterKey, HTMLButtonElement>>(new Map())

  const filters: ActiveFilter[] = []
  if (parliament !== undefined) {
    filters.push({ key: 'parliament', label: formatParliament(parliament) })
  }
  if (type !== undefined) {
    filters.push({ key: 'type', label: SEARCH_REPORT_TYPE_LABELS[type] })
  }
  if (from) {
    filters.push({ key: 'from', label: `From ${formatSittingDate(from)}` })
  }
  if (to) {
    filters.push({ key: 'to', label: `To ${formatSittingDate(to)}` })
  }
  if (person !== undefined) {
    filters.push({
      key: 'person',
      label: `Person: ${personDetail?.canonical_name ?? PERSON_NAME_FALLBACK}`,
    })
  }
  if (asked === true && person !== undefined) {
    filters.push({ key: 'asked', label: ASKED_FILTER_LABEL })
  }
  if (constituency !== undefined) {
    filters.push({
      key: 'constituency',
      label: `Constituency: ${constituency}`,
    })
  }
  if (act !== undefined) {
    filters.push({
      key: 'act',
      label: `Act: ${getActTitle(actList, act) ?? ACT_TITLE_FALLBACK}`,
    })
  }
  if (ministry !== undefined) {
    filters.push({
      key: 'ministry',
      label: `Ministry: ${getMinistryName(ministryList, ministry) ?? MINISTRY_NAME_FALLBACK}`,
    })
  }

  if (filters.length === 0) return null

  function registerRemoveButton(
    key: FilterKey,
    button: HTMLButtonElement | null
  ) {
    if (button === null) removeButtons.current.delete(key)
    else removeButtons.current.set(key, button)
  }

  function focusNeighbour(index: number) {
    const neighbour = filters[index + 1] ?? filters[index - 1]
    const target =
      neighbour === undefined
        ? document.getElementById(SEARCH_WORDS_INPUT_ID)
        : removeButtons.current.get(neighbour.key)
    target?.focus()
  }

  function removeFilter(key: FilterKey) {
    focusNeighbour(filters.findIndex((filter) => filter.key === key))
    void navigate({
      to: '/search',
      search: (previous) => ({
        ...previous,
        [key]: undefined,
        ...(key === 'person' && { asked: undefined }),
      }),
    })
  }

  return (
    <div className="flex flex-wrap items-center gap-2">
      <ul aria-label="Active filters" className="flex flex-wrap gap-2">
        {filters.map((filter) => (
          <li key={filter.key}>
            <BadgeActiveFilter
              filterKey={filter.key}
              label={filter.label}
              onRegisterRemoveButton={registerRemoveButton}
              onRemove={removeFilter}
            />
          </li>
        ))}
      </ul>
      <Button variant="link" size="sm" onClick={onClearFilters}>
        {CLEAR_FILTERS_LABEL}
      </Button>
    </div>
  )
}
