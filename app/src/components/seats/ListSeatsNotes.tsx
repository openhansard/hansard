import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import {
  NOTES_HEADING,
  NOTES_HEADING_ID,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { SEATS_NOTE_NUMBER } from '@/constants/seats/constants'
import { getSeatsNoteId } from '@/lib/utils'
import type { SeatsNote } from '@/types/seats/interfaces'
import { Link } from '@tanstack/react-router'

interface ListSeatsNotesProps {
  note: SeatsNote
}

export function ListSeatsNotes({ note }: ListSeatsNotesProps) {
  const noteId = getSeatsNoteId(SEATS_NOTE_NUMBER)

  return (
    <section aria-labelledby={NOTES_HEADING_ID} className="space-y-4">
      <HeadingSection
        id={NOTES_HEADING_ID}
        name={NOTES_HEADING}
        className={SECTION_HEADING_ROW_CLASS_NAME}
        headingClassName={SECTION_HEADING_CLASS_NAME}
      />
      <ol className="text-muted-foreground max-w-prose list-decimal space-y-3 pl-5 text-sm">
        <li id={noteId}>
          <p>
            <LinkFootnoteBack noteId={noteId} />{' '}
            <span className="text-foreground">{note.text}</span> (
            <Link
              to="/reports/$reportSlug"
              params={{ reportSlug: note.reportSlug }}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              Hansard
            </Link>
            )
          </p>
        </li>
      </ol>
    </section>
  )
}
