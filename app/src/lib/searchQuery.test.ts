import {
  getNamedBudgetYear,
  getSearchDateError,
  getSearchQueryTerms,
  getSingleUnquotedWord,
  getTrailingYear,
  hasOnlyOrOperator,
  hasPlainWordOutsideQuotes,
  hasRequiredWord,
  hasSearchOperatorWord,
  isQueryOnlyExcludedWords,
  isSearchBeforeSpacedWords,
  replaceUnquotedWords,
} from '@/lib/searchQuery'
import { describe, expect, it } from 'vitest'

function describeTerms(query: string): string[] {
  return getSearchQueryTerms(query).map(
    (term) =>
      `${term.isExcluded ? '-' : ''}${term.isQuoted ? '"' : ''}${term.words.join(' ')}${term.isQuoted ? '"' : ''}`
  )
}

describe('isQueryOnlyExcludedWords', () => {
  it('is true when every term has a minus sign', () => {
    expect(isQueryOnlyExcludedWords('-housing')).toBe(true)
    expect(isQueryOnlyExcludedWords('-housing -"public flats"')).toBe(true)
    expect(isQueryOnlyExcludedWords('-housing OR -flats')).toBe(true)
    expect(isQueryOnlyExcludedWords('-“public flats”')).toBe(true)
  })

  it('is false when a term has no minus sign', () => {
    expect(isQueryOnlyExcludedWords('housing')).toBe(false)
    expect(isQueryOnlyExcludedWords('tax -housing')).toBe(false)
    expect(isQueryOnlyExcludedWords('-housing OR tax')).toBe(false)
    expect(isQueryOnlyExcludedWords('-housing "public flats"')).toBe(false)
    expect(isQueryOnlyExcludedWords('x-ray')).toBe(false)
  })

  it('reads a spaced hyphen as punctuation, not an exclusion', () => {
    expect(isQueryOnlyExcludedWords('HEAD S - MINISTRY OF MANPOWER')).toBe(
      false
    )
    expect(isQueryOnlyExcludedWords('-housing')).toBe(true)
  })

  it('is false when there is no term at all', () => {
    expect(isQueryOnlyExcludedWords('')).toBe(false)
    expect(isQueryOnlyExcludedWords('-')).toBe(false)
    expect(isQueryOnlyExcludedWords('-,')).toBe(false)
    expect(isQueryOnlyExcludedWords('-OR')).toBe(false)
    expect(isQueryOnlyExcludedWords('""')).toBe(false)
  })
})

describe('getSingleUnquotedWord', () => {
  it('returns a single bare word as typed', () => {
    expect(getSingleUnquotedWord('housing')).toBe('housing')
    expect(getSingleUnquotedWord('covid-19')).toBe('covid-19')
  })

  it('is undefined for several words, quotes, a minus, OR or no word character', () => {
    expect(getSingleUnquotedWord('public housing')).toBeUndefined()
    expect(getSingleUnquotedWord('"housing"')).toBeUndefined()
    expect(getSingleUnquotedWord('“housing”')).toBeUndefined()
    expect(getSingleUnquotedWord('-house')).toBeUndefined()
    expect(getSingleUnquotedWord('OR')).toBeUndefined()
    expect(getSingleUnquotedWord('or')).toBeUndefined()
    expect(getSingleUnquotedWord('!!')).toBeUndefined()
  })
})

