import { VISITED_EMPHASISED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  NEXT_SITTING_LABEL,
  PREVIOUS_SITTING_LABEL,
} from '@/constants/sittings/constants'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListSittingNeighboursProps {
  previousSittingDate: string | null
  nextSittingDate: string | null
}

interface RowNeighbourProps {
  label: string
  sittingDate: string
  className?: string
}

function RowNeighbour({ label, sittingDate, className }: RowNeighbourProps) {
  return (
    <li className={cn('min-w-0 text-sm', className)}>
      <p className="text-muted-foreground">{label}</p>
      <Link
        to="/sittings/$sittingDate"
        params={{ sittingDate }}
        className={VISITED_EMPHASISED_LINK_CLASS_NAME}
      >
        {formatSittingDate(sittingDate)}
      </Link>
    </li>
  )
}

export function ListSittingNeighbours({
  previousSittingDate,
  nextSittingDate,
}: ListSittingNeighboursProps) {
  return (
    <ul className="grid gap-5 sm:grid-cols-2 sm:gap-8 print:hidden">
      {previousSittingDate && (
        <RowNeighbour
          label={PREVIOUS_SITTING_LABEL}
          sittingDate={previousSittingDate}
        />
      )}
      {nextSittingDate && (
        <RowNeighbour
          label={NEXT_SITTING_LABEL}
          sittingDate={nextSittingDate}
          className="sm:col-start-2"
        />
      )}
    </ul>
  )
}
