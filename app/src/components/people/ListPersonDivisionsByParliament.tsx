import type { DissentData } from '@/api/dissents/getAllDissents'
import type { PersonDivisionData } from '@/api/people/getPersonDivisions'
import { ListVotesByParliament } from '@/components/divisions/ListVotesByParliament'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { TablePersonDivisions } from '@/components/people/TablePersonDivisions'
import {
  PERSON_DIVISIONS_EMPTY_DESCRIPTION,
  PERSON_DIVISIONS_EMPTY_TITLE,
  PERSON_DIVISIONS_NAME_SLOT,
} from '@/constants/divisions/constants'
import { getPersonVotes, type PersonVote } from '@/lib/personDivisions'
import { FileText } from 'lucide-react'
import { useMemo } from 'react'

interface ListPersonDivisionsByParliamentProps {
  personDivisions: PersonDivisionData[]
  dissents: DissentData[]
  personId: number
  personName: string
}

function renderTable(votes: PersonVote[]) {
  return <TablePersonDivisions votes={votes} />
}

export function ListPersonDivisionsByParliament({
  personDivisions,
  dissents,
  personId,
  personName,
}: ListPersonDivisionsByParliamentProps) {
  const votes = useMemo(
    () => getPersonVotes(personDivisions, dissents, personId),
    [personDivisions, dissents, personId]
  )

  if (votes.length === 0) {
    return (
      <NoticeEmpty
        icon={FileText}
        title={PERSON_DIVISIONS_EMPTY_TITLE}
        description={PERSON_DIVISIONS_EMPTY_DESCRIPTION.replace(
          PERSON_DIVISIONS_NAME_SLOT,
          personName
        )}
        level="h3"
      />
    )
  }

  return (
    <ListVotesByParliament
      votes={votes}
      renderTable={renderTable}
      sectionId="votes"
    />
  )
}
