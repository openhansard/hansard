import type {
  ParliamentCountData,
  PersonMembershipData,
} from '@/api/people/getPerson'
import { DEFINED_TERM_CLASS_NAME } from '@/components/layout/PopoverDefinition'
import { TooltipDefinition } from '@/components/layout/TooltipDefinition'
import { ListPartyNotes } from '@/components/people/ListPartyNotes'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  ABSENCE_DEFINITION,
  NUMBER_LOCALE,
  QUESTION_DEFINITION,
} from '@/constants/constants'
import { BILL_DEFINITION } from '@/constants/people/constants'
import { isConstituency } from '@/lib/constituency'
import { formatOfficeChartParliament } from '@/lib/officeChart'
import type {
  PartyNote,
  PersonNameSpellingData,
} from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

const ROW_CLASS_NAME =
  'border-separator bg-background h-8 border-b last:border-b-0'

const TEXT_CELL_CLASS_NAME = 'py-1 whitespace-nowrap sm:pl-8'

const NUMBER_HEAD_CLASS_NAME = 'text-right whitespace-normal sm:pl-8'

const NUMBER_CELL_CLASS_NAME = 'py-1 text-right tabular-nums sm:pl-8'

interface MembershipsActivityRow {
  key: string
  parliamentNumber: number
  membership: PersonMembershipData | undefined
  count: ParliamentCountData | undefined
  isFirstOfParliament: boolean
}

interface TableMembershipsActivityProps {
  memberships: PersonMembershipData[]
  parliamentCounts: ParliamentCountData[]
  nameSpellings: PersonNameSpellingData[]
  membershipToPartyNote: Map<PersonMembershipData, PartyNote>
  parliamentToBillCount: Map<number, number> | undefined
}

function buildMembershipsActivityRows(
  memberships: PersonMembershipData[],
  parliamentCounts: ParliamentCountData[]
): MembershipsActivityRow[] {
  const parliamentNumbers = [
    ...new Set([
      ...memberships.map((membership) => membership.parliament_number),
      ...parliamentCounts.map((count) => count.parliament_number),
    ]),
  ].sort((first, second) => first - second)
  return parliamentNumbers.flatMap(
    (parliamentNumber): MembershipsActivityRow[] => {
      const count = parliamentCounts.find(
        (parliamentCount) =>
          parliamentCount.parliament_number === parliamentNumber
      )
      const parliamentMemberships = memberships.filter(
        (membership) => membership.parliament_number === parliamentNumber
      )
      if (parliamentMemberships.length === 0) {
        return [
          {
            key: String(parliamentNumber),
            parliamentNumber,
            membership: undefined,
            count,
            isFirstOfParliament: true,
          },
        ]
      }
      return parliamentMemberships.map((membership, index) => ({
        key: `${parliamentNumber}-${membership.party}`,
        parliamentNumber,
        membership,
        count,
        isFirstOfParliament: index === 0,
      }))
    }
  )
}

