import { LinkExternal } from '@/components/layout/LinkExternal'
import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { HAND_ALIAS_NOTE_ID } from '@/constants/people/constants'
import { formatSittingDate } from '@/lib/format'
import type { HandAliasNote } from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

const SOURCE_SEPARATOR = '; '

interface ListHandAliasNoteProps {
  personName: string
  handAliasNote: HandAliasNote
}

export function ListHandAliasNote({
  personName,
  handAliasNote,
}: ListHandAliasNoteProps) {
  return (
    <li id={HAND_ALIAS_NOTE_ID}>
      <p>
        <LinkFootnoteBack noteId={HAND_ALIAS_NOTE_ID} />{' '}
        <span className="text-foreground">{`${handAliasNote.printedName}.`}</span>{' '}
        {handAliasNote.question === undefined ? (
          <>
            The attendance list of{' '}
            <Link
              to="/sittings/$sittingDate"
              params={{ sittingDate: handAliasNote.sittingDate }}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              {formatSittingDate(handAliasNote.sittingDate)}
            </Link>{' '}
            prints this name. The record never says that this is {personName}.
          </>
        ) : (
          <>
            The question of{' '}
            <Link
              to="/reports/$reportSlug"
              params={{ reportSlug: handAliasNote.question.reportSlug }}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              {formatSittingDate(handAliasNote.sittingDate)}
            </Link>{' '}
            prints this name. {handAliasNote.question.identification}
          </>
        )}{' '}
        The entry was linked to this page by hand.
        {handAliasNote.sources.length > 0 && (
          <>
            {' '}
            (
            {handAliasNote.sources.map((source, index) => (
              <Fragment key={source.url}>
                {index > 0 && SOURCE_SEPARATOR}
                <LinkExternal href={source.url}>{source.title}</LinkExternal>
              </Fragment>
            ))}
            )
          </>
        )}
      </p>
    </li>
  )
}