describe('getNamedBudgetYear', () => {
  it('reads "budget" and one year, in either order and any case', () => {
    expect(getNamedBudgetYear('budget 2024')).toBe(2024)
    expect(getNamedBudgetYear('2024 budget')).toBe(2024)
    expect(getNamedBudgetYear('Budget 1967')).toBe(1967)
    expect(getNamedBudgetYear('BUDGET  2006')).toBe(2006)
  })

  it('is undefined beside any other word, or without a year', () => {
    expect(getNamedBudgetYear('budget')).toBeUndefined()
    expect(getNamedBudgetYear('budget airline')).toBeUndefined()
    expect(getNamedBudgetYear('budget 2024 MOE')).toBeUndefined()
    expect(getNamedBudgetYear('2024 budget debate')).toBeUndefined()
    expect(getNamedBudgetYear('budget statement 2024')).toBeUndefined()
    expect(getNamedBudgetYear('committee of supply 2024')).toBeUndefined()
    expect(getNamedBudgetYear('budget 24')).toBeUndefined()
  })

  it('is undefined with quotes or an operator', () => {
    expect(getNamedBudgetYear('"budget 2024"')).toBeUndefined()
    expect(getNamedBudgetYear('budget -2024')).toBeUndefined()
    expect(getNamedBudgetYear('budget* 2024')).toBeUndefined()
  })
})

describe('getSearchDateError', () => {
  const today = '2026-10-26'

  it('gives the field message for a date before the first sitting or after today', () => {
    expect(getSearchDateError('0202-01-01', today)).toBe(
      'Use a date from 22 April 1955 to today.'
    )
    expect(getSearchDateError('1955-04-21', today)).toBeDefined()
    expect(getSearchDateError('2026-10-27', today)).toBeDefined()
  })

  it('accepts an empty date and the dates at both ends', () => {
    expect(getSearchDateError('', today)).toBeUndefined()
    expect(getSearchDateError('1955-04-22', today)).toBeUndefined()
    expect(getSearchDateError(today, today)).toBeUndefined()
  })
})

describe('getTrailingYear', () => {
  const CURRENT_YEAR = 2026

  it('splits the last word off when it is a sitting year', () => {
    expect(getTrailingYear('Constitution 1984', CURRENT_YEAR)).toEqual({
      otherWords: 'Constitution',
      year: '1984',
    })
    expect(getTrailingYear('Companies Act 1967', CURRENT_YEAR)).toEqual({
      otherWords: 'Companies Act',
      year: '1967',
    })
  })

  it('takes the first and latest sitting years', () => {
    expect(getTrailingYear('budget 1955', CURRENT_YEAR)?.year).toBe('1955')
    expect(getTrailingYear('budget 2026', CURRENT_YEAR)?.year).toBe('2026')
  })

  it('needs a year inside the sitting years', () => {
    expect(getTrailingYear('budget 1954', CURRENT_YEAR)).toBeUndefined()
    expect(getTrailingYear('Vision 2030', CURRENT_YEAR)).toBeUndefined()
  })

  it('needs the year last and alone', () => {
    expect(getTrailingYear('1984', CURRENT_YEAR)).toBeUndefined()
    expect(getTrailingYear('2000 workers', CURRENT_YEAR)).toBeUndefined()
    expect(
      getTrailingYear('Constitution 1984 1985', CURRENT_YEAR)
    ).toBeUndefined()
    expect(getTrailingYear('Constitution 1980s', CURRENT_YEAR)).toBeUndefined()
  })

  it('leaves out a date', () => {
    expect(getTrailingYear('July 1984', CURRENT_YEAR)).toBeUndefined()
    expect(getTrailingYear('25 july 1984', CURRENT_YEAR)).toBeUndefined()
  })

  it('leaves out a search with quotes, OR or a minus sign', () => {
    expect(getTrailingYear('Constitution "1984"', CURRENT_YEAR)).toBeUndefined()
    expect(
      getTrailingYear('“public housing” 1984', CURRENT_YEAR)
    ).toBeUndefined()
    expect(getTrailingYear('tax OR budget 1984', CURRENT_YEAR)).toBeUndefined()
    expect(getTrailingYear('tax -budget 1984', CURRENT_YEAR)).toBeUndefined()
  })
})