export function TableMembershipsActivity({
  memberships,
  parliamentCounts,
  nameSpellings,
  membershipToPartyNote,
  parliamentToBillCount,
}: TableMembershipsActivityProps) {
  const rows = buildMembershipsActivityRows(memberships, parliamentCounts)
  const hasCounts = parliamentCounts.length > 0

  function renderConstituencies(constituencies: string[]) {
    return constituencies.map((constituency, index) => (
      <Fragment key={constituency}>
        {index > 0 && ', '}
        {isConstituency(constituency) ? (
          <Link
            to="/search"
            search={{ constituency }}
            className="text-link focus-visible:decoration-ring outline-hidden hover:underline focus-visible:underline"
          >
            {constituency}
          </Link>
        ) : (
          constituency
        )}
      </Fragment>
    ))
  }

  function renderBillCount(parliamentNumber: number) {
    if (parliamentToBillCount === undefined) return null
    const billCount = parliamentToBillCount.get(parliamentNumber) ?? 0
    return billCount.toLocaleString(NUMBER_LOCALE)
  }

  function renderCountCells(row: MembershipsActivityRow) {
    const count = row.isFirstOfParliament ? row.count : undefined
    return (
      <>
        <TableCell className={NUMBER_CELL_CLASS_NAME}>
          {count?.speech_count.toLocaleString(NUMBER_LOCALE)}
        </TableCell>
        <TableCell className={NUMBER_CELL_CLASS_NAME}>
          {count?.questions_asked_count.toLocaleString(NUMBER_LOCALE)}
        </TableCell>
        <TableCell className={NUMBER_CELL_CLASS_NAME}>
          {count && renderBillCount(row.parliamentNumber)}
        </TableCell>
        <TableCell className={NUMBER_CELL_CLASS_NAME}>
          {count?.present_count.toLocaleString(NUMBER_LOCALE)}
        </TableCell>
        <TableCell className={NUMBER_CELL_CLASS_NAME}>
          {count?.absent_count.toLocaleString(NUMBER_LOCALE)}
        </TableCell>
      </>
    )
  }

  return (
    <div className="space-y-4">
      <Table>
        <TableCaption className="sr-only">
          Memberships and activity by Parliament
        </TableCaption>
        <TableHeader className="[&_th]:h-8">
          <TableRow>
            <TableHead scope="col">Parliament</TableHead>
            <TableHead scope="col" className="sm:pl-8">
              Party
            </TableHead>
            <TableHead scope="col" className="sm:pl-8">
              Constituencies
            </TableHead>
            {hasCounts && (
              <>
                <TableHead scope="col" className={NUMBER_HEAD_CLASS_NAME}>
                  Paragraphs
                </TableHead>
                <TableHead scope="col" className={NUMBER_HEAD_CLASS_NAME}>
                  <TooltipDefinition definition={QUESTION_DEFINITION}>
                    <span className={DEFINED_TERM_CLASS_NAME}>
                      Questions asked
                    </span>
                  </TooltipDefinition>
                </TableHead>
                <TableHead scope="col" className={NUMBER_HEAD_CLASS_NAME}>
                  <TooltipDefinition definition={BILL_DEFINITION}>
                    <span className={DEFINED_TERM_CLASS_NAME}>Bills</span>
                  </TooltipDefinition>
                </TableHead>
                <TableHead scope="col" className={NUMBER_HEAD_CLASS_NAME}>
                  Present
                </TableHead>
                <TableHead scope="col" className={NUMBER_HEAD_CLASS_NAME}>
                  <TooltipDefinition definition={ABSENCE_DEFINITION}>
                    <span className={DEFINED_TERM_CLASS_NAME}>Absent</span>
                  </TooltipDefinition>
                </TableHead>
              </>
            )}
          </TableRow>
        </TableHeader>
        <TableBody>
          {rows.map((row) => (
            <TableRow key={row.key} className={ROW_CLASS_NAME}>
              <TableCell className="py-1 whitespace-nowrap tabular-nums">
                {formatOfficeChartParliament(row.parliamentNumber)}
                {row.membership?.is_member === false && ' (not a member)'}
              </TableCell>
              <TableCell className={TEXT_CELL_CLASS_NAME}>
                {row.membership?.party}
                {row.membership && (
                  <TextPartyNoteMarker
                    partyNote={membershipToPartyNote.get(row.membership)}
                  />
                )}
              </TableCell>
              <TableCell className={TEXT_CELL_CLASS_NAME}>
                {row.membership &&
                  renderConstituencies(row.membership.constituencies)}
              </TableCell>
              {hasCounts && renderCountCells(row)}
            </TableRow>
          ))}
        </TableBody>
      </Table>
      <ListPartyNotes
        notes={[...membershipToPartyNote.values()]}
        nameSpellings={nameSpellings}
      />
    </div>
  )
}
