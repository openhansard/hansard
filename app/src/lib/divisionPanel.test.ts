import type { ReportDivisionVoteData } from '@/api/reports/getReport'
import { UNCERTAIN_PARTY_NOTE } from '@/constants/divisions/constants'
import { DivisionVoteChoice } from '@/constants/divisions/enums'
import divisionVotes from '@/lib/__fixtures__/divisionVotes.json'
import { buildDivisionPanelRows } from '@/lib/divisionPanel'
import { describe, expect, it } from 'vitest'

function loadVotes(divisionId: number): ReportDivisionVoteData[] {
  const rows: Record<string, unknown[]> = divisionVotes
  return rows[String(divisionId)] as ReportDivisionVoteData[]
}

function buildVote(
  printedName: string,
  choice: DivisionVoteChoice,
  party: string | null,
  personName: string | null = null,
  constituency = ''
): ReportDivisionVoteData {
  return {
    printed_name: printedName,
    vote_choice: choice,
    party,
    is_party_uncertain: false,
    person_id: personName === null ? null : 1,
    person_slug: personName === null ? null : 'slug',
    person_name: personName,
    constituency,
  }
}

function summarise(divisionId: number): string[] {
  return buildDivisionPanelRows(loadVotes(divisionId)).partyRows.map(
    (row) => `${row.label}: ${row.countText}`
  )
}

describe('buildDivisionPanelRows', () => {
  it('orders division 2 (2025) Aye, Aye, No', () => {
    expect(summarise(2)).toEqual([
      "People's Action Party: 76 Ayes",
      'Progress Singapore Party: 2 Ayes',
      "Workers' Party: 7 Noes",
    ])
  })

  it('puts Nominated Members first in division 49 (2008) and unmatched names last', () => {
    expect(summarise(49)).toEqual([
      'Nominated Member of Parliament: 5 Ayes',
      "People's Action Party: 59 Noes",
      "Workers' Party: 2 Noes",
      'Names not matched to members: 1 No',
    ])
  })

  it('keeps abstentions from moving a party in division 32 (2019)', () => {
    expect(summarise(32)).toEqual([
      "People's Action Party: 69 Ayes",
      'Nominated Member of Parliament: 3 Ayes, 2 Abstentions',
      "Workers' Party: 9 Noes",
      'Names not matched to members: 1 Abstention',
    ])
  })

  it('orders the tied division 142 (1963) by group, then size, then name', () => {
    expect(summarise(142)).toEqual([
      "People's Action Party: 20 Ayes",
      "United People's Party: 1 Aye, 2 Noes",
      'Barisan Sosialis: 12 Noes',
      "Singapore People's Alliance: 3 Noes",
      'Independent: 2 Noes',
      'United Malays National Organisation: 2 Noes',
      "Workers' Party: 1 No",
      'Names not matched to members: 2 Ayes, 1 No',
    ])
  })

  it('keeps paired members out of the party rows', () => {
    const { partyRows, otherRows } = buildDivisionPanelRows(loadVotes(142))
    expect(
      partyRows.flatMap((row) => row.groups.map((g) => g.choice))
    ).not.toContain(DivisionVoteChoice.PAIRED)
    expect(otherRows.map((row) => `${row.label}: ${row.countText}`)).toEqual([
      'Paired: 4',
    ])
  })

  it('returns no other rows when the record prints no absent or paired names', () => {
    expect(buildDivisionPanelRows(loadVotes(2)).otherRows).toEqual([])
  })

  it('splits runs of ten and starts a new run when the choice changes', () => {
    const [pap] = buildDivisionPanelRows(loadVotes(2)).partyRows
    expect(pap.groups).toHaveLength(1)
    expect(pap.groups[0].runs.map((run) => run.length)).toEqual([
      10, 10, 10, 10, 10, 10, 10, 6,
    ])
    const [, split] = buildDivisionPanelRows(loadVotes(142)).partyRows
    expect(split.groups.map((group) => group.choice)).toEqual([
      DivisionVoteChoice.AYE,
      DivisionVoteChoice.NO,
    ])
  })

  it('orders members A to Z by person page name, printed name when unlinked', () => {
    const { partyRows } = buildDivisionPanelRows([
      buildVote('Mr Zed', DivisionVoteChoice.AYE, 'Party A', 'Zed Zulu'),
      buildVote('Quay, Irene', DivisionVoteChoice.AYE, 'Party A'),
      buildVote('Mr Abe', DivisionVoteChoice.AYE, 'Party A', 'Abe Alpha'),
    ])
    expect(partyRows[0].groups[0].members.map((member) => member.name)).toEqual(
      ['Abe Alpha', 'Quay, Irene', 'Zed Zulu']
    )
  })

  it('keeps the seat the sitting printed for each member', () => {
    const { partyRows } = buildDivisionPanelRows([
      buildVote(
        'Mr Abe',
        DivisionVoteChoice.AYE,
        'Party A',
        'Abe Alpha',
        'Bishan-Toa Payoh GRC'
      ),
    ])
    expect(partyRows[0].groups[0].members[0].seat).toBe('Bishan-Toa Payoh GRC')
  })

  it('uses the singular for one member', () => {
    const { partyRows } = buildDivisionPanelRows([
      buildVote('A', DivisionVoteChoice.NO, 'Party A'),
      buildVote('B', DivisionVoteChoice.ABSTAIN, 'Party B'),
      buildVote('C', DivisionVoteChoice.AYE, 'Party C'),
    ])
    expect(partyRows.map((row) => row.countText)).toEqual([
      '1 Aye',
      '1 No',
      '1 Abstention',
    ])
  })

  it('marks a party uncertain when any member is', () => {
    const vote = buildVote('A', DivisionVoteChoice.AYE, 'Party A')
    const { partyRows } = buildDivisionPanelRows([
      vote,
      { ...vote, printed_name: 'B', is_party_uncertain: true },
    ])
    expect(partyRows[0].definition).toBe(UNCERTAIN_PARTY_NOTE)
  })
})
