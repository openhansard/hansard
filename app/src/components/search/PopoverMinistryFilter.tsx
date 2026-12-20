import { useGetAllMinistries } from '@/api/offices/getAllMinistries'
import { SheetFilterPage } from '@/components/search/SheetFilterPage'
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
import { FORMER_LABEL } from '@/constants/ministries/constants'
import { MINISTRY_NAME_FALLBACK } from '@/constants/search/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { cn, formatCount, getMinistryName } from '@/lib/utils'
import { ChevronDown, TriangleAlert } from 'lucide-react'
import type { KeyboardEvent } from 'react'
import { useState } from 'react'

const ANY_MINISTRY_LABEL = 'Any ministry'

interface PopoverMinistryFilterProps {
  id: string
  value: string | undefined
  onChange: (ministrySlug: string) => void
}

export function PopoverMinistryFilter({
  id,
  value,
  onChange,
}: PopoverMinistryFilterProps) {
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const [typedName, setTypedName] = useState<string>('')
  const ministries = useGetAllMinistries({})
  const currentMinistries = (ministries.data?.ministries ?? []).filter(
    (ministry) => ministry.is_ministry_with_questions
  )
  const formerMinistries = (ministries.data?.former_ministries ?? []).filter(
    (ministry) => ministry.is_ministry_with_questions
  )
  const allMinistries = [
    ...currentMinistries.map((ministry) => ({ ministry, isFormer: false })),
    ...formerMinistries.map((ministry) => ({ ministry, isFormer: true })),
  ]
  const matches =
    typedName.trim() === ''
      ? allMinistries
      : allMinistries.filter(({ ministry }) =>
          ministry.name.toLowerCase().includes(typedName.trim().toLowerCase())
        )
  const emptyLine =
    ministries.isSuccess && matches.length === 0
      ? 'No ministries match this name.'
      : null

  function getTriggerLabel(): string {
    if (value === undefined) return ANY_MINISTRY_LABEL
    if (ministries.isLoading) return 'Loading…'
    return getMinistryName(ministries.data, value) ?? MINISTRY_NAME_FALLBACK
  }

  function changeOpen(isNextOpen: boolean) {
    setIsOpen(isNextOpen)
    setTypedName('')
  }

  function openOnArrowDown(event: KeyboardEvent<HTMLButtonElement>) {
    if (event.key !== ARROW_DOWN_KEY) return
    event.preventDefault()
    changeOpen(true)
  }

  function chooseMinistry(ministrySlug: string) {
    changeOpen(false)
    onChange(ministrySlug)
  }

  function renderAnnouncement() {
    if (!ministries.isSuccess) return ''
    if (matches.length === 0) return 'No ministries match this name'
    return formatCount(matches.length, 'ministry matches', 'ministries match')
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
    <Command shouldFilter={false}>
      <CommandInput
        aria-label="Ministry name"
        value={typedName}
        onValueChange={setTypedName}
      />
      <CommandList>
        {matches.map(({ ministry, isFormer }) => (
          <CommandItem
            key={ministry.slug}
            value={ministry.slug}
            onSelect={chooseMinistry}
            className="flex-col items-start gap-0"
          >
            {ministry.name}
            {isFormer && (
              <span className="text-muted-foreground text-xs">
                {FORMER_LABEL}
              </span>
            )}
          </CommandItem>
        ))}
      </CommandList>
      {emptyLine !== null && (
        <p className="text-muted-foreground p-3 text-sm">{emptyLine}</p>
      )}
      {ministries.isLoading && (
        <div className="flex items-center gap-2 p-3 text-sm">
          <Spinner />
          Loading ministries…
        </div>
      )}
      {ministries.isLoadingError && (
        <div
          role="alert"
          className="flex flex-row items-center gap-2 p-3 text-sm"
        >
          <TriangleAlert
            aria-hidden="true"
            className="text-destructive size-4"
          />
          <p className="text-destructive">
            Couldn&apos;t load ministries. Reload the page to try again.
          </p>
        </div>
      )}
      <p role="status" aria-live="polite" className="sr-only">
        {renderAnnouncement()}
      </p>
    </Command>
  )

  return isPhone ? (
    <SheetFilterPage
      title="Ministry"
      trigger={trigger}
      isOpen={isOpen}
      onOpenChange={changeOpen}
    >
      {command}
    </SheetFilterPage>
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
