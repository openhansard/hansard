import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import type { GetReportResponse } from '@/api/reports/getReport'
import {
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { formatParliament } from '@/lib/format'
import { findLegislativeAssemblyByDate } from '@/lib/legislativeAssemblies'
import { buildLegislatureKey } from '@/lib/legislatureSeating'
import { cn } from '@/lib/utils'
import { formatSpeakerCount } from '@/lib/whoSpoke'
import { Link } from '@tanstack/react-router'

interface ListReportMetadataProps {
  report: GetReportResponse
}

export function ListReportMetadata({ report }: ListReportMetadataProps) {
  const parliaments = useGetAllParliaments()
  const legislativeAssemblyElectionYear =
    findLegislativeAssemblyByDate(
      parliaments.data?.legislative_assemblies ?? [],
      report.sitting_date
    )?.election_year ?? null
  const parliamentLabel = formatParliament(report.parliament_number)
  // An Assembly's Seats address needs its term's election year, which comes with the Parliaments list, so until that loads the label is plain text, as on the sitting page
  const isLegislatureKnown =
    report.parliament_number !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER ||
    legislativeAssemblyElectionYear !== null
  const speakerCount = formatSpeakerCount(report)
  const facts = [
    {
      label: 'Parliament',
      value: isLegislatureKnown ? (
        <Link
          to="/seats/{-$legislatureKey}"
          params={{
            legislatureKey: buildLegislatureKey(
              report.parliament_number,
              legislativeAssemblyElectionYear
            ),
          }}
          className={UNDERLINED_LINK_CLASS_NAME}
        >
          {parliamentLabel}
        </Link>
      ) : (
        parliamentLabel
      ),
      isLabelHidden: true,
    },
    { label: 'Volume', value: report.volume_number },
    ...(report.sitting_number !== null
      ? [{ label: 'Sitting', value: report.sitting_number }]
      : []),
    ...(speakerCount !== null
      ? [{ label: 'Speakers', value: speakerCount, isLabelHidden: true }]
      : []),
  ]

  return (
    <dl className="text-muted-foreground flex flex-wrap gap-x-5 text-sm tabular-nums">
      {facts.map((fact) => (
        <div key={fact.label} className="flex items-baseline gap-1.5">
          <dt className={cn(fact.isLabelHidden && 'sr-only')}>{fact.label}</dt>
          <dd>{fact.value}</dd>
        </div>
      ))}
    </dl>
  )
}
