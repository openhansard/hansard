// NOTE: this folder imports nothing from constants/reports, so the note code and the readings load as one lazy chunk and pull no shared module into the first-load bundle (pnpm size).
export const LOST_CHARACTER_MARK = '�'

export const LOST_CHARACTER_CONTEXT_LENGTH = 20

export const LOST_CHARACTER_REVERTED_NOTE_LEAD =
  "Parliament's copy of this report lost a character here. Before 18 December 2026, this site showed"

export const LOST_CHARACTER_REVERTED_NOTE_TAIL =
  "as a likely reading, but the true character isn't known."

export const LOST_CHARACTER_SITTING_NOTE_LEAD =
  "Parliament's copy of this report lost a character here. Parliament's copy of the whole sitting shows"

export const LOST_CHARACTER_SITTING_NOTE_TAIL = 'in the same passage.'
