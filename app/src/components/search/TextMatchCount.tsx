import { TextWordFormsNote } from '@/components/search/TextWordFormsNote'
import { NUMBER_LOCALE } from '@/constants/constants'
import type { AddedSpellingsNotice } from '@/lib/spellingNotice'
import type { ReactNode } from 'react'

interface TextMatchCountProps {
  shownCount?: number
  totalCount: number
  isTotalCapped: boolean
  singularNoun: string
  pluralNoun: string
  hasWordFormsNote: boolean
  exactWord: string | undefined
  addedSpellingsNotice: AddedSpellingsNotice | undefined
  sortControl: ReactNode
}

export function TextMatchCount({
  shownCount,
  totalCount,
  isTotalCapped,
  singularNoun,
  pluralNoun,
  hasWordFormsNote,
  exactWord,
  addedSpellingsNotice,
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
            Showing {shownCount.toLocaleString(NUMBER_LOCALE)} of {totalPhrase}{' '}
            {noun}
          </p>
        )}
        {sortControl}
      </div>
      {hasWordFormsNote && (
        <TextWordFormsNote
          exactWord={exactWord}
          addedSpellingsNotice={addedSpellingsNotice}
        />
      )}
    </div>
  )
}
