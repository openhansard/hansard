import type { ParliamentData } from '@/api/parliaments/getAllParliaments'
import { LINK_CLASS_NAME, NUMBER_LOCALE } from '@/constants/constants'
import { formatParliament, formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListParliamentsProps {
  parliaments: ParliamentData[]
}

export function ListParliaments({ parliaments }: ListParliamentsProps) {
  return (
    <ul>
      {parliaments.map((parliament) => (
        <li
          key={parliament.parliament_number}
          className="border-separator border-b py-3 last:border-b-0"
        >
          <Link
            to="/sittings"
            search={{ parliament: parliament.parliament_number }}
            className={cn(LINK_CLASS_NAME, 'flex flex-col gap-1')}
          >
            <span className="text-base font-medium">
              {formatParliament(parliament.parliament_number)}
            </span>
            <span className="text-muted-foreground text-sm">
              {parliament.sitting_count.toLocaleString(NUMBER_LOCALE)} sittings,{' '}
              {parliament.report_count.toLocaleString(NUMBER_LOCALE)} reports,{' '}
              {formatSittingDate(parliament.first_sitting_date)} to{' '}
              {formatSittingDate(parliament.last_sitting_date)}
            </span>
          </Link>
        </li>
      ))}
    </ul>
  )
}
