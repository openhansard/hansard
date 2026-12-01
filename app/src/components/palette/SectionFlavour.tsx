import { HeadingSection } from '@/components/layout/HeadingSection'
import { PALETTE_GROUPS_BY_FLAVOUR } from '@/constants/palette/constants'
import type { Flavour } from '@/constants/palette/enums'
import { cn } from '@/lib/utils'
import { GroupColours } from './GroupColours'

interface SectionFlavourProps {
  flavour: Flavour
  title: string
}

export function SectionFlavour({ flavour, title }: SectionFlavourProps) {
  const headingId = `flavour-${flavour}`

  return (
    <section
      aria-labelledby={headingId}
      className={cn(
        flavour,
        'bg-background text-foreground border-separator space-y-8 rounded-lg border p-4 sm:p-6'
      )}
    >
      <HeadingSection
        id={headingId}
        name={title}
        headingClassName="font-serif text-xl font-semibold lg:text-2xl"
      />
      {PALETTE_GROUPS_BY_FLAVOUR[flavour].map((group) => (
        <div key={group.title} className="space-y-4">
          <HeadingSection
            id={`${flavour}-${group.title.toLowerCase()}`}
            name={group.title}
            level="h3"
            headingClassName="font-serif text-lg font-semibold lg:text-xl"
          />
          <GroupColours group={group} flavourTitle={title} />
        </div>
      ))}
    </section>
  )
}
