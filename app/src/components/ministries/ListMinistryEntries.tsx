import type { MinistryIndexEntryData } from '@/api/offices/getAllMinistries'
import { HeadingSection } from '@/components/layout/HeadingSection'
import {
  NUMBER_LOCALE,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { MINISTRY_PRIME_MINISTERS_OFFICE_NAME } from '@/constants/ministries/constants'
import {
  formatMinistryHolderLines,
  formatMinistryVacancy,
  formatMinistryYears,
} from '@/lib/ministries'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListMinistryEntriesProps {
  headingId: string
  heading: string
  entries: MinistryIndexEntryData[]
  isFormer: boolean
}

function getEntryLines(
  entry: MinistryIndexEntryData,
  isFormer: boolean
): string[] {
  if (isFormer) {
    return [
      formatMinistryYears(entry.first_sitting_date, entry.last_sitting_date),
    ]
  }
  const holderLines = formatMinistryHolderLines(
    entry.holders,
    entry.name === MINISTRY_PRIME_MINISTERS_OFFICE_NAME
  )
  if (entry.vacant_since === null) return holderLines
  return [...holderLines, formatMinistryVacancy(entry.vacant_since)]
}

export function ListMinistryEntries({
  headingId,
  heading,
  entries,
  isFormer,
}: ListMinistryEntriesProps) {
  if (entries.length === 0) return null

  return (
    <section aria-labelledby={headingId} className="space-y-2">
      <HeadingSection
        id={headingId}
        name={heading}
        headingClassName="font-serif text-lg lg:text-xl"
      >
        {heading} ({entries.length.toLocaleString(NUMBER_LOCALE)})
      </HeadingSection>
      <ul className="gap-x-8 text-sm leading-6 sm:columns-2 lg:columns-3">
        {entries.map((entry) => (
          <li key={entry.slug} className="break-inside-avoid pb-2">
            <Link
              to="/ministries/$ministrySlug"
              params={{ ministrySlug: entry.slug }}
              className={cn(UNDERLINED_LINK_CLASS_NAME, 'text-base')}
            >
              {entry.name}
            </Link>
            {getEntryLines(entry, isFormer).map((line) => (
              <p key={line} className="text-muted-foreground text-xs">
                {line}
              </p>
            ))}
          </li>
        ))}
      </ul>
    </section>
  )
}
