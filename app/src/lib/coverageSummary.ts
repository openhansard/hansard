import { NUMBER_LOCALE } from '@/constants/constants'
import { COVERAGE_SUMMARY_TEMPLATES } from '@/constants/coverage/constants'
import { formatSittingDate } from '@/lib/format'
import { parseISO } from 'date-fns'

type CoverageLanguage = (typeof COVERAGE_SUMMARY_TEMPLATES)[number]['language']

interface CoverageSummaryFigures {
  firstSittingDate: string
  lastSittingDate: string
  reportCount: number
  sittingCount: number
  paragraphCount: number
  personCount: number
}

interface CoverageSummaryParagraph {
  language: CoverageLanguage
  text: string
}

// NOTE: spelled out rather than read from Intl, so every browser prints the same words as api/middleware/page_text.py
const MALAY_MONTH_NAMES = [
  'Januari',
  'Februari',
  'Mac',
  'April',
  'Mei',
  'Jun',
  'Julai',
  'Ogos',
  'September',
  'Oktober',
  'November',
  'Disember',
]

const TAMIL_MONTH_NAMES = [
  'ஜனவரி',
  'பிப்ரவரி',
  'மார்ச்',
  'ஏப்ரல்',
  'மே',
  'ஜூன்',
  'ஜூலை',
  'ஆகஸ்ட்',
  'செப்டம்பர்',
  'அக்டோபர்',
  'நவம்பர்',
  'டிசம்பர்',
]

const SUMMARY_SLOT = /\{(\w+)\}/g

export function formatCoverageDate(
  sittingDate: string,
  language: CoverageLanguage
): string {
  const date = parseISO(sittingDate)
  const day = date.getDate()
  const year = date.getFullYear()
  switch (language) {
    case 'en':
      return formatSittingDate(sittingDate)
    case 'ms':
      return `${day} ${MALAY_MONTH_NAMES[date.getMonth()]} ${year}`
    case 'zh':
      return `${year}年${date.getMonth() + 1}月${day}日`
    case 'ta':
      return `${day} ${TAMIL_MONTH_NAMES[date.getMonth()]} ${year}`
  }
}

export function getCoverageSummaryParagraphs(
  figures: CoverageSummaryFigures
): CoverageSummaryParagraph[] {
  return COVERAGE_SUMMARY_TEMPLATES.map(({ language, template }) => {
    const slotValues: Record<string, string> = {
      first: formatCoverageDate(figures.firstSittingDate, language),
      last: formatCoverageDate(figures.lastSittingDate, language),
      reports: figures.reportCount.toLocaleString(NUMBER_LOCALE),
      sittings: figures.sittingCount.toLocaleString(NUMBER_LOCALE),
      paragraphs: figures.paragraphCount.toLocaleString(NUMBER_LOCALE),
      people: figures.personCount.toLocaleString(NUMBER_LOCALE),
    }
    return {
      language,
      text: template.replace(
        SUMMARY_SLOT,
        (_slot, name: string) => slotValues[name]
      ),
    }
  })
}
