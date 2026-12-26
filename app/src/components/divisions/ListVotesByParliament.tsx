import { HeadingSection } from '@/components/layout/HeadingSection'
import { formatParliament } from '@/lib/format'
import { type ReactNode, useMemo } from 'react'

export interface ParliamentVote {
  parliament_number: number
}

interface ListVotesByParliamentProps<TVote extends ParliamentVote> {
  votes: TVote[]
  renderTable: (votes: TVote[]) => ReactNode
  sectionId?: string
}

interface ParliamentVoteGroup<TVote extends ParliamentVote> {
  parliamentNumber: number
  votes: TVote[]
}

function groupVotesByParliament<TVote extends ParliamentVote>(
  votes: TVote[]
): ParliamentVoteGroup<TVote>[] {
  const groups: ParliamentVoteGroup<TVote>[] = []
  for (const vote of votes) {
    const lastGroup: ParliamentVoteGroup<TVote> | undefined =
      groups[groups.length - 1]
    if (lastGroup?.parliamentNumber === vote.parliament_number) {
      lastGroup.votes.push(vote)
    } else {
      groups.push({
        parliamentNumber: vote.parliament_number,
        votes: [vote],
      })
    }
  }
  return groups
}

export function ListVotesByParliament<TVote extends ParliamentVote>({
  votes,
  renderTable,
  sectionId,
}: ListVotesByParliamentProps<TVote>) {
  const groups = useMemo(() => groupVotesByParliament(votes), [votes])

  return (
    <div className="space-y-8">
      {groups.map((group) => (
        <div key={group.parliamentNumber} className="space-y-2">
          <HeadingSection
            id={
              sectionId === undefined
                ? `parliament-${group.parliamentNumber}`
                : `${sectionId}-parliament-${group.parliamentNumber}`
            }
            name={formatParliament(group.parliamentNumber)}
            level={sectionId === undefined ? 'h2' : 'h3'}
            headingClassName="font-serif text-lg lg:text-xl"
          />
          {renderTable(group.votes)}
        </div>
      ))}
    </div>
  )
}
