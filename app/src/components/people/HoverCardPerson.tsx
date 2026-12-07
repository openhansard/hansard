import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { useGetPerson } from '@/api/people/getPerson'
import { useGetPersonPrintedRanges } from '@/api/people/getPersonPrintedRanges'
import { BadgeSittingMember } from '@/components/people/BadgeSittingMember'
import {
  HoverCard,
  HoverCardContent,
  HoverCardTrigger,
} from '@/components/ui/hover-card'
import { Skeleton } from '@/components/ui/skeleton'
import { LINK_CLASS_NAME } from '@/constants/constants'
import { formatMembershipParliaments } from '@/lib/format'
import {
  formatPrintedOfficeAtSitting,
  formatSeatAtSitting,
  getMembershipInParliament,
} from '@/lib/personSummary'
import { isSittingMember } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

const OPEN_DELAY_MS = 400

const CLOSE_DELAY_MS = 150

const SKELETON_VALUE_CLASS_NAME = 'flex h-5 items-center'

interface HoverCardPersonProps {
  children: ReactNode
  personId: number
  personSlug: string
  sittingDate: string
  parliamentNumber: number
  printedSeat: string | null
}

export function HoverCardPerson({
  children,
  personId,
  personSlug,
  sittingDate,
  parliamentNumber,
  printedSeat,
}: HoverCardPersonProps) {
  return (
    <HoverCard openDelay={OPEN_DELAY_MS} closeDelay={CLOSE_DELAY_MS}>
      <HoverCardTrigger asChild>{children}</HoverCardTrigger>
      <HoverCardContent align="start" className="w-72">
        <CardPersonSummary
          personId={personId}
          personSlug={personSlug}
          sittingDate={sittingDate}
          parliamentNumber={parliamentNumber}
          printedSeat={printedSeat}
        />
      </HoverCardContent>
    </HoverCard>
  )
}

interface PersonLinksProps {
  personId: number
  personSlug: string
}

interface CardPersonSummaryProps extends PersonLinksProps {
  sittingDate: string
  parliamentNumber: number
  printedSeat: string | null
}

function CardPersonSummary({
  personId,
  personSlug,
  sittingDate,
  parliamentNumber,
  printedSeat,
}: CardPersonSummaryProps) {
  const person = useGetPerson({ person_id: personId })
  const printedRanges = useGetPersonPrintedRanges({ person_id: personId })
  const parliaments = useGetAllParliaments()

  if (person.isLoading || printedRanges.isLoading || parliaments.isLoading) {
    return (
      <SkeletonCardPersonSummary personId={personId} personSlug={personSlug} />
    )
  }
  if (person.isLoadingError || !person.data) {
    return (
      <p className="text-muted-foreground text-sm">
        Couldn&apos;t load the details.
      </p>
    )
  }

  const { data } = person
  const membership = getMembershipInParliament(
    data.memberships,
    parliamentNumber,
    sittingDate,
    parliaments.data?.legislative_assemblies ?? []
  )
  const seat = formatSeatAtSitting(membership, printedSeat)
  const office =
    printedRanges.data === undefined
      ? ''
      : formatPrintedOfficeAtSitting(
          printedRanges.data.memberships,
          sittingDate
        )

  return (
    <div className="space-y-3 text-sm">
      <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
        <p className="font-serif text-base font-semibold">
          {data.canonical_name}
        </p>
        {isSittingMember(data.memberships) && <BadgeSittingMember />}
      </div>
      <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-1">
        {membership !== undefined && membership.party !== '' && (
          <>
            <dt className="text-muted-foreground">Party</dt>
            <dd>{membership.party}</dd>
          </>
        )}
        {seat !== '' && (
          <>
            <dt className="text-muted-foreground">Seat</dt>
            <dd>{seat}</dd>
          </>
        )}
        {office !== '' && (
          <>
            <dt className="text-muted-foreground">Office</dt>
            <dd>{office}</dd>
          </>
        )}
        {data.memberships.length > 0 && (
          <>
            <dt className="text-muted-foreground">Served</dt>
            <dd>{formatMembershipParliaments(data.memberships)}</dd>
          </>
        )}
      </dl>
      <ActionBarPerson personId={personId} personSlug={personSlug} />
    </div>
  )
}

function SkeletonCardPersonSummary({ personId, personSlug }: PersonLinksProps) {
  return (
    <div className="space-y-3 text-sm">
      <Skeleton className="my-0.5 h-5 w-44" />
      <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-1">
        <dt className="text-muted-foreground">Party</dt>
        <dd className={SKELETON_VALUE_CLASS_NAME}>
          <Skeleton className="h-3.5 w-34" />
        </dd>
        <dt className="text-muted-foreground">Seat</dt>
        <dd className={SKELETON_VALUE_CLASS_NAME}>
          <Skeleton className="h-3.5 w-22" />
        </dd>
        <dt className="text-muted-foreground">Served</dt>
        <dd className={SKELETON_VALUE_CLASS_NAME}>
          <Skeleton className="h-3.5 w-38" />
        </dd>
      </dl>
      <ActionBarPerson personId={personId} personSlug={personSlug} />
    </div>
  )
}

function ActionBarPerson({ personId, personSlug }: PersonLinksProps) {
  return (
    <div className="border-separator flex flex-wrap gap-x-4 gap-y-1 border-t pt-2">
      <Link
        to="/people/$personSlug"
        params={{ personSlug: `${personId}-${personSlug}` }}
        className={LINK_CLASS_NAME}
      >
        View profile
      </Link>
      <Link
        to="/search"
        search={{ person: personId }}
        className={LINK_CLASS_NAME}
      >
        Search this person's speeches
      </Link>
    </div>
  )
}
