import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { ListAssemblyNote } from '@/components/people/ListAssemblyNote'
import { ListHandAliasNote } from '@/components/people/ListHandAliasNote'
import { ListSeatNote } from '@/components/people/ListSeatNote'
import { ListSpellingNote } from '@/components/people/ListSpellingNote'
import {
  NOTES_HEADING,
  NOTES_HEADING_ID,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { TWICE_MARKED_REF_LETTERS } from '@/constants/people/constants'
import { formatPartyAffiliationStart, formatSourceUrlHost } from '@/lib/format'
import { getPartyNoteId, groupFootnoteFactsBySource } from '@/lib/utils'
import type {
  AssemblyNote,
  HandAliasNote,
  NumberedSeatNote,
  PartyAffiliationData,
  PartyNote,
  PersonNameSpellingData,
} from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

function getPartyAffiliationSourceKey(
  partyAffiliation: PartyAffiliationData
): string {
  return (
    partyAffiliation.source_report?.report_slug ??
    partyAffiliation.source_url ??
    ''
  )
}

interface ListPartyNotesProps {
  notes: PartyNote[]
  nameSpellings?: PersonNameSpellingData[]
  summaryPartyNoteNumber?: number
  personName?: string
  handAliasNote?: HandAliasNote
  seatNotes?: NumberedSeatNote[]
  summarySeatNoteNumber?: number
  assemblyNotes?: AssemblyNote[]
}

export function ListPartyNotes({
  notes,
  nameSpellings = [],
  summaryPartyNoteNumber,
  personName = '',
  handAliasNote,
  seatNotes = [],
  summarySeatNoteNumber,
  assemblyNotes = [],
}: ListPartyNotesProps) {
  const hasSpellingNote = nameSpellings.length > 0

  if (
    notes.length === 0 &&
    !hasSpellingNote &&
    handAliasNote === undefined &&
    seatNotes.length === 0 &&
    assemblyNotes.length === 0
  ) {
    return null
  }

  function renderSource(partyAffiliation: PartyAffiliationData) {
    if (partyAffiliation.source_report !== null) {
      return (
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug: partyAffiliation.source_report.report_slug }}
          className={UNDERLINED_LINK_CLASS_NAME}
        >
          Hansard
        </Link>
      )
    }
    if (partyAffiliation.source_url !== null) {
      return (
        <LinkExternal href={partyAffiliation.source_url}>
          {formatSourceUrlHost(partyAffiliation.source_url)}
        </LinkExternal>
      )
    }
    return null
  }

  function renderBracketedSource(partyAffiliation: PartyAffiliationData) {
    const source = renderSource(partyAffiliation)
    if (source === null) return null
    return <> ({source})</>
  }

  function renderSourceRun(run: PartyAffiliationData[]) {
    return run.map((partyAffiliation, index) => (
      <Fragment
        key={`${partyAffiliation.started_on}-${partyAffiliation.party}`}
      >
        {' '}
        <span className="text-foreground">
          {`${formatPartyAffiliationStart(partyAffiliation)}, ${partyAffiliation.party}.`}
        </span>{' '}
        {partyAffiliation.event}
        {index === run.length - 1 && renderBracketedSource(partyAffiliation)}
      </Fragment>
    ))
  }

  return (
    <section aria-labelledby={NOTES_HEADING_ID} className="space-y-4">
      <HeadingSection
        id={NOTES_HEADING_ID}
        name={NOTES_HEADING}
        className={SECTION_HEADING_ROW_CLASS_NAME}
        headingClassName={SECTION_HEADING_CLASS_NAME}
      />
      <ol className="text-muted-foreground max-w-prose list-decimal space-y-3 pl-5 text-sm">
        {hasSpellingNote && <ListSpellingNote nameSpellings={nameSpellings} />}
        {notes.map((note) => {
          const noteId = getPartyNoteId(note.number)
          return (
            <li key={note.number} id={noteId}>
              <p>
                <LinkFootnoteBack
                  noteId={noteId}
                  refLetters={
                    note.number === summaryPartyNoteNumber
                      ? TWICE_MARKED_REF_LETTERS
                      : []
                  }
                />
                {groupFootnoteFactsBySource(
                  note.partyAffiliations,
                  getPartyAffiliationSourceKey
                ).flatMap(renderSourceRun)}
              </p>
            </li>
          )
        })}
        {handAliasNote !== undefined && (
          <ListHandAliasNote
            personName={personName}
            handAliasNote={handAliasNote}
          />
        )}
        {seatNotes.map((seatNote) => (
          <ListSeatNote
            key={seatNote.number}
            seatNote={seatNote}
            isTwiceMarked={seatNote.number === summarySeatNoteNumber}
          />
        ))}
        {assemblyNotes.map((assemblyNote) => (
          <ListAssemblyNote key={assemblyNote.id} assemblyNote={assemblyNote} />
        ))}
      </ol>
    </section>
  )
}
