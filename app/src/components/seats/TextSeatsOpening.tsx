import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  NOMINATED_MEMBER_SEAT,
  NOMINATED_MEMBERS_LABEL,
} from '@/constants/seats/constants'
import { formatSittingDate } from '@/lib/format'
import type { LegislatureSeating } from '@/lib/legislatureSeating'
import { formatCount } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface TextSeatsOpeningProps {
  seating: LegislatureSeating
}

// The Nominated Members are drawn at an opening they were not at, and nothing else on the page says so
export function TextSeatsOpening({ seating }: TextSeatsOpeningProps) {
  return (
    <>
      Opened{' '}
      <Link
        to="/sittings/$sittingDate"
        params={{ sittingDate: seating.openingDate }}
        className={UNDERLINED_LINK_CLASS_NAME}
      >
        {formatSittingDate(seating.openingDate)}
      </Link>
      .
      {seating.nominatedFrom !== null &&
        ` ${formatCount(seating.nominatedCount, NOMINATED_MEMBER_SEAT, NOMINATED_MEMBERS_LABEL)} joined on ${formatSittingDate(seating.nominatedFrom)}.`}
    </>
  )
}
