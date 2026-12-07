import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import type {
  ParliamentCountData,
  PersonMembershipData,
} from '@/api/people/getPerson'
import { useGetPersonPrintedRanges } from '@/api/people/getPersonPrintedRanges'
import { ChartPersonRecord } from '@/components/people/ChartPersonRecord'
import { ListPartyNotes } from '@/components/people/ListPartyNotes'
import { NoticeErrorPersonRecord } from '@/components/people/NoticeErrorPersonRecord'
import { useAllPersonBills } from '@/hooks/useAllPersonBills'
import {
  countPersonBillsByParliament,
  groupPersonBillsByParliament,
} from '@/lib/personBills'
import {
  getNewestMembershipPartyNote,
  isSeatNoteOnNewestMembership,
} from '@/lib/utils'
import type {
  AssemblyNote,
  HandAliasNote,
  PartyNote,
  PersonNameSpellingData,
  SeatNote,
} from '@/types/people/interfaces'

interface SectionPersonRecordProps {
  personId: number
  personName: string
  memberships: PersonMembershipData[]
  parliamentCounts: ParliamentCountData[]
  nameSpellings: PersonNameSpellingData[]
  membershipToPartyNote: Map<PersonMembershipData, PartyNote>
  handAliasNote: HandAliasNote | undefined
  seatNote: SeatNote | undefined
  seatNoteNumber: number
  assemblyNotes: AssemblyNote[]
}

export function SectionPersonRecord({
  personId,
  personName,
  memberships,
  parliamentCounts,
  nameSpellings,
  membershipToPartyNote,
  handAliasNote,
  seatNote,
  seatNoteNumber,
  assemblyNotes,
}: SectionPersonRecordProps) {
  const printedRanges = useGetPersonPrintedRanges({ person_id: personId })
  const parliaments = useGetAllParliaments()
  const { bills } = useAllPersonBills(personId)

  function retryRecord() {
    if (printedRanges.isLoadingError) void printedRanges.refetch()
    if (parliaments.isLoadingError) void parliaments.refetch()
    if (bills.isLoadingError) void bills.refetch()
    else if (bills.isFetchNextPageError) void bills.fetchNextPage()
  }

  function renderRecord() {
    if (
      printedRanges.isLoadingError ||
      parliaments.isLoadingError ||
      bills.isLoadingError ||
      bills.isFetchNextPageError
    ) {
      return (
        <NoticeErrorPersonRecord
          onRetry={retryRecord}
          isRetrying={
            printedRanges.isRefetching ||
            parliaments.isRefetching ||
            bills.isRefetching ||
            bills.isFetchingNextPage
          }
        />
      )
    }
    return (
      <ChartPersonRecord
        personId={personId}
        memberships={memberships}
        parliamentCounts={parliamentCounts}
        membershipToPartyNote={membershipToPartyNote}
        seatNote={seatNote}
        seatNoteNumber={seatNoteNumber}
        assemblyNotes={assemblyNotes}
        officeMemberships={printedRanges.data?.memberships}
        columnKeyToBillCount={
          bills.data && !bills.hasNextPage
            ? countPersonBillsByParliament(
                groupPersonBillsByParliament(
                  bills.data.pages.flatMap((page) => page.bills),
                  parliaments.data?.legislative_assemblies ?? []
                )
              )
            : undefined
        }
        parliaments={parliaments.data?.parliaments}
        legislativeAssemblies={parliaments.data?.legislative_assemblies}
      />
    )
  }

  return (
    <div className="space-y-4">
      {renderRecord()}
      <ListPartyNotes
        notes={[...membershipToPartyNote.values()]}
        nameSpellings={nameSpellings}
        summaryPartyNoteNumber={
          getNewestMembershipPartyNote(memberships, membershipToPartyNote)
            ?.number
        }
        personName={personName}
        handAliasNote={handAliasNote}
        seatNote={seatNote}
        isSeatNoteTwiceMarked={isSeatNoteOnNewestMembership(
          memberships,
          seatNote
        )}
        assemblyNotes={assemblyNotes}
      />
    </div>
  )
}
