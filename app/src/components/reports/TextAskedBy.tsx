import type { AskerData, ContinuedReportData } from '@/api/reports/getReport'
import { PopoverAskerRepeat } from '@/components/reports/PopoverAskerRepeat'
import { PopoverReadOutBy } from '@/components/reports/PopoverReadOutBy'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { getAskerNote } from '@/lib/askerRepeatNote'
import { getNameListSeparator } from '@/lib/format'
import { buildPersonSlug, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

interface TextAskedByProps {
  askers: AskerData[]
  continuedReports: ContinuedReportData[]
}

export function TextAskedBy({ askers, continuedReports }: TextAskedByProps) {
  return askers.length === 0 ? null : (
    <p className="text-muted-foreground text-sm">
      Asked by{' '}
      {askers.map((asker, askerIndex) => {
        const askerNote = getAskerNote(asker, continuedReports)
        return (
          <Fragment key={asker.person_id}>
            {getNameListSeparator(askerIndex, askers.length)}
            <Link
              to="/people/$personSlug"
              params={{
                personSlug: buildPersonSlug(asker.person_id, asker.person_slug),
              }}
              className={cn(UNDERLINED_LINK_CLASS_NAME, 'font-semibold')}
            >
              {asker.person_name}
            </Link>
            {asker.reader_person_name !== '' && (
              <>
                {' '}
                <PopoverReadOutBy
                  printedName={asker.printed_name}
                  readerName={asker.reader_person_name}
                />
              </>
            )}
            {askerNote !== null && (
              <>
                {' '}
                <PopoverAskerRepeat note={askerNote} />
              </>
            )}
          </Fragment>
        )
      })}
    </p>
  )
}