describe('getSearchQueryTerms', () => {
  it.each([
    ['hawker rent OR lease', ['hawker', 'rent', 'lease']],
    ['tax or budget', ['tax', 'budget']],
    ['not guilty', ['not', 'guilty']],
    ['CPF OR HDB', ['CPF', 'HDB']],
    ['POFMA NOT FICA', ['POFMA', '-FICA']],
    [
      'SINGAPOREANS NOT COVERED BY MEDISHIELD',
      ['SINGAPOREANS', 'NOT', 'COVERED', 'BY', 'MEDISHIELD'],
    ],
    [
      '"substantive assistance" NOT courier',
      ['"substantive assistance"', '-courier'],
    ],
    [
      '"substantive assistance" AND NOT courier',
      ['"substantive assistance"', '-courier'],
    ],
    [
      '"substantive assistance" BUT NOT courier',
      ['"substantive assistance"', '-courier'],
    ],
    [
      '"substantive assistance" % courier',
      ['"substantive assistance"', '-courier'],
    ],
    [
      '"substantive assistance" NOT (courier OR trafficker)',
      ['"substantive assistance"', '-courier', '-trafficker'],
    ],
    [
      '"substantive assistance" AND (courier OR trafficker)',
      ['"substantive assistance"', 'courier', 'trafficker'],
    ],
    ['vaping (sale OR import)', ['vaping', 'sale', 'import']],
    ['rent /s lease', ['rent', 'lease']],
    ['rent w/s lease', ['rent', 'lease']],
    ['rent /p lease', ['rent', 'lease']],
    ['rent w/p lease', ['rent', 'lease']],
    ['rent & lease', ['rent', 'lease']],
    ['law /3 order', ['law', 'order']],
    ['law w/3 order', ['law', 'order']],
    ['law +3 order', ['law', 'order']],
    ['law pre/3 order', ['law', 'order']],
    ['law NEAR/3 order', ['law', 'order']],
    ['law NEAR order', ['law', 'order']],
    ['hawker +p rent', ['hawker', 'rent']],
    ['law near order', ['law', 'near', 'order']],
    ['Art 12', ['"article 12"']],
    ['cl 5', ['"clause 5"']],
    ['s 33B', ['"section 33B"']],
  ])('reads %s as %j', (query, expectedTerms) => {
    expect(describeTerms(query)).toEqual(expectedTerms)
  })

  it('reads a bracket inside a bracket as one flat bracket', () => {
    expect(describeTerms('a (b OR (c OR d))')).toEqual(['a', 'b', 'c', 'd'])
  })
})

describe('isQueryOnlyExcludedWords with NOT and %', () => {
  it('is true when NOT or % leaves out every term', () => {
    expect(isQueryOnlyExcludedWords('NOT courier')).toBe(true)
    expect(isQueryOnlyExcludedWords('% courier')).toBe(true)
  })

  it('is false when a term comes before the NOT', () => {
    expect(isQueryOnlyExcludedWords('courier NOT trafficker')).toBe(false)
  })
})

describe('getSearchQueryTerms with connectors', () => {
  it.each([
    '/3',
    'w/3',
    'W/3',
    'near/3',
    'NEAR/3',
    '+3',
    'pre/3',
    'onear/3',
    '/s',
    'w/s',
    '+s',
    'pre/s',
    '/p',
    'w/p',
    '+p',
    'pre/p',
    '&',
    '/0',
    '/25',
    '/26',
    '/50',
  ])('drops the connector %s from the terms', (connector) => {
    expect(describeTerms(`law ${connector} order`)).toEqual(['law', 'order'])
  })

  it('excludes the word after a negated connector', () => {
    expect(describeTerms('trust NOT w/5 charitable')).toEqual([
      'trust',
      '-charitable',
    ])
  })

  it('keeps a word joined to a negated connector by another connector excluded, as the api requires it', () => {
    expect(describeTerms('trust NOT w/5 charitable /3 purpose')).toEqual([
      'trust',
      '-charitable',
      'purpose',
    ])
  })

  it('reads a negated same-paragraph connector as a plain exclusion', () => {
    expect(describeTerms('trust NOT /p charitable')).toEqual([
      'trust',
      '-charitable',
    ])
    expect(describeTerms('trust NOT /50 charitable')).toEqual([
      'trust',
      '-charitable',
    ])
  })
})

