import type {
  GetMinistryResponse,
  MinistryPageHolderData,
} from '@/api/offices/getMinistry'
import type { PrintedRangeData } from '@/api/offices/getOffices'
import { AttendanceOfficeSource, OfficeClass } from '@/constants/offices/enums'
import {
  getFirstPrintDate,
  getMinistryWithCurrentHolders,
} from '@/lib/currentMinistryHolders'
import { expect, test } from 'vitest'

const LATEST_SITTING = '2026-11-04'

function buildPrint(sittingDate: string) {
  return {
    sitting_date: sittingDate,
    entry_line_printed: '',
    source: AttendanceOfficeSource.AFTER_CONSTITUENCY_BRACKET,
    extracted_at: '2026-11-05T00:00:00',
  }
}

function buildRange(
  role: string,
  firstSittingDate: string,
  lastSittingDate: string
): PrintedRangeData {
  return {
    office_printed: role,
    office_class: OfficeClass.MINISTER,
    ministries: [],
    lanes: [{ name: 'Law', role, slug: 'law' }],
    sitting_count: 1,
    first_print: buildPrint(firstSittingDate),
    last_print: buildPrint(lastSittingDate),
    misread: null,
    minutes_titles: [],
  }
}

function buildHolder(
  name: string,
  parliamentRanges: PrintedRangeData[][]
): MinistryPageHolderData {
  return {
    person_id: 1,
    person_slug: name,
    name,
    memberships: parliamentRanges.map((ranges, index) => ({
      membership_id: index,
      parliament_number: index + 1,
      legislative_assembly_election_year: null,
      is_continued_into_parliament_1: false,
      ranges,
    })),
  }
}

function buildName(name: string, lastSittingDate: string) {
  return {
    name,
    first_sitting_date: '1965-12-08',
    last_sitting_date: lastSittingDate,
    renamed_to: null,
  }
}

const MINISTRY: GetMinistryResponse = {
  slug: 'law',
  name: 'Law',
  is_former: false,
  names: [
    buildName('Law and Labour', '1970-01-01'),
    buildName('Law', LATEST_SITTING),
  ],
  see_also: [],
  holders: [
    buildHolder('Left', [[buildRange('Minister', '1965-12-08', '1988-01-11')]]),
    buildHolder('Promoted', [
      [buildRange('Minister of State', '2015-01-01', '2020-01-01')],
      [
        buildRange('Minister', '2021-01-01', '2022-01-01'),
        buildRange('Minister', '2023-01-01', LATEST_SITTING),
      ],
    ]),
  ],
  is_ministry_with_questions: true,
  budget_heads: [],
}

test('only people printed at the latest sitting stay', () => {
  expect(
    getMinistryWithCurrentHolders(MINISTRY).holders.map(({ name }) => name)
  ).toEqual(['Promoted'])
})

test('a holder keeps every spell in the role held now and drops an earlier role', () => {
  const [holder] = getMinistryWithCurrentHolders(MINISTRY).holders

  expect(
    holder.memberships.map(({ parliament_number, ranges }) => [
      parliament_number,
      ranges.map((range) => range.first_print.sitting_date),
    ])
  ).toEqual([[2, ['2021-01-01', '2023-01-01']]])
})

test('a name last printed before the first bar is left out', () => {
  expect(
    getMinistryWithCurrentHolders(MINISTRY).names.map(({ name }) => name)
  ).toEqual(['Law'])
})

test('a ministry with no holders is unchanged', () => {
  const ministry = { ...MINISTRY, holders: [] }

  expect(getMinistryWithCurrentHolders(ministry)).toEqual(ministry)
})

test('the first print is the earliest of any holder', () => {
  expect(getFirstPrintDate(MINISTRY.holders)).toBe('1965-12-08')
})
