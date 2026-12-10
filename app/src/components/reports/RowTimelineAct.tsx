import {
  HOLLOW_MARKER_CLASS_NAME,
  LABEL_CLASS_NAME,
  RAIL_ITEM_CLASS_NAME,
  READING_CLASS_NAME,
} from '@/components/reports/ListTimelineReadings'
import { IN_FORCE_LABEL } from '@/constants/acts/constants'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

const CHANGED_LABEL = 'Changed'
const MADE_LABEL = 'Made'

// NOTE: the rail ends on the Act the Bill is about, with a hollow marker: no debate sits behind it. If the Bill made the Act, the row reads In force with the date the record prints, or Made without a date; otherwise it reads Changed.
interface RowTimelineActProps {
  ssoCode: string
  title: string
  isMadeByBill: boolean
  inForceDate?: string | null
}

function getActLabel(
  isMadeByBill: boolean,
  inForceDate: string | null
): string {
  if (!isMadeByBill) return CHANGED_LABEL
  return inForceDate !== null ? IN_FORCE_LABEL : MADE_LABEL
}

export function RowTimelineAct({
  ssoCode,
  title,
  isMadeByBill,
  inForceDate = null,
}: RowTimelineActProps) {
  return (
    <li className={cn(RAIL_ITEM_CLASS_NAME, HOLLOW_MARKER_CLASS_NAME)}>
      <Link
        to="/acts/$ssoCode"
        params={{ ssoCode }}
        className={cn(
          READING_CLASS_NAME,
          'text-link hover:bg-muted active:bg-muted focus-visible:outline-ring outline-hidden focus-visible:outline-1 focus-visible:-outline-offset-1 focus-visible:outline-solid'
        )}
      >
        {inForceDate !== null && (
          <span className="font-medium tabular-nums">
            {formatSittingDate(inForceDate)}
          </span>
        )}
        <span className={LABEL_CLASS_NAME}>
          {getActLabel(isMadeByBill, inForceDate)}
        </span>
        <span
          className={cn(
            'min-w-0 font-semibold break-words',
            inForceDate !== null ? 'basis-full' : 'flex-1'
          )}
        >
          {title}
        </span>
      </Link>
    </li>
  )
}
