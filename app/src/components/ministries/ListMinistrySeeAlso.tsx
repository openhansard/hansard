import type { MinistrySeeAlsoData } from '@/api/offices/getMinistry'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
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
        headingClassName="font-serif text-lg lg:text-xl"
      />
      <ul className="space-y-3 text-sm leading-6">
        {seeAlsos.map((seeAlso) => (
          <li
            key={`${seeAlso.direction}-${seeAlso.slug}-${seeAlso.effective_date_printed}`}
          >
            <p>{renderSeeAlsoLine(seeAlso)}</p>
            <p className="text-muted-foreground">
              <LinkExternal href={seeAlso.source_url}>
                {seeAlso.source_title}
              </LinkExternal>
            </p>
          </li>
        ))}
      </ul>
    </section>
  )
}
