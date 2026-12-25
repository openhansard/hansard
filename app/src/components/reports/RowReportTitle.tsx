import { PopoverDivision } from '@/components/reports/PopoverDivision'
import { Badge } from '@/components/ui/badge'
import {
  TEXT_NOT_IN_ARCHIVE_LABEL,
  VISITED_LINK_CLASS_NAME,
} from '@/constants/constants'
import type { ReportType } from '@/constants/reports/enums'
import { isTextPublished } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface RowReportTitleProps {
  reportSlug: string
  title: string
  subtitle: string
  readingLabel?: string
  reportType: ReportType
  sittingDate: string
  divisionCount: number
  isTextAvailable?: boolean
  hash?: string
  markers?: ReactNode
}

export function RowReportTitle({
  reportSlug,
  title,
  subtitle,
  readingLabel = '',
  reportType,
  sittingDate,
  divisionCount,
  isTextAvailable,
  hash,
  markers,
}: RowReportTitleProps) {
  return (
    <>
      <Link
        to="/reports/$reportSlug"
        params={{ reportSlug }}
        hash={hash}
        hashScrollIntoView={false}
        className={VISITED_LINK_CLASS_NAME}
      >
        {title}
      </Link>
      {markers}
      {subtitle !== '' && (
        <span className="text-muted-foreground ml-3">{subtitle}</span>
      )}
      {readingLabel !== '' && (
        <span className="text-muted-foreground ml-3">{readingLabel}</span>
      )}
      {isTextAvailable === false &&
        isTextPublished(reportType, sittingDate) && (
          <span className="ml-3 inline-block align-middle">
            <Badge variant="outline">{TEXT_NOT_IN_ARCHIVE_LABEL}</Badge>
          </span>
        )}
      {divisionCount > 0 && (
        <span className="ml-3 inline-block align-middle">
          <PopoverDivision divisionCount={divisionCount} />
        </span>
      )}
    </>
  )
}
