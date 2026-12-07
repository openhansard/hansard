import {
  FIRST_PARLIAMENT_NUMBER,
  LEGISLATIVE_ASSEMBLY_1963_ELECTION_YEAR,
  LEGISLATIVE_ASSEMBLY_1963_NOTE,
  LEGISLATIVE_ASSEMBLY_1963_NOTE_ID,
  LEGISLATIVE_ASSEMBLY_FIRST_NOTE,
  LEGISLATIVE_ASSEMBLY_FIRST_NOTE_ID,
} from '@/constants/people/constants'
import { isOfficeChartSeatPrinted } from '@/lib/officeChart'
import type { AssemblyNote } from '@/types/people/interfaces'

const ROW_KEY_SEPARATOR = '|'
const FIRST_REF_LETTER_CODE = 'a'.charCodeAt(0)

interface AssemblyNoteMembership {
  parliament_number: number
  legislative_assembly_election_year: number | null
  is_legislative_assembly: boolean
  is_member: boolean
  party: string
  constituencies: string[]
}

export function getSeatRowKey(
  party: string,
  isMember: boolean,
  constituencies: string[]
): string {
  return [party, isMember, constituencies.join(ROW_KEY_SEPARATOR)].join(
    ROW_KEY_SEPARATOR
  )
}

function getMarkedRowKeys(
  memberships: AssemblyNoteMembership[],
  isMarked: (membership: AssemblyNoteMembership) => boolean
): string[] {
  const rowKeys = memberships
    .filter(
      (membership) =>
        isMarked(membership) &&
        isOfficeChartSeatPrinted(membership.party, membership.constituencies)
    )
    .map((membership) =>
      getSeatRowKey(
        membership.party,
        membership.is_member,
        membership.constituencies
      )
    )
  return [...new Set(rowKeys)]
}

// The 1963 note comes first because its marker is the first one on the page.
export function getAssemblyNotes(
  memberships: AssemblyNoteMembership[],
  firstNoteNumber: number
): AssemblyNote[] {
  const isFirstParliament = (membership: AssemblyNoteMembership) =>
    membership.parliament_number === FIRST_PARLIAMENT_NUMBER
  const is1963Term = (membership: AssemblyNoteMembership) =>
    membership.legislative_assembly_election_year ===
    LEGISLATIVE_ASSEMBLY_1963_ELECTION_YEAR
  const notes: Omit<AssemblyNote, 'number'>[] = []
  if (memberships.some(is1963Term)) {
    notes.push({
      id: LEGISLATIVE_ASSEMBLY_1963_NOTE_ID,
      text: LEGISLATIVE_ASSEMBLY_1963_NOTE,
      rowKeys: getMarkedRowKeys(
        memberships,
        (membership) => is1963Term(membership) || isFirstParliament(membership)
      ),
    })
  }
  if (
    memberships.some((membership) => membership.is_legislative_assembly) &&
    memberships.some(isFirstParliament)
  ) {
    notes.push({
      id: LEGISLATIVE_ASSEMBLY_FIRST_NOTE_ID,
      text: LEGISLATIVE_ASSEMBLY_FIRST_NOTE,
      rowKeys: getMarkedRowKeys(memberships, isFirstParliament),
    })
  }
  return notes
    .filter((note) => note.rowKeys.length > 0)
    .map((note, index) => ({ ...note, number: firstNoteNumber + index }))
}

// A note with one marker needs no letter; a note marked in two rows gets a, b.
export function getAssemblyNoteRefLetters(note: AssemblyNote): string[] {
  if (note.rowKeys.length < 2) return []
  return note.rowKeys.map((_, index) =>
    String.fromCharCode(FIRST_REF_LETTER_CODE + index)
  )
}
