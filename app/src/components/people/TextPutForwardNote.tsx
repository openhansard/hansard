import type {
  PersonPutForwardData,
  PutForwardPersonData,
} from '@/api/people/getPersonPutForward'
import { LINK_CLASS_NAME } from '@/constants/constants'
import {
  PUT_FORWARD_EXTRACT_CLOSE_QUOTE,
  PUT_FORWARD_EXTRACT_OPEN_QUOTE,
  PUT_FORWARD_NOTE_ALSO_IN_NAME,
  PUT_FORWARD_NOTE_ALSO_IN_NAMES,
  PUT_FORWARD_NOTE_MOVED_BY,
  PUT_FORWARD_NOTE_ON_BEHALF_OF,
  PUT_FORWARD_NOTE_SECOND_READING_MOVED_BY,
} from '@/constants/putForward/constants'
import { PutForwardRole } from '@/constants/putForward/enums'
import { getNameListSeparator } from '@/lib/format'
import { buildPersonSlug } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'
import { Fragment } from 'react'

const NOTE_SEPARATOR = ', '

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

export function TextPutForwardNote({ row }: TextPutForwardNoteProps) {
  return getNotes(row).map((note, noteIndex) => (
    <Fragment key={noteIndex}>
      {NOTE_SEPARATOR}
      {note}
    </Fragment>
  ))
}
