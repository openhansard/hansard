import type { NumberedSeatNote, SeatNote } from '@/types/people/interfaces'

interface SeatNoteMembership {
  parliament_number: number
  legislative_assembly_election_year: number | null
  is_member: boolean
}

export function getMembershipToSeatNote<Membership extends SeatNoteMembership>(
  memberships: Membership[],
  seatNotes: SeatNote[],
  firstNoteNumber: number
): Map<Membership, NumberedSeatNote> {
  const membershipToSeatNote = new Map<Membership, NumberedSeatNote>()
  for (const membership of memberships) {
    if (!membership.is_member) continue
    const seatNote = seatNotes.find(
      (note) =>
        note.parliamentNumber === membership.parliament_number &&
        note.legislativeAssemblyElectionYear ===
          membership.legislative_assembly_election_year
    )
    if (seatNote === undefined) continue
    membershipToSeatNote.set(membership, {
      ...seatNote,
      number: membershipToSeatNote.size + firstNoteNumber,
    })
  }
  return membershipToSeatNote
}
