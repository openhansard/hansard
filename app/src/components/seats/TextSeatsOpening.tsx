import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { formatSittingDate } from '@/lib/format'
import type { LegislatureSeating } from '@/lib/legislatureSeating'
import { Link } from '@tanstack/react-router'

interface TextSeatsOpeningProps {
  seating: LegislatureSeating
}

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
    </>
  )
}
