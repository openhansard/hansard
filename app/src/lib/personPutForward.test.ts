import type { PersonPutForwardData } from '@/api/people/getPersonPutForward'
import {
  PutForwardGroup,
  PutForwardKind,
  PutForwardRole,
} from '@/constants/putForward/enums'
import { LEGISLATIVE_ASSEMBLIES } from '@/lib/__fixtures__/legislativeAssemblies'
import {
  formatPutForwardDate,
  getPutForwardGroup,
  getPutForwardResults,
  groupPutForwardByParliament,
} from '@/lib/personPutForward'
import { describe, expect, it } from 'vitest'

function buildRow(
  id: number,
  kind: PutForwardKind,
  role: PutForwardRole,
  parliamentNumber: number,
  sittingDate: string
): PersonPutForwardData {
  return {
    id,
    kind,
    role,
    title: `row ${id}`,
    report_slug: `report-${id}`,
    sitting_date: sittingDate,
    last_sitting_date: null,
    parliament_number: parliamentNumber,
    on_behalf_of: null,
    extract: null,
    also_named: [],
    mover: null,
    second_reading_mover: null,
    minister: null,
    results: [],
    amended_by: [],
  }
}

describe('getPutForwardGroup', () => {
  it('files a Bill presented for a Minister apart from the Bills the member moved', () => {
    expect(
      getPutForwardGroup(
        buildRow(
          1,
          PutForwardKind.BILL,
          PutForwardRole.STAND_IN,
          14,
          '2024-01-10'
        )
      )
    ).toBe(PutForwardGroup.STAND_IN_BILL)
  })

  it('files a motion moved for a Minister apart from the motions the member moved', () => {
    expect(
      getPutForwardGroup(
        buildRow(
          1,
          PutForwardKind.MOTION,
          PutForwardRole.STAND_IN,
          14,
          '2024-01-10'
        )
      )
    ).toBe(PutForwardGroup.STAND_IN_MOTION)
  })

  it('files a motion the member was only named on apart from the motions they moved', () => {
    expect(
      getPutForwardGroup(
        buildRow(
          1,
          PutForwardKind.MOTION,
          PutForwardRole.ALSO_NAMED,
          14,
          '2024-01-10'
        )
      )
    ).toBe(PutForwardGroup.NAMED_MOTION)
  })
})

describe('getPutForwardGroup with amendments', () => {
  it.each([
    PutForwardRole.MOVER,
    PutForwardRole.ALSO_NAMED,
    PutForwardRole.STAND_IN,
  ])('files an amendment row under one heading for the role %s', (role) => {
    expect(
      getPutForwardGroup(
        buildRow(1, PutForwardKind.AMENDMENT, role, 14, '2022-11-08')
      )
    ).toBe(PutForwardGroup.AMENDMENT)
  })

  it.each([PutForwardRole.MOVER, PutForwardRole.ALSO_NAMED])(
    'files a kind it does not know under no heading for the role %s',
    (role) => {
      expect(
        getPutForwardGroup(
          buildRow(1, 'NEW_KIND' as PutForwardKind, role, 14, '2022-11-08')
        )
      ).toBeNull()
    }
  )
})

describe('a cached answer from before amendments shipped', () => {
  it('gives one date and no results', () => {
    const row = {
      ...buildRow(
        1,
        PutForwardKind.MOTION,
        PutForwardRole.MOVER,
        14,
        '2022-11-08'
      ),
      last_sitting_date: undefined,
      results: undefined,
    } as unknown as PersonPutForwardData

    expect(formatPutForwardDate(row)).toBe('8 November 2022')
    expect(getPutForwardResults(row)).toEqual([])
  })
})

describe('formatPutForwardDate', () => {
  it('prints one date for one sitting and both ends for several', () => {
    const row = buildRow(
      1,
      PutForwardKind.AMENDMENT,
      PutForwardRole.MOVER,
      0,
      '1960-02-12'
    )

    expect(formatPutForwardDate(row)).toBe('12 February 1960')
    expect(
      formatPutForwardDate({ ...row, last_sitting_date: '1960-02-13' })
    ).toBe('12 February 1960 to 13 February 1960')
  })
})

describe('groupPutForwardByParliament', () => {
  it('leaves out a Parliament whose only row is of a kind it does not know', () => {
    expect(
      groupPutForwardByParliament(
        [
          buildRow(
            1,
            'NEW_KIND' as PutForwardKind,
            PutForwardRole.MOVER,
            14,
            '2022-11-08'
          ),
        ],
        LEGISLATIVE_ASSEMBLIES
      )
    ).toEqual([])
  })

  it('puts the newest Parliament first and the kinds in their fixed order', () => {
    const groups = groupPutForwardByParliament(
      [
        buildRow(
          1,
          PutForwardKind.PETITION,
          PutForwardRole.MOVER,
          13,
          '2017-09-11'
        ),
        buildRow(
          2,
          PutForwardKind.ADJOURNMENT_MATTER,
          PutForwardRole.MOVER,
          14,
          '2024-05-07'
        ),
        buildRow(
          3,
          PutForwardKind.BILL,
          PutForwardRole.STAND_IN,
          14,
          '2024-03-07'
        ),
        buildRow(
          4,
          PutForwardKind.MOTION,
          PutForwardRole.MOVER,
          14,
          '2021-02-01'
        ),
        buildRow(
          5,
          PutForwardKind.BILL,
          PutForwardRole.MOVER,
          14,
          '2020-03-06'
        ),
        buildRow(
          6,
          PutForwardKind.AMENDMENT,
          PutForwardRole.MOVER,
          14,
          '2022-11-08'
        ),
      ],
      LEGISLATIVE_ASSEMBLIES
    )

    expect(
      groups.map((group) => ({
        parliamentNumber: group.parliamentNumber,
        runs: group.runs.map((run) => [
          run.group,
          run.rows.map((row) => row.id),
        ]),
      }))
    ).toEqual([
      {
        parliamentNumber: 14,
        runs: [
          [PutForwardGroup.BILL, [5]],
          [PutForwardGroup.MOTION, [4]],
          [PutForwardGroup.AMENDMENT, [6]],
          [PutForwardGroup.ADJOURNMENT_MATTER, [2]],
          [PutForwardGroup.STAND_IN_BILL, [3]],
        ],
      },
      { parliamentNumber: 13, runs: [[PutForwardGroup.PETITION, [1]]] },
    ])
  })

  it('keeps the order the API sends inside a kind', () => {
    const [group] = groupPutForwardByParliament(
      [
        buildRow(
          2,
          PutForwardKind.ADJOURNMENT_MATTER,
          PutForwardRole.MOVER,
          14,
          '2024-05-07'
        ),
        buildRow(
          1,
          PutForwardKind.ADJOURNMENT_MATTER,
          PutForwardRole.MOVER,
          14,
          '2023-05-07'
        ),
      ],
      LEGISLATIVE_ASSEMBLIES
    )

    expect(group.runs[0].rows.map((row) => row.id)).toEqual([2, 1])
  })

  it('answers no groups for no rows', () => {
    expect(groupPutForwardByParliament([], LEGISLATIVE_ASSEMBLIES)).toEqual([])
  })
})
