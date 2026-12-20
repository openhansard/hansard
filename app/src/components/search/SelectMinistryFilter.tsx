import { useGetAllMinistries } from '@/api/offices/getAllMinistries'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Spinner } from '@/components/ui/spinner'
import { FILTER_ALL } from '@/constants/constants'
import { FORMER_LABEL } from '@/constants/ministries/constants'
import { MINISTRY_NAME_FALLBACK } from '@/constants/search/constants'
import { getMinistryName } from '@/lib/utils'
import { TriangleAlert } from 'lucide-react'

const ANY_MINISTRY_LABEL = 'Any ministry'

interface SelectMinistryFilterProps {
  id: string
  value: string | undefined
  onChange: (ministrySlug: string) => void
}

// NOTE: Ministry lists 23 ministries, about as many as Parliament's 19, so it is a select like Parliament on every screen rather than a list with a search box. Royce's ruling of 20 Dec 2026.
export function SelectMinistryFilter({
  id,
  value,
  onChange,
}: SelectMinistryFilterProps) {
  const ministries = useGetAllMinistries({})
  const currentMinistries = (ministries.data?.ministries ?? []).filter(
    (ministry) => ministry.is_ministry_with_questions
  )
  const formerMinistries = (ministries.data?.former_ministries ?? []).filter(
    (ministry) => ministry.is_ministry_with_questions
  )

  function getTriggerLabel(): string {
    if (value === undefined) return ANY_MINISTRY_LABEL
    if (ministries.isLoading) return 'Loading…'
    return getMinistryName(ministries.data, value) ?? MINISTRY_NAME_FALLBACK
  }

  function changeMinistry(ministrySlug: string) {
    onChange(ministrySlug === FILTER_ALL ? '' : ministrySlug)
  }

  return (
    <Select value={value ?? FILTER_ALL} onValueChange={changeMinistry}>
      <SelectTrigger id={id} className="w-full">
        <SelectValue>{getTriggerLabel()}</SelectValue>
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={FILTER_ALL}>{ANY_MINISTRY_LABEL}</SelectItem>
        {currentMinistries.map((ministry) => (
          <SelectItem key={ministry.slug} value={ministry.slug}>
            {ministry.name}
          </SelectItem>
        ))}
        {formerMinistries.map((ministry) => (
          <SelectItem key={ministry.slug} value={ministry.slug}>
            <span className="flex flex-col">
              {ministry.name}
              <span className="text-muted-foreground text-xs">
                {FORMER_LABEL}
              </span>
            </span>
          </SelectItem>
        ))}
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
      </SelectContent>
    </Select>
  )
}
