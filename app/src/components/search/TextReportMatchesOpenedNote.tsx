import { LinkSearchNote } from '@/components/search/LinkSearchNote'
import {
  ABSENT_WORDS_OPENED_NOTE_START,
  REPORT_MATCHES_OPENED_NOTE,
} from '@/constants/search/constants'
import type { AbsentWordsNotice } from '@/lib/spellingNotice'

interface TextReportMatchesOpenedNoteProps {
  absentWordsNotice: AbsentWordsNotice | undefined
}

export function TextReportMatchesOpenedNote({
  absentWordsNotice,
}: TextReportMatchesOpenedNoteProps) {
  if (absentWordsNotice === undefined) {
    return (
      <p className="text-muted-foreground text-sm">
        {REPORT_MATCHES_OPENED_NOTE}
      </p>
    )
  }
  const { absentPhrase, suggestion } = absentWordsNotice
  return (
    <p className="text-muted-foreground text-sm">
      {ABSENT_WORDS_OPENED_NOTE_START} {absentPhrase}.
      {suggestion && (
        <>
          {' '}
          <LinkSearchNote
            linkLabel={suggestion.linkLabel}
            linkSearch={{ q: suggestion.linkWords }}
          />
        </>
      )}
    </p>
  )
}
