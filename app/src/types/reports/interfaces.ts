import type { LostCharacterNoteSource } from '@/constants/lostCharacterNotes/enums'

export interface LostCharacterReading {
  before: string
  after: string
  reading: string
  source: LostCharacterNoteSource
}

export type LostCharacterReadings = Record<string, LostCharacterReading[]>
