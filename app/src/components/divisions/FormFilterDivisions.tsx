import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetFooter,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from '@/components/ui/sheet'
import {
  FILTER_ALL,
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
  PHONE_MEDIA_QUERY,
} from '@/constants/constants'
import { DIVISIONS_WORDS_INPUT_ID } from '@/constants/divisions/constants'
import type { RecordedVotesTab } from '@/constants/divisions/enums'
import { DivisionCountFilter } from '@/constants/divisions/enums'
import { SEARCH_WORDS_MAX_LENGTH } from '@/constants/search/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { formatLegislativeAssembly, formatParliamentOption } from '@/lib/format'
import { formatLegislativeAssemblyOption } from '@/lib/legislativeAssemblies'
import { Link } from '@tanstack/react-router'
import type { ChangeEvent } from 'react'
import { useState } from 'react'

export interface FormFilterDivisionsValues {
  title: string
  parliament: string
  noes: string
}

interface FormFilterDivisionsProps {
  values: FormFilterDivisionsValues
  parliaments: ParliamentData[]
  legislativeAssemblies: LegislativeAssemblyData[]
  tab: RecordedVotesTab | undefined
  onChange: (values: FormFilterDivisionsValues) => void
}

function isWholeLegislativeAssembly(parliament: ParliamentData): boolean {
  return parliament.parliament_number === LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
}

function renderParliamentOption(parliament: ParliamentData) {
  return (
    <SelectItem
      key={parliament.parliament_number}
      value={String(parliament.parliament_number)}
    >
      {formatParliamentOption(parliament)}
    </SelectItem>
  )
}

function countActiveFilters(values: FormFilterDivisionsValues): number {
  return [values.parliament !== FILTER_ALL, values.noes !== FILTER_ALL].filter(
    Boolean
  ).length
}

export function FormFilterDivisions({
  values,
  parliaments,
  legislativeAssemblies,
  tab,
  onChange,
}: FormFilterDivisionsProps) {
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
  const [isFiltersOpen, setIsFiltersOpen] = useState<boolean>(false)
  const activeFilterCount = countActiveFilters(values)
  const numberedParliaments = parliaments.filter(
    (parliament) => !isWholeLegislativeAssembly(parliament)
  )
  const wholeLegislativeAssemblies = parliaments.filter(
    isWholeLegislativeAssembly
  )

  function closeFilters() {
    setIsFiltersOpen(false)
  }

  function changeTitle(event: ChangeEvent<HTMLInputElement>) {
    onChange({ ...values, title: event.target.value })
  }

  function changeParliament(parliament: string) {
    onChange({ ...values, parliament })
  }

  function changeNoes(noes: string) {
    onChange({ ...values, noes })
  }

  const titleField = (
    <div className="flex w-full max-w-md flex-col gap-2">
      <Label htmlFor={DIVISIONS_WORDS_INPUT_ID}>
        Title or words in the debate
      </Label>
      <Input
        id={DIVISIONS_WORDS_INPUT_ID}
        value={values.title}
        maxLength={SEARCH_WORDS_MAX_LENGTH}
        onChange={changeTitle}
      />
    </div>
  )

  const parliamentField = (
    <div className="flex w-full flex-col gap-2 sm:w-64">
      <Label htmlFor="filter-divisions-parliament">Parliament</Label>
      <Select value={values.parliament} onValueChange={changeParliament}>
        <SelectTrigger id="filter-divisions-parliament" className="w-full">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={FILTER_ALL}>All Parliaments</SelectItem>
          {numberedParliaments.map(renderParliamentOption)}
          {legislativeAssemblies.map((legislativeAssembly) => (
            <SelectItem
              key={legislativeAssembly.election_year}
              value={formatLegislativeAssemblyOption(
                legislativeAssembly.election_year
              )}
            >
              {formatLegislativeAssembly(legislativeAssembly)}
            </SelectItem>
          ))}
          {wholeLegislativeAssemblies.map(renderParliamentOption)}
        </SelectContent>
      </Select>
    </div>
  )

  // Only a counted vote has Noes
  const noesField = tab === undefined && (
    <div className="flex w-full flex-col gap-2 sm:w-56">
      <Label htmlFor="filter-divisions-noes">Noes</Label>
      <Select value={values.noes} onValueChange={changeNoes}>
        <SelectTrigger id="filter-divisions-noes" className="w-full">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value={FILTER_ALL}>All votes</SelectItem>
          <SelectItem value={DivisionCountFilter.WITH}>With Noes</SelectItem>
          <SelectItem value={DivisionCountFilter.WITHOUT}>
            Without Noes
          </SelectItem>
        </SelectContent>
      </Select>
    </div>
  )

  const filtersButtonLabel =
    activeFilterCount === 0 ? 'Filters' : `Filters, ${activeFilterCount} active`

  return (
    <div
      role="search"
      aria-label="Recorded vote filters"
      className="flex flex-col gap-4"
    >
      {titleField}
      {isPhone ? (
        <div className="flex w-full items-center gap-2">
          <Sheet open={isFiltersOpen} onOpenChange={setIsFiltersOpen}>
            <SheetTrigger asChild>
              <Button
                type="button"
                variant="outline"
                className="flex-1"
                aria-label={filtersButtonLabel}
              >
                Filters
                {activeFilterCount > 0 && (
                  <Badge variant="secondary">{activeFilterCount}</Badge>
                )}
              </Button>
            </SheetTrigger>
            <SheetContent side="bottom" className="max-h-[90dvh]">
              <SheetHeader>
                <SheetTitle>Filters</SheetTitle>
                <SheetDescription hidden />
              </SheetHeader>
              <div className="flex flex-col gap-4 overflow-y-auto px-4">
                {parliamentField}
                {noesField}
              </div>
              <SheetFooter>
                <Button type="button" onClick={closeFilters}>
                  Show results
                </Button>
              </SheetFooter>
            </SheetContent>
          </Sheet>
          <Button variant="outline" className="flex-1" asChild>
            <Link to="/divisions" search={{ votes: tab }}>
              Clear filters
            </Link>
          </Button>
        </div>
      ) : (
        <div className="flex flex-wrap items-end gap-4">
          {parliamentField}
          {noesField}
          <Button variant="outline" asChild>
            <Link to="/divisions" search={{ votes: tab }}>
              Clear filters
            </Link>
          </Button>
        </div>
      )}
    </div>
  )
}
