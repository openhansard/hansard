import { useGetAllPersons } from '@/api/people/getAllPersons'
import { BadgeCurrentConstituency } from '@/components/search/BadgeCurrentConstituency'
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
import { useListOpenedAtTop } from '@/hooks/useListOpenedAtTop'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { useReturnInEmptyBox } from '@/hooks/useReturnInEmptyBox'
import {
  getConstituencies,
  getConstituencyMatches,
  getSeatTypes,
} from '@/lib/constituency'
import { formatParliamentRange } from '@/lib/format'
import { filterConstituenciesByMembership } from '@/lib/membershipFilter'
import { cn, formatCount } from '@/lib/utils'
import type { MembershipFilters } from '@/types/search/interfaces'
import { ChevronDown, TriangleAlert } from 'lucide-react'
import type { KeyboardEvent } from 'react'
import { useState } from 'react'

const ANY_CONSTITUENCY_LABEL = 'Any constituency'

interface PopoverConstituencyFilterProps {
  id: string
  value: string
  filters: MembershipFilters
  isSeatTypeListed: boolean
  onChange: (constituency: string) => void
}

export function PopoverConstituencyFilter({
  id,
  value,
  filters,
  isSeatTypeListed,
  onChange,
}: PopoverConstituencyFilterProps) {
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const [typedName, setTypedName] = useState<string>('')
  const { ignoreReturnInEmptyBox, forgetRowMove } =
    useReturnInEmptyBox(typedName)
  const { listRef, scrollListToTopOnOpen } = useListOpenedAtTop()
  const persons = useGetAllPersons({})
  const allPersons = persons.data?.persons ?? []
  const allConstituencies = isSeatTypeListed
    ? [...getSeatTypes(allPersons), ...getConstituencies(allPersons)]
    : getConstituencies(allPersons)
  const listedConstituencies = filterConstituenciesByMembership(
    allConstituencies,
    allPersons,
    filters
  )
  const matches = getConstituencyMatches(typedName, listedConstituencies)
  const noMatchesLine =
    typedName.trim() === ''
      ? 'No constituencies match the other filters'
      : listedConstituencies.length < allConstituencies.length
        ? 'No constituencies match this name and the other filters'
        : 'No constituencies match this name'
  const emptyLine =
    persons.isSuccess && matches.length === 0 ? `${noMatchesLine}.` : null
  const isAnyConstituencyListed = typedName.trim() === ''
  const chosenRowValue = value === '' ? ANY_CONSTITUENCY_LABEL : value
  const listedParliamentNumbers = listedConstituencies.flatMap(
    (constituency) => constituency.parliamentNumbers
  )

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

  function chooseConstituency(constituency: string) {
    changeOpen(false)
    onChange(constituency)
  }

  function chooseAnyConstituency() {
    chooseConstituency('')
  }

  function renderAnnouncement() {
    if (!persons.isSuccess) return ''
    if (matches.length === 0) return noMatchesLine
    return formatCount(
      matches.length,
      'constituency matches',
      'constituencies match'
    )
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
      <span className={cn('truncate', value === '' && 'text-muted-foreground')}>
        {value === '' ? ANY_CONSTITUENCY_LABEL : value}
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
        aria-label="Constituency name"
        value={typedName}
        onValueChange={changeTypedName}
      />
      <CommandList ref={listRef}>
        {isAnyConstituencyListed && (
          <CommandItem
            value={ANY_CONSTITUENCY_LABEL}
            onSelect={chooseAnyConstituency}
            className="flex-col items-start gap-0 pr-8"
          >
            <span>{ANY_CONSTITUENCY_LABEL}</span>
            {listedParliamentNumbers.length > 0 && (
              <span className="text-muted-foreground text-xs">
                {formatParliamentRange(listedParliamentNumbers)}
              </span>
            )}
            {value === '' && <IconChosenRow />}
          </CommandItem>
        )}
        {matches.map((constituency) => (
          <CommandItem
            key={constituency.name}
            value={constituency.name}
            onSelect={chooseConstituency}
            className="flex-col items-start gap-0 pr-8"
          >
            <span className="flex items-center gap-2">
              {constituency.name}
              {constituency.isCurrent && <BadgeCurrentConstituency />}
            </span>
            <span className="text-muted-foreground text-xs">
              {formatParliamentRange(constituency.parliamentNumbers)}
            </span>
            {constituency.name === value && <IconChosenRow />}
          </CommandItem>
        ))}
      </CommandList>
      {emptyLine !== null && (
        <p className="text-muted-foreground p-3 text-sm">{emptyLine}</p>
      )}
      {persons.isLoading && (
        <div className="flex items-center gap-2 p-3 text-sm">
          <Spinner />
          Loading constituencies…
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
            Couldn&apos;t load constituencies. Reload the page to try again.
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
      title="Constituency"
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
