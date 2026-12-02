import type { MinistryIndexRenameData } from '@/api/offices/getAllMinistries'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { MINISTRIES_NOTES_LABEL } from '@/constants/ministries/constants'
import { formatSourceUrlHost } from '@/lib/format'
import type { MinistryFootnote } from '@/lib/ministries'
import {
  formatMinistryNoteRenameLine,
  getMinistryNoteId,
  getMinistrySourceReportSlug,
} from '@/lib/ministries'
import { Link } from '@tanstack/react-router'

interface ListMinistryNotesProps {
  footnotes: MinistryFootnote[]
}

export function ListMinistryNotes({ footnotes }: ListMinistryNotesProps) {
  if (footnotes.length === 0) return null

  function renderSource(rename: MinistryIndexRenameData) {
    const reportSlug = getMinistrySourceReportSlug(rename.source_url)
    if (reportSlug !== null) {
      return (
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug }}
          className={UNDERLINED_LINK_CLASS_NAME}
        >
          Hansard
        </Link>
      )
    }
    return (
      <LinkExternal href={rename.source_url}>
        {formatSourceUrlHost(rename.source_url)}
      </LinkExternal>
    )
  }

  return (
    <section
      aria-label={MINISTRIES_NOTES_LABEL}
      className="border-separator text-muted-foreground border-t pt-4 text-sm"
    >
      <ol className="max-w-prose list-decimal space-y-3 pl-5">
        {footnotes.map((footnote) => (
          <li
            key={footnote.number}
            id={getMinistryNoteId(footnote.number)}
            className="space-y-1"
          >
            <p className="text-foreground font-medium">{footnote.entry.name}</p>
            <ul className="space-y-1">
              {footnote.entry.renames.map((rename) => (
                <li
                  key={`${rename.earlier_name}-${rename.effective_date_printed}`}
                >
                  <span className="text-foreground">
                    {formatMinistryNoteRenameLine(rename)}
                  </span>{' '}
                  {renderSource(rename)}
                </li>
              ))}
            </ul>
          </li>
        ))}
      </ol>
    </section>
  )
}
