import { LinkExternal } from '@/components/layout/LinkExternal'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { formatSourceUrlHost } from '@/lib/format'
import { getMinistrySourceReportSlug } from '@/lib/ministries'
import { Link } from '@tanstack/react-router'

interface LinkMinistrySourceProps {
  sourceUrl: string
}

export function LinkMinistrySource({ sourceUrl }: LinkMinistrySourceProps) {
  const reportSlug = getMinistrySourceReportSlug(sourceUrl)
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
    <LinkExternal href={sourceUrl}>
      {formatSourceUrlHost(sourceUrl)}
    </LinkExternal>
  )
}
