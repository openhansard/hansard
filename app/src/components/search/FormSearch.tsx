import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { useGetAllPersons } from '@/api/people/getAllPersons'
import { TextConstituencyHint } from '@/components/people/TextConstituencyHint'
import { FormSearchSort } from '@/components/search/FormSearchSort'
import { PopoverConstituencyFilter } from '@/components/search/PopoverConstituencyFilter'
import { PopoverFieldHint } from '@/components/search/PopoverFieldHint'
import { PopoverPersonFilter } from '@/components/search/PopoverPersonFilter'
import { SelectMinistryFilter } from '@/components/search/SelectMinistryFilter'
import { TextSearchHelp } from '@/components/search/TextSearchHelp'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectGroup,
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
  LOWEST_PERSON_ID,
  PHONE_MEDIA_QUERY,
  POPOVER_FILTER_LABEL_CLASS_NAME,
} from '@/constants/constants'
import {
  REPORT_TYPE_GROUPS,
  SEARCH_REPORT_TYPE_LABELS,
} from '@/constants/reports/constants'
import { ReportType, ReportTypeGroup } from '@/constants/reports/enums'
import {
  FIRST_SITTING_DATE,
  SEARCH_DATE_OUT_OF_RANGE_ERROR,
  SEARCH_FORM_ID,
  SEARCH_WORDS_INPUT_ID,
  SEARCH_WORDS_MAX_LENGTH,
  SEARCH_WORDS_TOO_LONG_ERROR,
} from '@/constants/search/constants'
import { SearchSort } from '@/constants/search/enums'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import {
  formatLegislativeAssembly,
  formatParliamentOption,
  getToday,
} from '@/lib/format'
import {
  findLegislativeAssembly,
  findLegislativeAssemblyByDateRange,
  formatLegislativeAssemblyOption,
  parseLegislativeAssemblyOption,
} from '@/lib/legislativeAssemblies'
import {
  filterLegislativeAssembliesByMembership,
  filterParliamentsByMembership,
} from '@/lib/membershipFilter'
import { getSearchDateError } from '@/lib/searchQuery'
import { getSortWithoutWords } from '@/lib/utils'
import type { MembershipFilters } from '@/types/search/interfaces'
import { zodResolver } from '@hookform/resolvers/zod'
import { CircleHelp, Info } from 'lucide-react'
import { useEffect, useEffectEvent, useRef, useState } from 'react'
import {
  Controller,
  type FieldErrors,
  useForm,
  useWatch,
} from 'react-hook-form'
import { z } from 'zod'

const formSchema = z
  .object({
    q: z
      .string()
      .refine((value) => value.trim().length <= SEARCH_WORDS_MAX_LENGTH, {
        error: SEARCH_WORDS_TOO_LONG_ERROR,
      }),
    parliament: z.string(),
    type: z.union([
      z.literal(FILTER_ALL),
      z.enum(ReportTypeGroup),
      z.enum(ReportType),
    ]),
    from: z
      .string()
      .refine((value) => getSearchDateError(value, getToday()) === undefined, {
        error: SEARCH_DATE_OUT_OF_RANGE_ERROR,
      }),
    to: z
      .string()
      .refine((value) => getSearchDateError(value, getToday()) === undefined, {
        error: SEARCH_DATE_OUT_OF_RANGE_ERROR,
      }),
    person: z.number().int().min(LOWEST_PERSON_ID).nullable(),
    constituency: z.string(),
    ministry: z.string(),
    act: z.string(),
    sort: z.enum(SearchSort),
  })
  .refine(
    (values) =>
      values.q.trim() !== '' ||
      values.parliament !== FILTER_ALL ||
      values.type !== FILTER_ALL ||
      values.from !== '' ||
      values.to !== '' ||
      values.person !== null ||
      values.constituency.trim() !== '' ||
      values.ministry !== '' ||
      values.act !== '',
    { error: 'Enter search words or choose a filter.', path: ['q'] }
  )

const FILTERS_SHEET_FIELD_NAMES = [
  'person',
  'constituency',
  'ministry',
  'parliament',
  'type',
  'from',
  'to',
] as const

