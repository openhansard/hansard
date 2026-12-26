import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { ListDivisionsByParliament } from '@/components/divisions/ListDivisionsByParliament'
import { HeadingSection } from '@/components/layout/HeadingSection'

interface ListDivisionMatchesProps {
  titleMatches: DivisionData[]
  debateMatches: DivisionData[]
}

const SECTION_HEADING_CLASS_NAME = 'font-serif text-xl lg:text-2xl'
const TITLE_SECTION_ID = 'in-the-title'
const DEBATE_SECTION_ID = 'in-the-debate'

// The two headings tell the reader why a vote is listed, so they show only when both reasons do
export function ListDivisionMatches({
  titleMatches,
  debateMatches,
}: ListDivisionMatchesProps) {
  if (titleMatches.length === 0 || debateMatches.length === 0) {
    return (
      <ListDivisionsByParliament
        divisions={[...titleMatches, ...debateMatches]}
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
        <ListDivisionsByParliament
          divisions={titleMatches}
          sectionId={TITLE_SECTION_ID}
        />
      </section>
      <section aria-labelledby={DEBATE_SECTION_ID} className="space-y-6">
        <HeadingSection
          id={DEBATE_SECTION_ID}
          name="In the debate"
          headingClassName={SECTION_HEADING_CLASS_NAME}
        />
        <ListDivisionsByParliament
          divisions={debateMatches}
          sectionId={DEBATE_SECTION_ID}
        />
      </section>
    </div>
  )
}
