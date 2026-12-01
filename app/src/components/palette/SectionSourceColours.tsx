import { HeadingSection } from '@/components/layout/HeadingSection'
import { SOURCE_COLOURS_GROUP } from '@/constants/palette/constants'
import { GroupColours } from './GroupColours'

const headingId = 'source-colours'

export function SectionSourceColours() {
  return (
    <section
      aria-labelledby={headingId}
      className="border-separator space-y-4 rounded-lg border p-4 sm:p-6"
    >
      <HeadingSection
        id={headingId}
        name={SOURCE_COLOURS_GROUP.title}
        headingClassName="font-serif text-xl font-semibold lg:text-2xl"
      />
      <GroupColours group={SOURCE_COLOURS_GROUP} />
    </section>
  )
}