describe('getSearchQueryTerms with left-out units', () => {
  it.each([
    ['% income /3 tax', ['-income', '-tax']],
    ['% income /3 (tax OR duty) rate', ['-income', '-tax', '-duty', 'rate']],
    ['(% a /3 b) /2 c', ['-a', '-b', 'c']],
    ['% income /p tax', ['-income', '-tax']],
    ['% income & tax', ['-income', '-tax']],
    ['% income /50 tax', ['-income', '-tax']],
    ['tax % income /p rate', ['tax', '-income', '-rate']],
    ['% income /3 tax /p rate', ['-income', '-tax', '-rate']],
    ['% income /p tax rate', ['-income', '-tax', 'rate']],
    [
      'trust NOT /p charitable /p purpose',
      ['trust', '-charitable', '-purpose'],
    ],
  ])('reads %s as %j', (query, expectedTerms) => {
    expect(describeTerms(query)).toEqual(expectedTerms)
  })

  it('is only excluded words when a left-out unit holds every term', () => {
    expect(isQueryOnlyExcludedWords('% income /3 tax')).toBe(true)
    expect(isQueryOnlyExcludedWords('% income /p tax')).toBe(true)
  })

  it('is not only excluded words when a term sits outside the unit', () => {
    expect(isQueryOnlyExcludedWords('tax % income /3 tax')).toBe(false)
    expect(isQueryOnlyExcludedWords('tax % income /p rate')).toBe(false)
  })
})

describe('getSearchQueryTerms with wildcard words and #word', () => {
  it.each(['crim!', 'crim*', 'Moham*d', 'organi?ation', 'crim!n?l'])(
    'reads %s as one wildcard term',
    (query) => {
      expect(getSearchQueryTerms(query)).toEqual([
        {
          words: [query],
          isQuoted: false,
          isExcluded: false,
          isWildcard: true,
        },
      ])
    }
  )

  it.each([
    ['co!', ['co']],
    ['co*op', ['co*op']],
    ['cr!m!', ['cr!m']],
  ])('reads %s as the plain word it was before', (query, expectedWords) => {
    expect(getSearchQueryTerms(query)).toEqual([
      {
        words: expectedWords,
        isQuoted: false,
        isExcluded: false,
        isWildcard: false,
      },
    ])
  })

  it.each([
    'A*STAR',
    'A*STAR,',
    "'A*STAR'",
    '(A*STAR)',
    '"A*STAR"',
    '#A*STAR',
    "A*STAR's",
    'A*STAR’s',
  ])('reads %s as the quoted name', (query) => {
    expect(describeTerms(query)).toEqual(['"A*STAR"'])
  })

  it('leaves out an excluded name with an asterisk', () => {
    expect(getSearchQueryTerms('-A*STAR')).toEqual([
      {
        words: ['A*STAR'],
        isQuoted: true,
        isExcluded: true,
        isWildcard: false,
      },
    ])
  })

  it('reads #word as the quoted word', () => {
    expect(describeTerms('#negligence')).toEqual(['"negligence"'])
  })

  it('reads a wildcard word in quotes as the quoted word', () => {
    expect(describeTerms('"crim!"')).toEqual(['"crim"'])
    expect(getSearchQueryTerms('"crim!"')[0].isWildcard).toBe(false)
  })
})

describe('getSingleUnquotedWord with marks', () => {
  it('is undefined for a wildcard word and a #word', () => {
    expect(getSingleUnquotedWord('crim!')).toBeUndefined()
    expect(getSingleUnquotedWord('#negligence')).toBeUndefined()
  })
})

describe('hasRequiredWord', () => {
  it.each([
    'race AND riots 1969',
    '"race riots" 1969',
    'race riots OR unrest',
    'crim! 1969',
  ])('is true for %s', (query) => {
    expect(hasRequiredWord(query)).toBe(true)
  })

  it.each([
    'race riots 1969',
    'fall-from-height deaths',
    'LAW AND ORDER IN SINGAPORE',
  ])('is false for %s', (query) => {
    expect(hasRequiredWord(query)).toBe(false)
  })
})