function countActiveFilters(values: FormSearchValues): number {
  return [
    values.parliament !== FILTER_ALL,
    values.type !== FILTER_ALL,
    values.from !== '',
    values.to !== '',
    values.person !== null,
    values.constituency.trim() !== '',
    values.ministry !== '',
  ].filter(Boolean).length
}

export type FormSearchValues = z.infer<typeof formSchema>

interface FormSearchProps {
  defaultValues: FormSearchValues
  parliaments: ParliamentData[]
  legislativeAssemblies: LegislativeAssemblyData[]
  onSubmit: (values: FormSearchValues) => void
}

export function FormSearch({
  defaultValues,
  parliaments,
  legislativeAssemblies,
  onSubmit,
}: FormSearchProps) {
  const {
    register,
    control,
    setValue,
    getValues,
    resetField,
    reset,
    handleSubmit,
    formState: { errors },
  } = useForm<FormSearchValues>({
    resolver: zodResolver(formSchema),
    defaultValues,
    values: defaultValues,
    // NOTE: the default sort follows the list on screen, which can change when a search's lists arrive, so words typed meanwhile are kept
    resetOptions: { keepDirtyValues: true },
  })
  const searchKey = JSON.stringify({ ...defaultValues, sort: undefined })

  const showSearch = useEffectEvent(() =>
    reset(defaultValues, { keepDirtyValues: false, keepFieldsRef: true })
  )

  // NOTE: what was typed belongs to one search, so a new one, by Back, a link or a removed chip, puts its own values in every field
  useEffect(
    function clearTypedValuesOnNewSearch() {
      showSearch()
    },
    [searchKey]
  )

  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
  const [isFiltersOpen, setIsFiltersOpen] = useState<boolean>(false)
  const [isInvalidSubmit, setIsInvalidSubmit] = useState<boolean>(false)
  const wordsInputRef = useRef<HTMLDivElement>(null)
  const activeFilterCount = countActiveFilters(defaultValues)
  const hasWords = useWatch({ control, name: 'q' }).trim() !== ''
  const parliament = useWatch({ control, name: 'parliament' })
  const from = useWatch({ control, name: 'from' })
  const to = useWatch({ control, name: 'to' })
  const personId = useWatch({ control, name: 'person' })
  const constituency = useWatch({ control, name: 'constituency' })
  const membershipFilters: MembershipFilters = {
    parliamentNumber:
      parliament === FILTER_ALL ? undefined : Number(parliament),
    personId: personId ?? undefined,
    constituency: constituency.trim(),
  }
  const persons = useGetAllPersons({})
  const selectedLegislativeAssembly =
    parliament === FILTER_ALL
      ? findLegislativeAssemblyByDateRange(legislativeAssemblies, from, to)
      : undefined
  const parliamentFieldValue =
    selectedLegislativeAssembly === undefined
      ? parliament
      : formatLegislativeAssemblyOption(
          selectedLegislativeAssembly.election_year
        )
  const matchedParliaments =
    persons.data === undefined
      ? parliaments
      : filterParliamentsByMembership(
          parliaments,
          persons.data.persons,
          membershipFilters
        )
  const listedParliaments = matchedParliaments
    .filter(
      (listedParliament) =>
        listedParliament.parliament_number !==
          LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER ||
        parliament === String(LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER)
    )
    .sort((first, second) => second.parliament_number - first.parliament_number)
  const matchedLegislativeAssemblies =
    persons.data === undefined
      ? legislativeAssemblies
      : filterLegislativeAssembliesByMembership(
          legislativeAssemblies,
          persons.data.persons,
          membershipFilters
        )
  const listedLegislativeAssemblies = legislativeAssemblies
    .filter(
      (legislativeAssembly) =>
        legislativeAssembly === selectedLegislativeAssembly ||
        matchedLegislativeAssemblies.includes(legislativeAssembly)
    )
    .sort((first, second) => second.election_year - first.election_year)

  function choosePersonInSheet(personId: number | undefined) {
    setValue('person', personId ?? null)
  }

  function closeFilters() {
    setIsFiltersOpen(false)
  }

  function changeFiltersOpen(isNextOpen: boolean) {
    if (!isNextOpen) {
      for (const name of FILTERS_SHEET_FIELD_NAMES) resetField(name)
    }
    setIsFiltersOpen(isNextOpen)
  }

  function isClearingLastFilter(invalidFields: FieldErrors<FormSearchValues>) {
    const isWordsOrFilterErrorOnly =
      Object.keys(invalidFields).length === 1 && invalidFields.q !== undefined
    return (
      isWordsOrFilterErrorOnly &&
      getValues('q').trim() === '' &&
      defaultValues.q.trim() === '' &&
      activeFilterCount > 0
    )
  }

  function submitClearedSearch(invalidFields: FieldErrors<FormSearchValues>) {
    if (isClearingLastFilter(invalidFields)) submitSearch(getValues())
  }

  function closeFiltersOnInvalidSubmit(
    invalidFields: FieldErrors<FormSearchValues>
  ) {
    if (isClearingLastFilter(invalidFields)) {
      submitSearch(getValues())
      return
    }
    if (invalidFields.from || invalidFields.to) return
    setIsInvalidSubmit(true)
    closeFilters()
  }

  function focusWordsAfterInvalidSubmit(event: Event) {
    if (!isInvalidSubmit) return
    setIsInvalidSubmit(false)
    event.preventDefault()
    document.getElementById(SEARCH_WORDS_INPUT_ID)?.focus()
  }

  function choosePerson(personId: number | undefined) {
    setValue('person', personId ?? null)
    void handleSubmit(submitSearch, submitClearedSearch)()
  }

  function chooseConstituencyInSheet(constituency: string) {
    setValue('constituency', constituency)
  }

  function chooseConstituency(constituency: string) {
    setValue('constituency', constituency)
    void handleSubmit(submitSearch, submitClearedSearch)()
  }

  function chooseMinistryInSheet(ministry: string) {
    setValue('ministry', ministry)
  }

  function chooseMinistry(ministry: string) {
    setValue('ministry', ministry)
    void handleSubmit(submitSearch, submitClearedSearch)()
  }

  function applyFiltersOnDesktop() {
    if (isPhone) return
    void handleSubmit(submitSearch, submitClearedSearch)()
  }

  function changeParliament(parliament: string) {
    const electionYear = parseLegislativeAssemblyOption(parliament)
    const chosenLegislativeAssembly =
      electionYear === undefined
        ? undefined
        : findLegislativeAssembly(legislativeAssemblies, electionYear)
    if (chosenLegislativeAssembly !== undefined) {
      setValue('parliament', FILTER_ALL)
      setValue('from', chosenLegislativeAssembly.first_sitting_date)
      setValue('to', chosenLegislativeAssembly.last_sitting_date)
    } else {
      if (selectedLegislativeAssembly !== undefined) {
        setValue('from', '')
        setValue('to', '')
      }
      setValue('parliament', parliament)
    }
    applyFiltersOnDesktop()
  }

  function changeType(type: string) {
    setValue('type', type as FormSearchValues['type'])
    applyFiltersOnDesktop()
  }

  function changeSort(sort: string) {
    setValue('sort', sort as SearchSort)
    applyFiltersOnDesktop()
  }

  function applyChangedDatesOnDesktop() {
    const { from, to } = getValues()
    if (from === defaultValues.from && to === defaultValues.to) return
    applyFiltersOnDesktop()
  }

  function submitSearch(values: FormSearchValues) {
    closeFilters()
    onSubmit(
      values.q.trim() === ''
        ? { ...values, sort: getSortWithoutWords(values.sort) }
        : values
    )
  }

  const wordsErrorId = `${SEARCH_WORDS_INPUT_ID}-error`

  const wordsField = (
    <div className="flex flex-1 flex-col gap-2">
      <div className="flex h-6 items-center gap-1">
        <Label htmlFor={SEARCH_WORDS_INPUT_ID}>Search words</Label>
        <PopoverFieldHint
          icon={CircleHelp}
          label="Search tips"
          hint={<TextSearchHelp />}
          anchorRef={wordsInputRef}
        />
      </div>
      <div ref={wordsInputRef}>
        <Input
          id={SEARCH_WORDS_INPUT_ID}
          type="search"
          aria-invalid={errors.q ? true : undefined}
          aria-describedby={errors.q ? wordsErrorId : undefined}
          {...register('q')}
        />
      </div>
      {errors.q && (
        <p id={wordsErrorId} className="text-destructive text-sm">
          {errors.q.message}
        </p>
      )}
    </div>
  )

  function renderPersonField(onChange: (personId: number | undefined) => void) {
    return (
      <div className="flex w-full flex-col gap-2 md:w-72">
        <div className="flex h-6 items-center">
          <Label
            htmlFor="search-person"
            className={POPOVER_FILTER_LABEL_CLASS_NAME}
          >
            Person
          </Label>
        </div>
        <Controller
          control={control}
          name="person"
          render={({ field }) => (
            <PopoverPersonFilter
              id="search-person"
              value={field.value ?? undefined}
              filters={membershipFilters}
              onChange={onChange}
            />
          )}
        />
      </div>
    )
  }

  function renderConstituencyField(onChange: (constituency: string) => void) {
    return (
      <div className="flex w-full flex-col gap-2 md:w-56">
        <div className="flex h-6 items-center gap-1">
          <Label
            htmlFor="search-constituency"
            className={POPOVER_FILTER_LABEL_CLASS_NAME}
          >
            Constituency
          </Label>
          <PopoverFieldHint
            icon={Info}
            label="Constituency boundaries"
            hint={<TextConstituencyHint />}
          />
        </div>
        <Controller
          control={control}
          name="constituency"
          render={({ field }) => (
            <PopoverConstituencyFilter
              id="search-constituency"
              value={field.value}
              filters={membershipFilters}
              isSeatTypeListed={false}
              onChange={onChange}
            />
          )}
        />
      </div>
    )
  }

  function renderMinistryField(onChange: (ministry: string) => void) {
    return (
      <div className="flex w-full flex-col gap-2 md:w-56">
        <div className="flex h-6 items-center">
          <Label htmlFor="search-ministry">Ministry</Label>
        </div>
        <Controller
          control={control}
          name="ministry"
          render={({ field }) => (
            <SelectMinistryFilter
              id="search-ministry"
              value={field.value === '' ? undefined : field.value}
              onChange={onChange}
            />
          )}
        />
      </div>
    )
  }

  const parliamentField = (
    <div className="flex w-full flex-col gap-2 sm:w-72">
      <Label htmlFor="search-parliament">Parliament</Label>
      <Controller
        control={control}
        name="parliament"
        render={({ field }) => (
          <Select value={parliamentFieldValue} onValueChange={changeParliament}>
            <SelectTrigger
              ref={field.ref}
              id="search-parliament"
              className="w-full"
              onBlur={field.onBlur}
            >
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={FILTER_ALL}>All Parliaments</SelectItem>
              {listedParliaments.map((parliament) => (
                <SelectItem
                  key={parliament.parliament_number}
                  value={String(parliament.parliament_number)}
                >
                  {formatParliamentOption(parliament)}
                </SelectItem>
              ))}
              {listedLegislativeAssemblies.map((legislativeAssembly) => (
                <SelectItem
                  key={legislativeAssembly.election_year}
                  value={formatLegislativeAssemblyOption(
                    legislativeAssembly.election_year
                  )}
                >
                  {formatLegislativeAssembly(legislativeAssembly)}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        )}
      />
    </div>
  )

  const typeField = (
    <div className="flex w-full flex-col gap-2 sm:w-56">
      <Label htmlFor="search-type">Type</Label>
      <Controller
        control={control}
        name="type"
        render={({ field }) => (
          <Select value={field.value} onValueChange={changeType}>
            <SelectTrigger
              ref={field.ref}
              id="search-type"
              className="w-full"
              onBlur={field.onBlur}
            >
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={FILTER_ALL}>All types</SelectItem>
              {REPORT_TYPE_GROUPS.map(({ group, heading, reportTypes }) => (
                <SelectGroup key={group} aria-label={heading}>
                  <SelectItem value={group}>
                    {SEARCH_REPORT_TYPE_LABELS[group]}
                  </SelectItem>
                  {reportTypes.map((reportType) => (
                    <SelectItem
                      key={reportType}
                      value={reportType}
                      className="pl-6"
                    >
                      {SEARCH_REPORT_TYPE_LABELS[reportType]}
                    </SelectItem>
                  ))}
                </SelectGroup>
              ))}
            </SelectContent>
          </Select>
        )}
      />
    </div>
  )

  const fromField = (
    <div className="flex w-full flex-col gap-2 sm:w-44">
      <Label htmlFor="search-from">From</Label>
      <Input
        id="search-from"
        type="date"
        className="appearance-none [&::-webkit-date-and-time-value]:text-left"
        min={FIRST_SITTING_DATE}
        max={getToday()}
        aria-invalid={errors.from ? true : undefined}
        aria-describedby={errors.from ? 'search-from-error' : undefined}
        form={SEARCH_FORM_ID}
        {...register('from', { onBlur: applyChangedDatesOnDesktop })}
      />
      {errors.from && (
        <p id="search-from-error" className="text-destructive text-sm">
          {errors.from.message}
        </p>
      )}
    </div>
  )

  const toField = (
    <div className="flex w-full flex-col gap-2 sm:w-44">
      <Label htmlFor="search-to">To</Label>
      <Input
        id="search-to"
        type="date"
        className="appearance-none [&::-webkit-date-and-time-value]:text-left"
        min={FIRST_SITTING_DATE}
        max={getToday()}
        aria-invalid={errors.to ? true : undefined}
        aria-describedby={errors.to ? 'search-to-error' : undefined}
        form={SEARCH_FORM_ID}
        {...register('to', { onBlur: applyChangedDatesOnDesktop })}
      />
      {errors.to && (
        <p id="search-to-error" className="text-destructive text-sm">
          {errors.to.message}
        </p>
      )}
    </div>
  )

  const sortField = (
    <Controller
      control={control}
      name="sort"
      render={({ field }) => (
        <FormSearchSort
          value={field.value}
          hasWords={hasWords}
          onChange={changeSort}
          className="w-full sm:w-44"
        />
      )}
    />
  )

  const filtersButtonLabel =
    activeFilterCount === 0 ? 'Filters' : `Filters, ${activeFilterCount} active`

  return (
    <form
      id={SEARCH_FORM_ID}
      role="search"
      aria-label="Search filters"
      onSubmit={handleSubmit(submitSearch, closeFiltersOnInvalidSubmit)}
      noValidate
      className="flex flex-wrap items-end gap-4"
    >
      {isPhone ? (
        <>
          {wordsField}
          <div className="flex w-full items-center gap-2">
            <Button type="submit" variant="outline" className="flex-1">
              Search
            </Button>
            <Sheet open={isFiltersOpen} onOpenChange={changeFiltersOpen}>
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
              <SheetContent
                side="bottom"
                className="max-h-[90dvh]"
                onCloseAutoFocus={focusWordsAfterInvalidSubmit}
              >
                <SheetHeader>
                  <SheetTitle>Filters</SheetTitle>
                  <SheetDescription hidden />
                </SheetHeader>
                <div className="flex flex-col gap-4 overflow-y-auto px-4">
                  {renderPersonField(choosePersonInSheet)}
                  {renderConstituencyField(chooseConstituencyInSheet)}
                  {renderMinistryField(chooseMinistryInSheet)}
                  {parliamentField}
                  {typeField}
                  {fromField}
                  {toField}
                </div>
                <SheetFooter>
                  <Button type="submit" form={SEARCH_FORM_ID}>
                    Show results
                  </Button>
                </SheetFooter>
              </SheetContent>
            </Sheet>
          </div>
        </>
      ) : (
        <>
          <div className="flex w-full flex-col gap-4 md:flex-row md:items-start">
            {wordsField}
            {renderPersonField(choosePerson)}
            {renderConstituencyField(chooseConstituency)}
            {renderMinistryField(chooseMinistry)}
          </div>
          {parliamentField}
          {typeField}
          {fromField}
          {toField}
          {sortField}
          <Button type="submit" variant="outline">
            Search
          </Button>
        </>
      )}
    </form>
  )
}
