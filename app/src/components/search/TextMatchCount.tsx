import { TextWordFormsNote } from '@/components/search/TextWordFormsNote'
import { NUMBER_LOCALE } from '@/constants/constants'
import type { ReactNode } from 'react'

interface TextMatchCountProps {
  shownCount?: number
  totalCount: number
  isTotalCapped: boolean
  singularNoun: string
  pluralNoun: string
  hasWords: boolean
  exactWord: string | undefined
  sortControl: ReactNode
}

export function TextMatchCount({
  shownCount,
  totalCount,
  isTotalCapped,
  singularNoun,
  pluralNoun,
  hasWords,
  exactWord,
  sortControl,
}: TextMatchCountProps) {
  const total = totalCount.toLocaleString(NUMBER_LOCALE)
  const totalPhrase = isTotalCapped ? `more than ${total}` : total
  const noun = totalCount === 1 && !isTotalCapped ? singularNoun : pluralNoun

  return (
    <div className="space-y-2">
      <div className="flex flex-col items-start gap-2">
        {shownCount === undefined ? (
          <p role="status" className="text-muted-foreground text-sm">
            {totalPhrase} {noun}
          </p>
        ) : (
          <p role="status" className="text-muted-foreground text-sm">
            Showing {shownCount.toLocaleString(NUMBER_LOCALE)} of {totalPhrase}
            <span className="sr-only"> {noun}</span>
          </p>
        )}
        {sortControl}
      </div>
      {hasWords && <TextWordFormsNote exactWord={exactWord} />}
    </div>
  )
}
