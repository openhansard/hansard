import {
  LEGISLATIVE_ASSEMBLIES,
  LEGISLATIVE_ASSEMBLY_1955,
  LEGISLATIVE_ASSEMBLY_1959,
  LEGISLATIVE_ASSEMBLY_1963,
} from '@/lib/__fixtures__/legislativeAssemblies'
import {
  findLegislativeAssembly,
  findLegislativeAssemblyByDate,
  findLegislativeAssemblyByDateRange,
  formatLegislativeAssemblyOption,
  parseLegislativeAssemblyOption,
} from '@/lib/legislativeAssemblies'
import { describe, expect, it } from 'vitest'

describe('findLegislativeAssembly', () => {
  it('finds a term by its election year', () => {
    expect(findLegislativeAssembly(LEGISLATIVE_ASSEMBLIES, 1959)).toBe(
      LEGISLATIVE_ASSEMBLY_1959
    )
  })

  it('returns undefined for a year no term was elected in', () => {
    expect(findLegislativeAssembly(LEGISLATIVE_ASSEMBLIES, 1960)).toBe(
      undefined
    )
  })
})

describe('findLegislativeAssemblyByDate', () => {
  it('matches the first and last sitting dates of a term', () => {
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1955-04-22')
    ).toBe(LEGISLATIVE_ASSEMBLY_1955)
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1959-03-19')
    ).toBe(LEGISLATIVE_ASSEMBLY_1955)
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1963-10-22')
    ).toBe(LEGISLATIVE_ASSEMBLY_1963)
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1965-06-16')
    ).toBe(LEGISLATIVE_ASSEMBLY_1963)
  })

  it('finds the term in the middle of its range', () => {
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1960-01-01')
    ).toBe(LEGISLATIVE_ASSEMBLY_1959)
  })

  it('returns undefined in the gaps between terms', () => {
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1959-03-20')
    ).toBe(undefined)
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1963-08-02')
    ).toBe(undefined)
  })

  it('returns undefined outside every term', () => {
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1955-04-21')
    ).toBe(undefined)
    expect(
      findLegislativeAssemblyByDate(LEGISLATIVE_ASSEMBLIES, '1965-12-08')
    ).toBe(undefined)
  })
})

describe('findLegislativeAssemblyByDateRange', () => {
  it('matches a range that is exactly one term', () => {
    expect(
      findLegislativeAssemblyByDateRange(
        LEGISLATIVE_ASSEMBLIES,
        '1955-04-22',
        '1959-03-19'
      )
    ).toBe(LEGISLATIVE_ASSEMBLY_1955)
  })

  it('misses when only one end matches', () => {
    expect(
      findLegislativeAssemblyByDateRange(
        LEGISLATIVE_ASSEMBLIES,
        '1955-04-22',
        '1959-03-18'
      )
    ).toBe(undefined)
    expect(
      findLegislativeAssemblyByDateRange(
        LEGISLATIVE_ASSEMBLIES,
        undefined,
        '1959-03-19'
      )
    ).toBe(undefined)
  })
})

describe('parseLegislativeAssemblyOption', () => {
  it('reads back the election year of a term option', () => {
    expect(
      parseLegislativeAssemblyOption(formatLegislativeAssemblyOption(1959))
    ).toBe(1959)
  })

  it('returns undefined for a Parliament or filter option', () => {
    expect(parseLegislativeAssemblyOption('0')).toBe(undefined)
    expect(parseLegislativeAssemblyOption('all')).toBe(undefined)
    expect(parseLegislativeAssemblyOption('assembly-x')).toBe(undefined)
  })
})
