import type { OrganisationGroupData } from '@/api/organisations/getAllOrganisations'
import { HeadingSection } from '@/components/layout/HeadingSection'
import {
  LINK_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { SearchTab } from '@/constants/search/enums'
import {
  formatOrganisationShortForm,
  formatOrganisationYears,
} from '@/lib/organisations'
import { splitIntoWords } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListOrganisationGroupsProps {
  groups: OrganisationGroupData[]
}

export function ListOrganisationGroups({
  groups,
}: ListOrganisationGroupsProps) {
  return (
    <div className="text-sm leading-6">
      {groups.map((group) => {
        const headingId =
          group.ministry_slug ?? splitIntoWords(group.heading).join('-')
        return (
          <section
            key={headingId}
            aria-labelledby={headingId}
            className="border-separator border-t py-5 first:border-t-0 first:pt-0"
          >
            <HeadingSection
              id={headingId}
              name={group.heading}
              headingClassName="font-serif text-lg font-semibold lg:text-xl"
            >
              {group.ministry_slug === null ? (
                group.heading
              ) : (
                <Link
                  to="/ministries/$ministrySlug"
                  params={{ ministrySlug: group.ministry_slug }}
                  className={LINK_CLASS_NAME}
                >
                  {group.heading}
                </Link>
              )}
            </HeadingSection>
            <ul className="gap-x-8 pt-2 sm:columns-2 lg:columns-3">
              {group.organisations.map((organisation) => {
                const shortForm = formatOrganisationShortForm(organisation)
                const years = formatOrganisationYears(organisation)
                return (
                  <li key={organisation.name} className="break-inside-avoid">
                    <Link
                      to="/search"
                      search={{
                        q: organisation.search,
                        tab: SearchTab.REPORTS,
                        from: organisation.date_from ?? undefined,
                        to: organisation.date_to ?? undefined,
                      }}
                      className={UNDERLINED_LINK_CLASS_NAME}
                    >
                      {organisation.name}
                    </Link>
                    {shortForm !== '' && (
                      <span className="text-muted-foreground">
                        {' '}
                        ({shortForm})
                      </span>
                    )}
                    {years !== '' && (
                      <p className="text-muted-foreground pb-2 text-xs">
                        {years}
                      </p>
                    )}
                  </li>
                )
              })}
            </ul>
          </section>
        )
      })}
    </div>
  )
}
