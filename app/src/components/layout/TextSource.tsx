import { LinkExternal } from '@/components/layout/LinkExternal'
import { SOURCE_NAME } from '@/constants/constants'
import { formatSittingDate } from '@/lib/format'

interface TextSourceProps {
  sourceName?: string
  sittingDate: string | null
  officialRecordUrl: string | null
}

export function TextSource({
  sourceName = SOURCE_NAME,
  sittingDate,
  officialRecordUrl,
}: TextSourceProps) {
  const sourceText =
    sittingDate === null
      ? sourceName
      : `${sourceName}, ${formatSittingDate(sittingDate)}`

  return (
    <p className="print-source text-muted-foreground text-sm">
      Source:{' '}
      {officialRecordUrl === null ? (
        sourceText
      ) : (
        <LinkExternal href={officialRecordUrl}>{sourceText}</LinkExternal>
      )}
    </p>
  )
}
