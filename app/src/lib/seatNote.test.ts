import { SeatEventKind } from '@/constants/people/enums'
import { getMembershipToSeatNote } from '@/lib/seatNote'
import { getNewestMembershipNote } from '@/lib/utils'
import type { SeatNote } from '@/types/people/interfaces'
import { describe, expect, it } from 'vitest'

function buildMembership(
  parliamentNumber: number,
  electionYear: number | null = null,
  isMember = true
) {
  return {
    parliament_number: parliamentNumber,
    legislative_assembly_election_year: electionYear,
    is_member: isMember,
  }
}

function buildSeatNote(
  parliamentNumber: number,
  electionYear: number | null = null
): SeatNote {
  return {
    parliamentNumber,
    legislativeAssemblyElectionYear: electionYear,
    events: [
      {
        kind: SeatEventKind.VACATED,
        date: '1986-11-10',
        status: 'seat vacant',
        event: 'Left the seat.',
        source: { reportSlug: 'speaker-1' },
      },
    ],
  }
}

describe('getMembershipToSeatNote', () => {
  it('numbers the notes in term order from the first note number', () => {
    const fifth = buildMembership(5)
    const sixth = buildMembership(6)
    const ninth = buildMembership(9)
    const membershipToSeatNote = getMembershipToSeatNote(
      [fifth, sixth, ninth],
      [buildSeatNote(9), buildSeatNote(5)],
      3
    )

    expect(membershipToSeatNote.get(fifth)?.number).toBe(3)
    expect(membershipToSeatNote.get(sixth)).toBeUndefined()
    expect(membershipToSeatNote.get(ninth)?.number).toBe(4)
  })

  it('tells the Assembly terms apart by election year', () => {
    const term1955 = buildMembership(0, 1955)
    const term1959 = buildMembership(0, 1959)
    const membershipToSeatNote = getMembershipToSeatNote(
      [term1955, term1959],
      [buildSeatNote(0, 1959)],
      1
    )

    expect([...membershipToSeatNote.keys()]).toEqual([term1959])
  })

  it('leaves the President row of the same Parliament unmarked', () => {
    const member = buildMembership(8)
    const president = buildMembership(8, null, false)
    const memberships = [member, president]
    const membershipToSeatNote = getMembershipToSeatNote(
      memberships,
      [buildSeatNote(8)],
      1
    )

    expect([...membershipToSeatNote.keys()]).toEqual([member])
    expect(
      getNewestMembershipNote(memberships, membershipToSeatNote)
    ).toBeUndefined()
  })

  it('gives a note with no matching membership no number', () => {
    expect(
      getMembershipToSeatNote([buildMembership(8)], [buildSeatNote(9)], 1).size
    ).toBe(0)
  })
})
