import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  MINISTRIES_NOTES_HEADING,
  MINISTRIES_NOTES_HEADING_ID,
} from '@/constants/ministries/constants'
import type { MinistryFootnote } from '@/lib/ministries'
import {
  formatMinistryNoteBackLinkName,
  formatMinistryNoteOpening,
  formatMinistryNoteRenameLine,
  getMinistryNoteId,
  getMinistryNoteMarkerId,
} from '@/lib/ministries'

interface ListMinistryNotesProps {
  footnotes: MinistryFootnote[]
}

export function ListMinistryNotes({ footnotes }: ListMinistryNotesProps) {
  if (footnotes.length === 0) return null

  return (
    <section
      aria-labelledby={MINISTRIES_NOTES_HEADING_ID}
      className="space-y-2"
    >
      <HeadingSection
        id={MINISTRIES_NOTES_HEADING_ID}
        name={MINISTRIES_NOTES_HEADING}
        headingClassName="font-serif text-lg lg:text-xl"
      />
      <ol className="space-y-4 text-sm leading-6">
        {footnotes.map((footnote) => (
          <li
            key={footnote.number}
            id={getMinistryNoteId(footnote.number)}
            className="flex scroll-mt-4 gap-2"
          >
            <a
              href={`#${getMinistryNoteMarkerId(footnote.number)}`}
              aria-label={formatMinistryNoteBackLinkName(
                footnote.number,
                footnote.entry.name
              )}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              {footnote.number}
            </a>
            <div className="space-y-2">
              <p>{formatMinistryNoteOpening(footnote.entry.name)}</p>
              {footnote.entry.renames.map((rename) => (
                <div
                  key={`${rename.earlier_name}-${rename.effective_date_printed}`}
                >
                  <p>{formatMinistryNoteRenameLine(rename)}</p>
                  <p className="text-muted-foreground">
                    <LinkExternal href={rename.source_url}>
                      {rename.source_title}
                    </LinkExternal>
                  </p>
                </div>
              ))}
            </div>
          </li>
        ))}
      </ol>
    </section>
  )
}
