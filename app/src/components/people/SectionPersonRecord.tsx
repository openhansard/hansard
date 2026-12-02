import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import type {
  ParliamentCountData,
  PersonMembershipData,
} from '@/api/people/getPerson'
import { useGetPersonPrintedRanges } from '@/api/people/getPersonPrintedRanges'
import { ChartPersonRecord } from '@/components/people/ChartPersonRecord'
import { ListPartyNotes } from '@/components/people/ListPartyNotes'
import { NoticeErrorPersonRecord } from '@/components/people/NoticeErrorPersonRecord'
import { SkeletonPersonRecord } from '@/components/people/SkeletonPersonRecord'
import { TextHandAliasNote } from '@/components/people/TextHandAliasNote'
import { PERSON_ID_TO_HAND_ALIAS_NOTE } from '@/constants/people/constants'
import { useAllPersonBills } from '@/hooks/useAllPersonBills'
import {
  countPersonBillsByParliament,
  groupPersonBillsByParliament,
} from '@/lib/personBills'
import { getNewestMembershipPartyNote } from '@/lib/utils'
import type {
  PartyNote,
  PersonNameSpellingData,
} from '@/types/people/interfaces'

interface SectionPersonRecordProps {
  personId: number
  personName: string
  memberships: PersonMembershipData[]
  parliamentCounts: ParliamentCountData[]
  nameSpellings: PersonNameSpellingData[]
  membershipToPartyNote: Map<PersonMembershipData, PartyNote>
}

export function SectionPersonRecord({
  personId,
  personName,
  memberships,
  parliamentCounts,
  nameSpellings,
  membershipToPartyNote,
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
    if (
      !printedRanges.data ||
      !parliaments.data ||
      !bills.data ||
      bills.hasNextPage
    ) {
      return <SkeletonPersonRecord />
    }
    return (
      <ChartPersonRecord
        memberships={memberships}
        parliamentCounts={parliamentCounts}
        membershipToPartyNote={membershipToPartyNote}
        officeMemberships={printedRanges.data.memberships}
        parliamentToBillCount={countPersonBillsByParliament(
          groupPersonBillsByParliament(
            bills.data.pages.flatMap((page) => page.bills)
          )
        )}
        parliaments={parliaments.data.parliaments}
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
      />
      <TextHandAliasNote
        personName={personName}
        handAliasNote={PERSON_ID_TO_HAND_ALIAS_NOTE[personId]}
      />
    </div>
  )
}
