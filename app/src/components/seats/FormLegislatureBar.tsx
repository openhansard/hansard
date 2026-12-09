import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  LEGISLATURE_SELECT_LABEL,
  LEGISLATURES_NAV_LABEL,
} from '@/constants/seats/constants'
import type { Legislature } from '@/lib/legislatureSeating'

interface FormLegislatureBarProps {
  legislatureKey: string
  legislatures: Legislature[]
  onSelectLegislature: (legislatureKey: string) => void
}

// The phone's stand-in for ListLegislatureColumn, copying the Sittings year bar (FormYearBar)
export function FormLegislatureBar({
  legislatureKey,
  legislatures,
  onSelectLegislature,
}: FormLegislatureBarProps) {
  const selectedLegislature = legislatures.find(
    (legislature) => legislature.key === legislatureKey
  )

  return (
    <nav
      aria-label={LEGISLATURES_NAV_LABEL}
      className="bg-background border-separator sticky top-0 z-10 -mx-5 -mt-6 border-b px-5 py-1 sm:mx-0 sm:px-0 md:hidden"
    >
      <Select value={legislatureKey} onValueChange={onSelectLegislature}>
        <SelectTrigger aria-label={LEGISLATURE_SELECT_LABEL} className="w-full">
          <SelectValue>{selectedLegislature?.label ?? ''}</SelectValue>
        </SelectTrigger>
        <SelectContent>
          {legislatures.map((legislature) => (
            <SelectItem key={legislature.key} value={legislature.key}>
              {legislature.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </nav>
  )
}
