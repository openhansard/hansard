import type {
  PersonPutForwardData,
  PutForwardPersonData,
  PutForwardResultData,
} from '@/api/people/getPersonPutForward'
import { LINK_CLASS_NAME } from '@/constants/constants'
import {
  PUT_FORWARD_CANNOT_BE_MOVED_WORDS,
  PUT_FORWARD_EXTRACT_CLOSE_QUOTE,
  PUT_FORWARD_EXTRACT_OPEN_QUOTE,
  PUT_FORWARD_NOTE_ALSO_IN_NAME,
  PUT_FORWARD_NOTE_ALSO_IN_NAMES,
  PUT_FORWARD_NOTE_MOVED_BY,
  PUT_FORWARD_NOTE_ON_BEHALF_OF,
  PUT_FORWARD_NOTE_SECOND_READING_MOVED_BY,
  PUT_FORWARD_OUTCOME_LABELS,
  PUT_FORWARD_RESULT_AMENDED_BY,
  PUT_FORWARD_RESULT_AMENDMENT,
  PUT_FORWARD_RESULT_AMENDMENTS,
  PUT_FORWARD_RESULT_AS_AMENDED_BY,
  PUT_FORWARD_RESULT_ON,
  PUT_FORWARD_RESULT_OTHERS,
  PUT_FORWARD_RESULT_RULED,
  PUT_FORWARD_RESULT_SOME_AMENDMENTS,
} from '@/constants/putForward/constants'
import {
  PutForwardKind,
  PutForwardOutcome,
  PutForwardRole,
} from '@/constants/putForward/enums'
import { formatSittingDate, getNameListSeparator } from '@/lib/format'
import { getPutForwardResults } from '@/lib/personPutForward'
import { buildPersonSlug, buildSpeechAnchorId } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'
import { Fragment } from 'react'

const NOTE_SEPARATOR = ', '
const LAST_OUTCOME_SEPARATOR = ' or '

interface TextPutForwardNoteProps {
  row: PersonPutForwardData
}

function renderPerson(person: PutForwardPersonData) {
  return (
    <Link
      to="/people/$personSlug"
      params={{
        personSlug: buildPersonSlug(person.person_id, person.person_slug),
      }}
      className={LINK_CLASS_NAME}
    >
      {person.person_name}
    </Link>
  )
}

function renderPeople(people: PutForwardPersonData[]) {
  return people.map((person, personIndex) => (
    <Fragment key={person.person_id}>
      {getNameListSeparator(personIndex, people.length)}
      {renderPerson(person)}
    </Fragment>
  ))
}

function getNotes(row: PersonPutForwardData): ReactNode[] {
  const notes: ReactNode[] = []
  if (row.role === PutForwardRole.STAND_IN) {
    if (row.minister !== null) {
      notes.push(
        <>
          {PUT_FORWARD_NOTE_ON_BEHALF_OF} {renderPerson(row.minister)}
        </>
      )
    } else if (row.on_behalf_of !== null) {
      notes.push(`${PUT_FORWARD_NOTE_ON_BEHALF_OF} ${row.on_behalf_of}`)
    }
    return notes
  }
  if (row.role === PutForwardRole.ALSO_NAMED) {
    if (row.mover !== null) {
      notes.push(
        <>
          {PUT_FORWARD_NOTE_MOVED_BY} {renderPerson(row.mover)}
        </>
      )
    }
    return notes
  }
  if (row.on_behalf_of !== null) {
    notes.push(`${PUT_FORWARD_NOTE_ON_BEHALF_OF} ${row.on_behalf_of}`)
  }
  if (row.also_named.length > 0) {
    notes.push(
      <>
        {row.also_named.length === 1
          ? PUT_FORWARD_NOTE_ALSO_IN_NAME
          : PUT_FORWARD_NOTE_ALSO_IN_NAMES}{' '}
        {renderPeople(row.also_named)}
      </>
    )
  }
  if (row.second_reading_mover !== null) {
    notes.push(
      <>
        {PUT_FORWARD_NOTE_SECOND_READING_MOVED_BY}{' '}
        {renderPerson(row.second_reading_mover)}
      </>
    )
  }
  if (row.extract !== null) {
    notes.push(
      `${PUT_FORWARD_EXTRACT_OPEN_QUOTE}${row.extract}${PUT_FORWARD_EXTRACT_CLOSE_QUOTE}`
    )
  }
  return notes
}

