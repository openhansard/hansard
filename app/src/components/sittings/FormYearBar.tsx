import { NavPhoneBar } from '@/components/layout/NavPhoneBar'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'

interface FormYearBarProps {
  years: number[]
  activeYear: number | undefined
  onChooseYear: (year: number) => void
}

export function FormYearBar({
  years,
  activeYear,
  onChooseYear,
}: FormYearBarProps) {
  function changeYear(value: string) {
    onChooseYear(Number(value))
  }

  return (
    <NavPhoneBar label="Years">
      <Select
        value={activeYear === undefined ? '' : String(activeYear)}
        onValueChange={changeYear}
      >
        <SelectTrigger aria-label="Year" className="w-full">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {years.map((year) => (
            <SelectItem key={year} value={String(year)}>
              {year}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </NavPhoneBar>
  )
}
