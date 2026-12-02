import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { LinkMinistrySource } from '@/components/ministries/LinkMinistrySource'
import { NOTES_HEADING, NOTES_HEADING_ID } from '@/constants/constants'
import type { MinistryFootnote } from '@/lib/ministries'
import {
  formatMinistryNoteRenameLine,
  getMinistryNoteId,
} from '@/lib/ministries'
import { groupFootnoteFactsBySource } from '@/lib/utils'
import { Fragment } from 'react'

const SECTION_HEADING_ROW_CLASS_NAME = 'border-separator border-b pb-1'

const NOTES_HEADING_CLASS_NAME = 'font-serif text-lg lg:text-xl'

interface ListMinistryNotesProps {
  footnotes: MinistryFootnote[]
}

export function ListMinistryNotes({ footnotes }: ListMinistryNotesProps) {
  if (footnotes.length === 0) return null

  return (
    <section aria-labelledby={NOTES_HEADING_ID} className="space-y-4">
      <HeadingSection
        id={NOTES_HEADING_ID}
        name={NOTES_HEADING}
        className={SECTION_HEADING_ROW_CLASS_NAME}
        headingClassName={NOTES_HEADING_CLASS_NAME}
      />
      <ol className="text-muted-foreground max-w-prose list-decimal space-y-3 pl-5 text-sm">
        {footnotes.map((footnote) => {
          const noteId = getMinistryNoteId(footnote.number)
          return (
            <li key={footnote.number} id={noteId}>
              <p>
                <LinkFootnoteBack noteId={noteId} />
                {groupFootnoteFactsBySource(
                  footnote.entry.renames,
                  (rename) => rename.source_url
                ).flatMap((run) =>
                  run.map((rename, index) => (
                    <Fragment
                      key={`${rename.earlier_name}-${rename.effective_date_printed}`}
                    >
                      {' '}
                      <span className="text-foreground">
                        {formatMinistryNoteRenameLine(rename)}
                      </span>
                      {index === run.length - 1 && (
                        <>
                          {' '}
                          (<LinkMinistrySource sourceUrl={rename.source_url} />)
                        </>
                      )}
                    </Fragment>
                  ))
                )}
              </p>
            </li>
          )
        })}
      </ol>
    </section>
  )
}