function renderOutcome(result: PutForwardResultData) {
  const isRuledInPrintedWords =
    result.outcome === PutForwardOutcome.CANNOT_BE_MOVED &&
    result.printed_text !== null &&
    result.printed_text.includes(PUT_FORWARD_CANNOT_BE_MOVED_WORDS)
  return (
    <>
      {isRuledInPrintedWords && `${PUT_FORWARD_RESULT_RULED} `}
      <Link
        to="/reports/$reportSlug"
        params={{ reportSlug: result.report_slug }}
        hash={buildSpeechAnchorId(result.speech_ordinal)}
        hashScrollIntoView={false}
        className={LINK_CLASS_NAME}
      >
        {isRuledInPrintedWords
          ? `${PUT_FORWARD_EXTRACT_OPEN_QUOTE}${PUT_FORWARD_CANNOT_BE_MOVED_WORDS}${PUT_FORWARD_EXTRACT_CLOSE_QUOTE}`
          : PUT_FORWARD_OUTCOME_LABELS[result.outcome]}
      </Link>
    </>
  )
}

function getOutcomeSeparator(index: number, count: number): string {
  if (index === 0) return ''
  return index === count - 1 ? LAST_OUTCOME_SEPARATOR : NOTE_SEPARATOR
}

function getAmendmentsLabel(result: PutForwardResultData): string {
  if (result.is_some) return PUT_FORWARD_RESULT_SOME_AMENDMENTS
  return result.is_several
    ? PUT_FORWARD_RESULT_AMENDMENTS
    : PUT_FORWARD_RESULT_AMENDMENT
}

function getAmendmentResultNotes(results: PutForwardResultData[]): ReactNode[] {
  const [firstResult, ...otherResults] = results
  const notes: ReactNode[] = [
    <>
      {getAmendmentsLabel(firstResult)} {renderOutcome(firstResult)}
    </>,
  ]
  if (otherResults.length > 0) {
    notes.push(
      <>
        {PUT_FORWARD_RESULT_OTHERS}{' '}
        {otherResults.map((result, resultIndex) => (
          <Fragment key={result.outcome}>
            {getOutcomeSeparator(resultIndex, otherResults.length)}
            {renderOutcome(result)}
          </Fragment>
        ))}
      </>
    )
  }
  return notes
}

function getResultNotes(row: PersonPutForwardData): ReactNode[] {
  const results = getPutForwardResults(row)
  if (results.length === 0) return []
  if (row.kind === PutForwardKind.AMENDMENT) {
    return getAmendmentResultNotes(results)
  }
  const [result] = results
  const isAgreedAsAmended =
    result.outcome === PutForwardOutcome.AGREED_AS_AMENDED
  const notes: ReactNode[] = [
    <>
      {renderOutcome(result)}
      {isAgreedAsAmended && row.amended_by.length > 0 && (
        <>
          {' '}
          {PUT_FORWARD_RESULT_AS_AMENDED_BY} {renderPeople(row.amended_by)}
        </>
      )}
      {result.sitting_date !== row.sitting_date &&
        ` ${PUT_FORWARD_RESULT_ON} ${formatSittingDate(result.sitting_date)}`}
    </>,
  ]
  if (!isAgreedAsAmended && row.amended_by.length > 0) {
    notes.push(
      <>
        {PUT_FORWARD_RESULT_AMENDED_BY} {renderPeople(row.amended_by)}
      </>
    )
  }
  return notes
}

export function TextPutForwardNote({ row }: TextPutForwardNoteProps) {
  return [...getNotes(row), ...getResultNotes(row)].map((note, noteIndex) => (
    <Fragment key={noteIndex}>
      {NOTE_SEPARATOR}
      {note}
    </Fragment>
  ))
}
