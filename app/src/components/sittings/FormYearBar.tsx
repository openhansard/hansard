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
    <nav
      aria-label="Years"
      className="bg-background border-separator sticky top-0 z-10 -mx-5 -mt-6 border-b px-5 py-1 sm:mx-0 sm:px-0 md:hidden"
    >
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
    </nav>
  )
}
