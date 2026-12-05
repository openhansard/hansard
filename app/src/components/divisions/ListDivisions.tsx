import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { TextDivisionQuestion } from '@/components/divisions/TextDivisionQuestion'
import { VISITED_EMPHASISED_LINK_CLASS_NAME } from '@/constants/constants'
import { isDivisionOnBill } from '@/lib/divisionQuestion'
import { formatSittingDate } from '@/lib/format'
import { buildSpeechAnchorId } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListDivisionsProps {
  divisions: DivisionData[]
}

function renderTitle(division: DivisionData) {
  if (division.report_slug === null) return division.report_title
  return (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug: division.report_slug }}
      hash={
        division.speech_ordinal === null
          ? undefined
          : buildSpeechAnchorId(division.speech_ordinal)
      }
      hashScrollIntoView={false}
      className={VISITED_EMPHASISED_LINK_CLASS_NAME}
    >
      {division.report_title}
    </Link>
  )
}

export function ListDivisions({ divisions }: ListDivisionsProps) {
  return (
    <ol>
      {divisions.map((division) => (
        <li
          key={division.id}
          className="border-separator flex flex-col gap-1 border-b py-3 last:border-b-0"
        >
          {renderTitle(division)}
          {division.question !== null &&
            !isDivisionOnBill(division.report_type, division.question.text) && (
              <TextDivisionQuestion question={division.question} />
            )}
          <span className="text-muted-foreground flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
            <span>{formatSittingDate(division.sitting_date)}</span>
            <span>{division.printed_counts}</span>
          </span>
        </li>
      ))}
    </ol>
  )
}
