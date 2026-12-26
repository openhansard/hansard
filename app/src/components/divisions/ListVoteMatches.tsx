import {
  ListVotesByParliament,
  type ParliamentVote,
} from '@/components/divisions/ListVotesByParliament'
import { HeadingSection } from '@/components/layout/HeadingSection'
import type { ReactNode } from 'react'

interface ListVoteMatchesProps<TVote extends ParliamentVote> {
  titleMatches: TVote[]
  debateMatches: TVote[]
  renderTable: (votes: TVote[]) => ReactNode
}

const SECTION_HEADING_CLASS_NAME = 'font-serif text-xl lg:text-2xl'
const TITLE_SECTION_ID = 'in-the-title'
const DEBATE_SECTION_ID = 'in-the-debate'

// The two headings tell the reader why a vote is listed, so they show only when both reasons do
export function ListVoteMatches<TVote extends ParliamentVote>({
  titleMatches,
  debateMatches,
  renderTable,
}: ListVoteMatchesProps<TVote>) {
  if (titleMatches.length === 0 || debateMatches.length === 0) {
    return (
      <ListVotesByParliament
        votes={[...titleMatches, ...debateMatches]}
        renderTable={renderTable}
      />
    )
  }
  return (
    <div className="space-y-12">
      <section aria-labelledby={TITLE_SECTION_ID} className="space-y-6">
        <HeadingSection
          id={TITLE_SECTION_ID}
          name="In the title"
          headingClassName={SECTION_HEADING_CLASS_NAME}
        />
        <ListVotesByParliament
          votes={titleMatches}
          renderTable={renderTable}
          sectionId={TITLE_SECTION_ID}
        />
      </section>
      <section aria-labelledby={DEBATE_SECTION_ID} className="space-y-6">
        <HeadingSection
          id={DEBATE_SECTION_ID}
          name="In the debate"
          headingClassName={SECTION_HEADING_CLASS_NAME}
        />
        <ListVotesByParliament
          votes={debateMatches}
          renderTable={renderTable}
          sectionId={DEBATE_SECTION_ID}
        />
      </section>
    </div>
  )
}
