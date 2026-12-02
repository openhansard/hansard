import { LinkExternal } from '@/components/layout/LinkExternal'
import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { SPELLING_NOTE_ID } from '@/constants/people/constants'
import { PersonNameSpellingKind } from '@/constants/people/enums'
import { splitSpellingNote } from '@/lib/spellingNote'
import type {
  PersonNameSpellingData,
  SpellingNoteSegment,
} from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

const REPORT_PATH_PREFIX = '/reports/'

function renderSegment({ text, url }: SpellingNoteSegment) {
  if (url === undefined) return text
  if (url.startsWith(REPORT_PATH_PREFIX)) {
    return (
      <Link
        to="/reports/$reportSlug"
        params={{ reportSlug: url.slice(REPORT_PATH_PREFIX.length) }}
        className={UNDERLINED_LINK_CLASS_NAME}
      >
        {text}
      </Link>
    )
  }
  return <LinkExternal href={url}>{text}</LinkExternal>
}

interface ListSpellingNoteProps {
  nameSpellings: PersonNameSpellingData[]
}

export function ListSpellingNote({ nameSpellings }: ListSpellingNoteProps) {
  const hasTransliteration = nameSpellings.some(
    ({ kind }) => kind === PersonNameSpellingKind.TRANSLITERATION
  )

  return (
    <li id={SPELLING_NOTE_ID}>
      <p>
        <LinkFootnoteBack noteId={SPELLING_NOTE_ID} />
        {nameSpellings.map(({ spelling, note }) => (
          <Fragment key={spelling}>
            {' '}
            <span className="text-foreground">{`${spelling}.`}</span>{' '}
            {splitSpellingNote(note).map((segment, index) => (
              <Fragment key={index}>{renderSegment(segment)}</Fragment>
            ))}
          </Fragment>
        ))}
        {hasTransliteration &&
          ' The two are the same name, written in English letters in different ways.'}
      </p>
    </li>
  )
}
