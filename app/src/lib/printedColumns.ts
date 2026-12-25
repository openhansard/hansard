import type { SpeechData } from '@/api/reports/getReport'

export function hasPrintedColumns(speeches: SpeechData[] | undefined): boolean {
  return (
    speeches?.some((speech) => typeof speech.column_start === 'number') ?? false
  )
}
