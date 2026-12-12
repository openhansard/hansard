import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { useGetAllPersons } from '@/api/people/getAllPersons'
import { TextConstituencyHint } from '@/components/people/TextConstituencyHint'
import { FormSearchSort } from '@/components/search/FormSearchSort'
import { PopoverConstituencyFilter } from '@/components/search/PopoverConstituencyFilter'
import { PopoverFieldHint } from '@/components/search/PopoverFieldHint'
import { PopoverMinistryFilter } from '@/components/search/PopoverMinistryFilter'
import { PopoverPersonFilter } from '@/components/search/PopoverPersonFilter'
import { TextSearchHelp } from '@/components/search/TextSearchHelp'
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
  LOWEST_PERSON_ID,
  PHONE_MEDIA_QUERY,
  POPOVER_FILTER_LABEL_CLASS_NAME,
} from '@/constants/constants'
import { REPORT_TYPE_DROPDOWN_OPTIONS } from '@/constants/reports/constants'
import { ReportType } from '@/constants/reports/enums'
import {
  FIRST_SITTING_DATE,
  QUESTION_PART_DROPDOWN_OPTIONS,
  SEARCH_DATE_OUT_OF_RANGE_ERROR,
  SEARCH_FORM_ID,
  SEARCH_WORDS_INPUT_ID,
  SEARCH_WORDS_MAX_LENGTH,
  SEARCH_WORDS_TOO_LONG_ERROR,
} from '@/constants/search/constants'
import { QuestionPart, SearchSort } from '@/constants/search/enums'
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
import { useRef, useState } from 'react'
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
    type: z.union([z.literal(FILTER_ALL), z.enum(ReportType)]),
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
    part: z.union([z.literal(FILTER_ALL), z.enum(QuestionPart)]),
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
      values.part !== FILTER_ALL ||
      values.constituency.trim() !== '' ||
      values.ministry !== '' ||
      values.act !== '',
    { error: 'Enter search words or choose a filter.', path: ['q'] }
  )

function countActiveFilters(values: FormSearchValues): number {
  return [
    values.parliament !== FILTER_ALL,
    values.type !== FILTER_ALL,
    values.from !== '',
    values.to !== '',
    values.person !== null,
    values.part !== FILTER_ALL,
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
    handleSubmit,
    formState: { errors },
  } = useForm<FormSearchValues>({
    resolver: zodResolver(formSchema),
    defaultValues,
    values: defaultValues,
  })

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
  const listedParliaments = matchedParliaments.filter(
    (listedParliament) =>
      listedParliament.parliament_number !==
        LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER ||
      parliament === String(LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER)
  )
  const matchedLegislativeAssemblies =
    persons.data === undefined
      ? legislativeAssemblies
      : filterLegislativeAssembliesByMembership(
          legislativeAssemblies,
          persons.data.persons,
          membershipFilters
        )
  const listedLegislativeAssemblies = legislativeAssemblies.filter(
    (legislativeAssembly) =>
      legislativeAssembly === selectedLegislativeAssembly ||
      matchedLegislativeAssemblies.includes(legislativeAssembly)
  )

  function choosePersonInSheet(personId: number) {
    setValue('person', personId)
  }

  function closeFilters() {
    setIsFiltersOpen(false)
  }

  function closeFiltersOnInvalidSubmit(
    invalidFields: FieldErrors<FormSearchValues>
  ) {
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

  function choosePerson(personId: number) {
    setValue('person', personId)
    void handleSubmit(submitSearch)()
  }

  function chooseConstituencyInSheet(constituency: string) {
    setValue('constituency', constituency)
  }

  function chooseConstituency(constituency: string) {
    setValue('constituency', constituency)
    void handleSubmit(submitSearch)()
  }

  function chooseMinistryInSheet(ministry: string) {
    setValue('ministry', ministry)
  }

  function chooseMinistry(ministry: string) {
    setValue('ministry', ministry)
    void handleSubmit(submitSearch)()
  }

  function applyFiltersOnDesktop() {
    if (isPhone) return
    void handleSubmit(submitSearch)()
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

  function changeQuestionPart(part: string) {
    setValue('part', part as FormSearchValues['part'])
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

  function renderPersonField(onChange: (personId: number) => void) {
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
              canChooseAnyConstituency={false}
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
          <Label
            htmlFor="search-ministry"
            className={POPOVER_FILTER_LABEL_CLASS_NAME}
          >
            Ministry
          </Label>
        </div>
        <Controller
          control={control}
          name="ministry"
          render={({ field }) => (
            <PopoverMinistryFilter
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
              {listedParliaments.map((parliament) => (
                <SelectItem
                  key={parliament.parliament_number}
                  value={String(parliament.parliament_number)}
                >
                  {formatParliamentOption(parliament)}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        )}
      />
    </div>
  )

  const questionPartField = (
    <div className="flex w-full flex-col gap-2 md:w-56">
      <div className="flex h-6 items-center">
        <Label htmlFor="search-question-part">Question part</Label>
      </div>
      <Controller
        control={control}
        name="part"
        render={({ field }) => (
          <Select value={field.value} onValueChange={changeQuestionPart}>
            <SelectTrigger
              ref={field.ref}
              id="search-question-part"
              className="w-full"
              onBlur={field.onBlur}
            >
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={FILTER_ALL}>Any part</SelectItem>
              {QUESTION_PART_DROPDOWN_OPTIONS.map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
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
              {REPORT_TYPE_DROPDOWN_OPTIONS.map((option) => (
                <SelectItem key={option.value} value={option.value}>
                  {option.label}
                </SelectItem>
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
                  {questionPartField}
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
            {questionPartField}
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
