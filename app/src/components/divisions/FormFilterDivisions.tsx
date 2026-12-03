import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { FILTER_ALL } from '@/constants/constants'
import { DivisionCountFilter } from '@/constants/divisions/enums'
import { formatParliamentOption } from '@/lib/format'
import { Link } from '@tanstack/react-router'

export interface FormFilterDivisionsValues {
  parliament: string
  noes: string
  abstentions: string
}

interface FormFilterDivisionsProps {
  values: FormFilterDivisionsValues
  parliaments: ParliamentData[]
  onChange: (values: FormFilterDivisionsValues) => void
}

export function FormFilterDivisions({
  values,
  parliaments,
  onChange,
}: FormFilterDivisionsProps) {
  function changeParliament(parliament: string) {
    onChange({ ...values, parliament })
  }

  function changeNoes(noes: string) {
    onChange({ ...values, noes })
  }

  function changeAbstentions(abstentions: string) {
    onChange({ ...values, abstentions })
  }

  return (
    <div
      role="search"
      aria-label="Division filters"
      className="flex flex-wrap items-end gap-4"
    >
      <div className="flex w-full flex-col gap-2 sm:w-72">
        <Label htmlFor="filter-divisions-parliament">Parliament</Label>
        <Select value={values.parliament} onValueChange={changeParliament}>
          <SelectTrigger id="filter-divisions-parliament" className="w-full">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={FILTER_ALL}>All Parliaments</SelectItem>
            {parliaments.map((parliament) => (
              <SelectItem
                key={parliament.parliament_number}
                value={String(parliament.parliament_number)}
              >
                {formatParliamentOption(parliament)}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>
      <div className="flex w-full flex-col gap-2 sm:w-56">
        <Label htmlFor="filter-divisions-noes">Noes</Label>
        <Select value={values.noes} onValueChange={changeNoes}>
          <SelectTrigger id="filter-divisions-noes" className="w-full">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={FILTER_ALL}>All divisions</SelectItem>
            <SelectItem value={DivisionCountFilter.WITH}>With Noes</SelectItem>
            <SelectItem value={DivisionCountFilter.WITHOUT}>
              Without Noes
            </SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div className="flex w-full flex-col gap-2 sm:w-56">
        <Label htmlFor="filter-divisions-abstentions">Abstentions</Label>
        <Select value={values.abstentions} onValueChange={changeAbstentions}>
          <SelectTrigger id="filter-divisions-abstentions" className="w-full">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value={FILTER_ALL}>All divisions</SelectItem>
            <SelectItem value={DivisionCountFilter.WITH}>
              With abstentions
            </SelectItem>
            <SelectItem value={DivisionCountFilter.WITHOUT}>
              Without abstentions
            </SelectItem>
          </SelectContent>
        </Select>
      </div>
      <Button variant="outline" asChild>
        <Link to="/divisions">Clear filters</Link>
      </Button>
    </div>
  )
}
