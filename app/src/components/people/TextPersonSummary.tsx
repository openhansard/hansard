import type { PersonMembershipData } from '@/api/people/getPerson'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import { SUMMARY_NOTE_REF_LETTER } from '@/constants/people/constants'
import { formatMembershipSeats, formatParliamentRuns } from '@/lib/format'
import type { PartyNote } from '@/types/people/interfaces'

interface TextPersonSummaryProps {
  memberships: PersonMembershipData[]
  membershipToPartyNote: Map<PersonMembershipData, PartyNote>
  latestOffice: string
}

export function TextPersonSummary({
  memberships,
  membershipToPartyNote,
  latestOffice,
}: TextPersonSummaryProps) {
  const newestMembership = memberships[memberships.length - 1]
  const seats = formatMembershipSeats(newestMembership)

  return (
    <>
      {newestMembership.party}
      <TextPartyNoteMarker
        partyNote={membershipToPartyNote.get(newestMembership)}
        refLetter={SUMMARY_NOTE_REF_LETTER}
      />
      {!newestMembership.is_member && ' (not a member)'}
      {seats !== '' && `, ${seats}`}
      <br />
      {latestOffice !== '' && (
        <>
          {latestOffice}
          <br />
        </>
      )}
      {formatParliamentRuns(
        memberships.map((membership) => membership.parliament_number)
      )}
    </>
  )
}
