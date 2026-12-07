import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { LEGISLATURE_SELECT_LABEL } from '@/constants/seats/constants'
import type { Legislature } from '@/lib/legislatureSeating'

interface SelectLegislatureProps {
  legislatureKey: string
  legislatures: Legislature[]
  onSelectLegislature: (legislatureKey: string) => void
}

export function SelectLegislature({
  legislatureKey,
  legislatures,
  onSelectLegislature,
}: SelectLegislatureProps) {
  const selectedLegislature = legislatures.find(
    (legislature) => legislature.key === legislatureKey
  )

  return (
    <Select value={legislatureKey} onValueChange={onSelectLegislature}>
      <SelectTrigger
        aria-label={LEGISLATURE_SELECT_LABEL}
        className="w-full sm:w-72"
      >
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
  )
}
