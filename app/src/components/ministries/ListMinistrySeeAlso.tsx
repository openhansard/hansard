import type { MinistrySeeAlsoData } from '@/api/offices/getMinistry'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkMinistrySource } from '@/components/ministries/LinkMinistrySource'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { SEE_ALSO_HEADING } from '@/constants/ministries/constants'
import { formatMinistrySeeAlsoLine } from '@/lib/ministries'
import { Link } from '@tanstack/react-router'

const SEE_ALSO_HEADING_ID = 'see-also'

interface ListMinistrySeeAlsoProps {
  seeAlsos: MinistrySeeAlsoData[]
}

function renderSeeAlsoLine(seeAlso: MinistrySeeAlsoData) {
  const line = formatMinistrySeeAlsoLine(seeAlso)
  const nameStart = line.indexOf(seeAlso.name)
  return (
    <>
      {line.slice(0, nameStart)}
      <Link
        to="/ministries/$ministrySlug"
        params={{ ministrySlug: seeAlso.slug }}
        className={UNDERLINED_LINK_CLASS_NAME}
      >
        {seeAlso.name}
      </Link>
      {line.slice(nameStart + seeAlso.name.length)}
    </>
  )
}

export function ListMinistrySeeAlso({ seeAlsos }: ListMinistrySeeAlsoProps) {
  return (
    <section aria-labelledby={SEE_ALSO_HEADING_ID} className="space-y-2">
      <HeadingSection
        id={SEE_ALSO_HEADING_ID}
        name={SEE_ALSO_HEADING}
        headingClassName="font-serif text-xl lg:text-2xl"
      />
      <ul>
        {seeAlsos.map((seeAlso) => (
          <li
            key={`${seeAlso.direction}-${seeAlso.slug}-${seeAlso.effective_date_printed}`}
            className="border-separator space-y-1 border-b py-3 last:border-b-0"
          >
            <p>{renderSeeAlsoLine(seeAlso)}</p>
            <p className="text-muted-foreground text-sm">
              <LinkMinistrySource sourceUrl={seeAlso.source_url} />
            </p>
          </li>
        ))}
      </ul>
    </section>
  )
}
