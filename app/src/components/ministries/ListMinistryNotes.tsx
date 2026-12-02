import { LinkMinistrySource } from '@/components/ministries/LinkMinistrySource'
import { MINISTRIES_NOTES_LABEL } from '@/constants/ministries/constants'
import type { MinistryFootnote } from '@/lib/ministries'
import {
  formatMinistryNoteRenameLine,
  getMinistryNoteId,
} from '@/lib/ministries'

interface ListMinistryNotesProps {
  footnotes: MinistryFootnote[]
}

export function ListMinistryNotes({ footnotes }: ListMinistryNotesProps) {
  if (footnotes.length === 0) return null

  return (
    <section
      aria-label={MINISTRIES_NOTES_LABEL}
      className="border-separator text-muted-foreground border-t pt-4 text-sm"
    >
      <ol className="max-w-prose list-decimal space-y-3 pl-5">
        {footnotes.map((footnote) => (
          <li
            key={footnote.number}
            id={getMinistryNoteId(footnote.number)}
            className="space-y-1"
          >
            <p className="text-foreground font-medium">{footnote.entry.name}</p>
            <ul className="space-y-1">
              {footnote.entry.renames.map((rename) => (
                <li
                  key={`${rename.earlier_name}-${rename.effective_date_printed}`}
                >
                  <span className="text-foreground">
                    {formatMinistryNoteRenameLine(rename)}
                  </span>{' '}
                  <LinkMinistrySource sourceUrl={rename.source_url} />
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
    </section>
  )
}
