import { TextPutForwardNote } from '@/components/people/TextPutForwardNote'
import { NUMBER_LOCALE, VISITED_LINK_CLASS_NAME } from '@/constants/constants'
import { PUT_FORWARD_GROUP_LABELS } from '@/constants/putForward/constants'
import type { PutForwardRun } from '@/lib/personPutForward'
import { formatPutForwardDate } from '@/lib/personPutForward'
import { Link } from '@tanstack/react-router'

interface ListPutForwardRunsProps {
  runs: PutForwardRun[]
}

export function ListPutForwardRuns({ runs }: ListPutForwardRunsProps) {
  return (
    <div className="space-y-4">
      {runs.map((run) => (
        <div key={run.group}>
          <h4 className="text-muted-foreground pb-1 text-sm font-medium">
            {PUT_FORWARD_GROUP_LABELS[run.group]} (
            {run.rows.length.toLocaleString(NUMBER_LOCALE)})
          </h4>
          <ol className="list-disc space-y-2 pl-5 text-sm">
            {run.rows.map((row) => (
              <li key={row.id}>
                <Link
                  to="/reports/$reportSlug"
                  params={{ reportSlug: row.report_slug }}
                  className={VISITED_LINK_CLASS_NAME}
                >
                  {row.title}
                </Link>
                <span className="text-muted-foreground ml-3">
                  {formatPutForwardDate(row)}
                  <TextPutForwardNote row={row} />
                </span>
              </li>
            ))}
          </ol>
        </div>
      ))}
    </div>
  )
}
