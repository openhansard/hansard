import type { ActSummaryData } from '@/api/acts/getAllActs'
import { getNamedAct } from '@/lib/actName'
import { describe, expect, it } from 'vitest'

const ACTS: ActSummaryData[] = [
  { sso_code: 'EmA1968', title: 'Employment Act 1968', repeal_status: null },
  {
    sso_code: 'EFMA1990',
    title: 'Employment of Foreign Manpower Act 1990',
    repeal_status: null,
  },
  {
    sso_code: 'MDA1973',
    title: 'Misuse of Drugs Act 1973',
    repeal_status: null,
  },
  {
    sso_code: 'PAA1960',
    title: 'People’s Association Act 1960',
    repeal_status: null,
  },
  {
    sso_code: 'LCSCA2015',
    title: 'Liquor Control (Supply and Consumption) Act 2015',
    repeal_status: null,
  },
  {
    sso_code: 'PEOA1976',
    title: 'Pensions (Expatriate Officers) Act',
    repeal_status: null,
  },
  { sso_code: 'PC1871', title: 'Penal Code 1871', repeal_status: null },
  { sso_code: 'SA2025', title: 'Supply Act 2025', repeal_status: null },
  { sso_code: 'SA2026', title: 'Supply Act 2026', repeal_status: null },
  {
    sso_code: 'CRS',
    title: 'Constitution of the Republic of Singapore',
    repeal_status: null,
  },
  { sso_code: 'CA1967', title: 'Companies Act 1967', repeal_status: null },
  {
    sso_code: 'VCCA2018',
    title: 'Variable Capital Companies Act 2018',
    repeal_status: null,
  },
]

function getCode(query: string): string | undefined {
  return getNamedAct(query, ACTS)?.act.sso_code
}

describe('getNamedAct', () => {
  it('names an Act typed without its year', () => {
    expect(getNamedAct('Employment Act', ACTS)).toEqual({
      act: ACTS[0],
      typedName: 'Employment Act',
      otherWords: '',
      isBill: false,
    })
  })

  it('names an Act typed with its year', () => {
    expect(getNamedAct('employment act 1968', ACTS)).toEqual({
      act: ACTS[0],
      typedName: 'employment act 1968',
      otherWords: '',
      isBill: false,
    })
  })

  it('keeps the words typed before and after the name', () => {
    expect(getNamedAct('section Misuse of Drugs Act 33B', ACTS)).toEqual({
      act: ACTS[2],
      typedName: 'Misuse of Drugs Act',
      otherWords: 'section 33B',
      isBill: false,
    })
  })

  it('drops the quote marks around the name', () => {
    expect(getNamedAct('"Misuse of Drugs Act" 33B', ACTS)).toEqual({
      act: ACTS[2],
      typedName: 'Misuse of Drugs Act',
      otherWords: '33B',
      isBill: false,
    })
  })

  it('keeps a quoted phrase among the other words', () => {
    expect(
      getNamedAct('Employment Act "notice period"', ACTS)?.otherWords
    ).toBe('"notice period"')
  })

  it('drops a quote mark the name leaves unpaired', () => {
    expect(getNamedAct('"Misuse of Drugs Act 33B"', ACTS)?.otherWords).toBe(
      '33B'
    )
  })

  it('ignores punctuation, as ADR 0011 does', () => {
    expect(getCode("People's Association Act")).toBe('PAA1960')
    expect(getCode('Liquor Control Supply and Consumption Act')).toBe(
      'LCSCA2015'
    )
  })

  it('names an Act whose title carries no year', () => {
    expect(getCode('Pensions (Expatriate Officers) Act')).toBe('PEOA1976')
  })

  it('takes the longest title the words contain', () => {
    expect(getCode('Variable Capital Companies Act')).toBe('VCCA2018')
  })

  it('needs the title words next to each other', () => {
    expect(getCode('Employment of Foreign Manpower Act')).toBe('EFMA1990')
    expect(getCode('employment foreign act')).toBeUndefined()
  })

  it('does not expand a short name', () => {
    expect(getCode('MDA 33B')).toBeUndefined()
  })

  it('does not read a title cut short as the Act', () => {
    expect(getCode('Misuse of Drugs')).toBeUndefined()
  })

  it('names an Act from the name of its Bill', () => {
    expect(getNamedAct('Misuse of Drugs Bill', ACTS)).toEqual({
      act: ACTS[2],
      typedName: 'Misuse of Drugs Bill',
      otherWords: '',
      isBill: true,
    })
    expect(getCode('Employment Bill')).toBe('EmA1968')
  })

  it('names a Code from the name of its Bill', () => {
    expect(getCode('Penal Code (Amendment) Bill')).toBe('PC1871')
  })

  it('leaves "(Amendment)" and "(Amendment No. N)" out of a Bill name', () => {
    expect(
      getNamedAct('Misuse of Drugs (Amendment) Bill courier assistance', ACTS)
    ).toEqual({
      act: ACTS[2],
      typedName: 'Misuse of Drugs (Amendment) Bill',
      otherWords: 'courier assistance',
      isBill: true,
    })
    expect(getCode('Misuse of Drugs (Amendment No. 2) Bill')).toBe('MDA1973')
    expect(getCode('Misuse of Drugs Amendment Bill')).toBe('MDA1973')
  })

  it('does not drop "Amendment" unless a Bill follows', () => {
    expect(getCode('Misuse of Drugs Act Amendment')).toBe('MDA1973')
    expect(getNamedAct('Misuse of Drugs Act Amendment', ACTS)?.otherWords).toBe(
      'Amendment'
    )
  })

  it('shows no note for a Constitution Bill, whose title differs', () => {
    expect(getCode('Constitution (Amendment) Bill')).toBeUndefined()
  })

  it('shows no note when two Acts share the name and no year picks one', () => {
    expect(getCode('Supply Act 2019')).toBeUndefined()
    expect(getCode('Supply Act')).toBeUndefined()
    expect(getCode('Supply Bill')).toBeUndefined()
  })

  it('names the Act in force when an old Act shares its name', () => {
    const oldAct: ActSummaryData = {
      sso_code: 'EmA1955',
      title: 'Employment Act',
      repeal_status: 'Repealed',
    }
    expect(getNamedAct('Employment Act', [...ACTS, oldAct])?.act).toBe(ACTS[0])
  })

  it('lets a typed year pick one of two Acts that share a name', () => {
    expect(getCode('Supply Act 2025')).toBe('SA2025')
    expect(getNamedAct('Supply Bill 2026', ACTS)).toEqual({
      act: ACTS.find((act) => act.sso_code === 'SA2026'),
      typedName: 'Supply Bill 2026',
      otherWords: '',
      isBill: true,
    })
  })
})