describe('hasSearchOperatorWord', () => {
  it.each(['law /3 order', 'law NEAR order', 'crim!', '#negligence'])(
    'is true for %s',
    (query) => {
      expect(hasSearchOperatorWord(query)).toBe(true)
    }
  )

  it('is false for NEAR in a title in capitals', () => {
    expect(hasSearchOperatorWord('ROADS NEAR SINGAPORE GENERAL HOSPITAL')).toBe(
      false
    )
  })

  it('keeps a trailing year with a wildcard word from splitting off', () => {
    expect(getTrailingYear('crim! 1984', 2026)).toBeUndefined()
  })
})

describe('isSearchBeforeSpacedWords', () => {
  it.each([
    ['2004-03-31', undefined],
    ['2012-09-09', undefined],
    [undefined, '2011-04-11'],
    ['2026-12-25', '2011-04-11'],
    ['2004-03-31', '2015-08-18'],
  ])(
    'is true when the dates end %s and the Parliament ends %s',
    (dateTo, parliamentLastSittingDate) => {
      expect(isSearchBeforeSpacedWords(dateTo, parliamentLastSittingDate)).toBe(
        true
      )
    }
  )

  it.each([
    [undefined, undefined],
    ['2012-09-10', undefined],
    [undefined, '2015-08-18'],
  ])(
    'is false when the dates end %s and the Parliament ends %s',
    (dateTo, parliamentLastSittingDate) => {
      expect(isSearchBeforeSpacedWords(dateTo, parliamentLastSittingDate)).toBe(
        false
      )
    }
  )
})

describe('hasOnlyOrOperator', () => {
  it.each(['carbon OR tax', ' carbon  OR tax ', 'housing OR rental OR resale'])(
    'is true for %s',
    (query) => {
      expect(hasOnlyOrOperator(query)).toBe(true)
    }
  )

  it.each([
    'carbon tax',
    'carbon or tax',
    'hawker rent OR lease',
    'rent OR lease hawker',
    'carbon OR',
    'CARBON OR ELECTRICITY',
    'carbon OR tax -levy',
    'carbon OR "goods and services"',
    'carbon OR tax AND levy',
    'carbon OR tax NOT levy',
    'carbon OR tax*',
    'carbon -tax',
  ])('is false for %s', (query) => {
    expect(hasOnlyOrOperator(query)).toBe(false)
  })
})

describe('hasPlainWordOutsideQuotes', () => {
  it.each([
    'housing',
    'carbon tax',
    'carbon OR tax',
    '"carbon tax" levy',
    '"carbon tax" OR levy',
  ])('is true for %s', (query) => {
    expect(hasPlainWordOutsideQuotes(query)).toBe(true)
  })

  it.each([
    '"carbon tax"',
    '“carbon tax”',
    '#housing',
    '"carbon tax" OR "goods and services"',
    '"carbon tax" -levy',
    'hous*',
  ])('is false for %s', (query) => {
    expect(hasPlainWordOutsideQuotes(query)).toBe(false)
  })
})

describe('replaceUnquotedWords', () => {
  const replacements = new Map([['center', '"center"']])

  it.each([
    ['center workers', '"center" workers'],
    ['Center, workers', '"center", workers'],
    ['(center OR hall) workers', '("center" OR hall) workers'],
    ['“community center” center', '"community center" "center"'],
  ])('replaces the word in %s', (query, replaced) => {
    expect(replaceUnquotedWords(query, replacements)).toBe(replaced)
  })

  it.each(['"center"', '-center', '#center', 'centers', 'center*'])(
    'leaves %s as typed',
    (query) => {
      expect(replaceUnquotedWords(query, replacements)).toBe(query)
    }
  )
})
