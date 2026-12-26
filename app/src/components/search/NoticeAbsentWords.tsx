import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { LinkSearchNote } from '@/components/search/LinkSearchNote'
import type { AbsentWordsNotice } from '@/lib/spellingNotice'
import { SearchX } from 'lucide-react'

interface NoticeAbsentWordsProps {
  titleStart: string
  absentWordsNotice: AbsentWordsNotice
}

export function NoticeAbsentWords({
  titleStart,
  absentWordsNotice: { absentPhrase, suggestion },
}: NoticeAbsentWordsProps) {
  return (
    <NoticeEmpty
      icon={SearchX}
      title={`${titleStart} ${absentPhrase}`}
      description={
        suggestion && (
          <LinkSearchNote
            linkLabel={suggestion.linkLabel}
            linkSearch={{ q: suggestion.linkWords }}
          />
        )
      }
      level="h3"
    />
  )
}
