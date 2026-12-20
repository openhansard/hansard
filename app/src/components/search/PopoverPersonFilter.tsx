import { useGetAllPersons } from '@/api/people/getAllPersons'
import { useGetPerson } from '@/api/people/getPerson'
import { BadgeSittingMember } from '@/components/people/BadgeSittingMember'
import { IconChosenRow } from '@/components/search/IconChosenRow'
import { SheetFilterList } from '@/components/search/SheetFilterList'
import { Button } from '@/components/ui/button'
import {
  Command,
  CommandInput,
  CommandItem,
  CommandList,
} from '@/components/ui/command'
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover'
import { Spinner } from '@/components/ui/spinner'
import { ARROW_DOWN_KEY, PHONE_MEDIA_QUERY } from '@/constants/constants'
import { NO_PERSON_ID } from '@/constants/search/constants'
import { useListOpenedAtTop } from '@/hooks/useListOpenedAtTop'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { useReturnInEmptyBox } from '@/hooks/useReturnInEmptyBox'
import { formatMembershipSummary } from '@/lib/format'
import { filterPersonsByMembership } from '@/lib/membershipFilter'
import { getPersonNameMatches } from '@/lib/personName'
import { cn, formatCount, isSittingMember } from '@/lib/utils'
import type { MembershipFilters } from '@/types/search/interfaces'
import { ChevronDown, TriangleAlert } from 'lucide-react'
import type { KeyboardEvent } from 'react'
import { useState } from 'react'

const ANY_PERSON_LABEL = 'Any person'

interface PopoverPersonFilterProps {
  id: string
  value: number | undefined
  filters: MembershipFilters
  onChange: (personId: number | undefined) => void
}

export function PopoverPersonFilter({
  id,
  value,
  filters,
  onChange,
}: PopoverPersonFilterProps) {
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const [typedName, setTypedName] = useState<string>('')
  const { ignoreReturnInEmptyBox, forgetRowMove } =
    useReturnInEmptyBox(typedName)
  const { listRef, scrollListToTopOnOpen } = useListOpenedAtTop()
  const persons = useGetAllPersons({})
  const chosenPerson = useGetPerson({ person_id: value ?? NO_PERSON_ID })
  const allPersons = persons.data?.persons ?? []
  const listedPersons = filterPersonsByMembership(allPersons, filters)
  const matches =
    typedName.trim() === ''
      ? listedPersons
      : getPersonNameMatches(typedName, listedPersons).map(
          ({ person }) => person
        )
  const noMatchesLine =
    typedName.trim() === ''
      ? 'No people match the other filters'
      : listedPersons.length < allPersons.length
        ? 'No people match this name and the other filters'
        : 'No people match this name'
  const emptyLine =
    persons.isSuccess && matches.length === 0 ? `${noMatchesLine}.` : null
  const isAnyPersonListed = typedName.trim() === ''
  const chosenRowValue = value === undefined ? ANY_PERSON_LABEL : String(value)

  function getTriggerLabel(): string {
    if (value === undefined) return ANY_PERSON_LABEL
    if (chosenPerson.isLoading) return 'Loading…'
    return chosenPerson.data?.canonical_name ?? ''
  }

  function changeOpen(isNextOpen: boolean) {
    setIsOpen(isNextOpen)
    setTypedName('')
    forgetRowMove()
    if (isNextOpen) scrollListToTopOnOpen()
  }

  function changeTypedName(name: string) {
    setTypedName(name)
    forgetRowMove()
  }

  function openOnArrowDown(event: KeyboardEvent<HTMLButtonElement>) {
    if (event.key !== ARROW_DOWN_KEY) return
    event.preventDefault()
    changeOpen(true)
  }

  function choosePerson(personValue: string) {
    changeOpen(false)
    onChange(Number(personValue))
  }

  function chooseAnyPerson() {
    changeOpen(false)
    onChange(undefined)
  }

  function renderAnnouncement() {
    if (!persons.isSuccess) return ''
    if (matches.length === 0) return noMatchesLine
    return formatCount(matches.length, 'person matches', 'people match')
  }

  const trigger = (
    <Button
      id={id}
      type="button"
      variant="field"
      role="combobox"
      className="w-full"
      onKeyDown={openOnArrowDown}
    >
      <span
        className={cn(
          'truncate',
          value === undefined && 'text-muted-foreground'
        )}
      >
        {getTriggerLabel()}
      </span>
      <ChevronDown aria-hidden="true" className="text-muted-foreground" />
    </Button>
  )

  const command = (
    <Command
      shouldFilter={false}
      defaultValue={chosenRowValue}
      onKeyDown={ignoreReturnInEmptyBox}
    >
      <CommandInput
        aria-label="Person name"
        value={typedName}
        onValueChange={changeTypedName}
      />
      <CommandList ref={listRef}>
        {isAnyPersonListed && (
          <CommandItem
            value={ANY_PERSON_LABEL}
            onSelect={chooseAnyPerson}
            className="pr-8"
          >
            {ANY_PERSON_LABEL}
            {value === undefined && <IconChosenRow />}
          </CommandItem>
        )}
        {matches.map((person) => (
          <CommandItem
            key={person.person_id}
            value={String(person.person_id)}
            onSelect={choosePerson}
            className="flex-col items-start gap-0 pr-8"
          >
            <span className="flex items-center gap-2">
              {person.canonical_name}
              {isSittingMember(person.memberships) && <BadgeSittingMember />}
            </span>
            <span className="text-muted-foreground text-xs">
              {formatMembershipSummary(person.memberships)}
            </span>
            {person.person_id === value && <IconChosenRow />}
          </CommandItem>
        ))}
      </CommandList>
      {emptyLine !== null && (
        <p className="text-muted-foreground p-3 text-sm">{emptyLine}</p>
      )}
      {persons.isLoading && (
        <div className="flex items-center gap-2 p-3 text-sm">
          <Spinner />
          Loading people…
        </div>
      )}
      {persons.isLoadingError && (
        <div
          role="alert"
          className="flex flex-row items-center gap-2 p-3 text-sm"
        >
          <TriangleAlert
            aria-hidden="true"
            className="text-destructive size-4"
          />
          <p className="text-destructive">
            Couldn&apos;t load people. Reload the page to try again.
          </p>
        </div>
      )}
      <p role="status" aria-live="polite" className="sr-only">
        {renderAnnouncement()}
      </p>
    </Command>
  )

  return isPhone ? (
    <SheetFilterList
      title="Person"
      trigger={trigger}
      isOpen={isOpen}
      onOpenChange={changeOpen}
    >
      {command}
    </SheetFilterList>
  ) : (
    <Popover open={isOpen} onOpenChange={changeOpen}>
      <PopoverTrigger asChild>{trigger}</PopoverTrigger>
      <PopoverContent
        align="start"
        className="w-(--radix-popover-trigger-width) min-w-72 p-0"
      >
        {command}
      </PopoverContent>
    </Popover>
  )
}
