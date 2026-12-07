import {
  getAssemblyNoteRefLetters,
  getAssemblyNotes,
  getSeatRowKey,
} from '@/lib/assemblyNote'
import { getFootnoteRefId } from '@/lib/utils'
import { describe, expect, it } from 'vitest'

function buildMembership(
  parliamentNumber: number,
  electionYear: number | null,
  constituencies: string[]
) {
  return {
    parliament_number: parliamentNumber,
    legislative_assembly_election_year: electionYear,
    is_legislative_assembly: parliamentNumber === 0,
    is_member: true,
    party: 'PAP',
    constituencies,
  }
}

describe('getAssemblyNotes', () => {
  const memberships = [
    buildMembership(0, 1959, ['Tanjong Pagar']),
    buildMembership(0, 1963, ['Tanjong Pagar']),
    buildMembership(1, null, ['Tanjong Rhu']),
  ]

  it('numbers the 1963 note before the First note', () => {
    const notes = getAssemblyNotes(memberships, 3)

    expect(notes.map((note) => note.number)).toEqual([3, 4])
  })

  it('gives each marker of a person with both notes a unique id', () => {
    const notes = getAssemblyNotes(memberships, 1)
    const markerIds = notes.flatMap((note) =>
      note.rowKeys.map((_, index) =>
        getFootnoteRefId(note.id, getAssemblyNoteRefLetters(note)[index])
      )
    )

    expect(notes[0].rowKeys).toHaveLength(2)
    expect(getAssemblyNoteRefLetters(notes[0])).toEqual(['a', 'b'])
    expect(markerIds).toHaveLength(3)
    expect(new Set(markerIds).size).toBe(3)
  })

  it('marks one row once when the seat stays the same', () => {
    const [note] = getAssemblyNotes(
      [
        buildMembership(0, 1963, ['Tanjong Pagar']),
        buildMembership(1, null, ['Tanjong Pagar']),
      ],
      1
    )

    expect(note.rowKeys).toEqual([
      getSeatRowKey('PAP', true, ['Tanjong Pagar']),
    ])
    expect(getAssemblyNoteRefLetters(note)).toEqual([])
  })

  it('gives a person with no 1963 term only the First note', () => {
    const notes = getAssemblyNotes(
      [
        buildMembership(0, 1959, ['Cairnhill']),
        buildMembership(1, null, ['Cairnhill']),
      ],
      1
    )

    expect(notes.map((note) => note.id)).toEqual(['assembly-first-note'])
  })

  it('gives a person who sat only in Parliament 1 no note', () => {
    expect(
      getAssemblyNotes([buildMembership(1, null, ['Cairnhill'])], 1)
    ).toEqual([])
  })
})
