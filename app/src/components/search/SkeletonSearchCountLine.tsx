import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { TextWordFormsNote } from '@/components/search/TextWordFormsNote'
import type { ReactNode } from 'react'

interface SkeletonSearchCountLineProps {
  hasWordFormsNote: boolean
  exactWord: string | undefined
  pluralNoun?: string
  sortControl?: ReactNode
}

export function SkeletonSearchCountLine({
  hasWordFormsNote,
  exactWord,
  pluralNoun,
  sortControl,
}: SkeletonSearchCountLineProps) {
  return (
    <div className="space-y-2">
      <div className="flex flex-col items-start gap-2">
        <p className="text-muted-foreground text-sm">
          <SkeletonInline className="h-3.5 w-10" /> {pluralNoun}
        </p>
        {sortControl}
      </div>
      {hasWordFormsNote && (
        <div className="invisible" aria-hidden="true">
          <TextWordFormsNote exactWord={exactWord} />
        </div>
      )}
    </div>
  )
}
