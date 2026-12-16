import type { PersonMembershipData } from '@/api/people/getPerson'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import { TextSeatNoteMarker } from '@/components/people/TextSeatNoteMarker'
import { SUMMARY_NOTE_REF_LETTER } from '@/constants/people/constants'
import { formatMembershipSeats, formatParliamentRuns } from '@/lib/format'
import type { NumberedSeatNote, PartyNote } from '@/types/people/interfaces'

interface TextPersonSummaryProps {
  memberships: PersonMembershipData[]
  membershipToPartyNote: Map<PersonMembershipData, PartyNote>
  membershipToSeatNote: Map<PersonMembershipData, NumberedSeatNote>
  latestOffice: string
}

export function TextPersonSummary({
  memberships,
  membershipToPartyNote,
  membershipToSeatNote,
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
      <TextSeatNoteMarker
        seatNote={membershipToSeatNote.get(newestMembership)}
        refLetter={SUMMARY_NOTE_REF_LETTER}
      />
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
