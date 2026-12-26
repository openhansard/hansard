import { LinkExternal } from '@/components/layout/LinkExternal'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { ABOUT_NOT_OFFICIAL_SECTION_ID } from '@/constants/about/constants'
import {
  API_DOCS_URL,
  CONTACT_EMAIL,
  LINK_CLASS_NAME,
  OFFICIAL_RECORD_SEARCH_URL,
  OWNER_SITE_URL,
  SITE_NAME,
  SOURCE_CODE_URL,
} from '@/constants/constants'
import { ORIENTATION_PARAGRAPHS } from '@/constants/coverage/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { cn } from '@/lib/utils'
import { createFileRoute, Link } from '@tanstack/react-router'
import { ArrowUpRight } from 'lucide-react'

const PAGE_TITLE = 'About'

const PROSE_LINK_CLASS_NAME = cn(
  LINK_CLASS_NAME,
  'underline underline-offset-4'
)

const LIST_LINK_CLASS_NAME = cn(
  LINK_CLASS_NAME,
  'inline-block py-1 any-pointer-coarse:py-2'
)

const ABOUT_LINK_COLUMNS = [
  [
    {
      id: 'parliament-links-heading',
      heading: 'Parliament',
      links: [
        { label: 'How Parliament works', to: '/about/how-parliament-works' },
        { label: 'Official Report', href: OFFICIAL_RECORD_SEARCH_URL },
      ],
    },
  ],
  [
    {
      id: 'site-links-heading',
      heading: 'The site',
      listClassName: 'gap-x-8 sm:columns-2',
      links: [
        { label: 'Coverage', to: '/about/coverage' },
        { label: 'Policies', to: '/about/policies' },
        { label: "What's new", to: '/about/changes' },
        { label: 'AI assistants', to: '/about/ai-assistants' },
        { label: 'Support the site', to: '/support' },
        { label: 'GitHub', href: SOURCE_CODE_URL },
        { label: 'API', href: API_DOCS_URL },
      ],
    },
  ],
] as const

export const Route = createFileRoute('/about/')({
  component: function PageAbout() {
    useDocumentTitle(PAGE_TITLE)

    return (
      <div className="space-y-8">
        <PageHeader
          title={`About ${SITE_NAME}`}
          breadcrumb={
            <Breadcrumb>
              <BreadcrumbList>
                <BreadcrumbItem>
                  <BreadcrumbLink asChild>
                    <Link to="/">Home</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbPage>{PAGE_TITLE}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />

        <div
          id={ABOUT_NOT_OFFICIAL_SECTION_ID}
          className="grid gap-4 lg:grid-cols-2 lg:gap-x-12 lg:gap-y-6"
        >
          <p className="min-w-0">
            {SITE_NAME} is an unofficial, English-only archive of debates in
            Singapore&apos;s Legislative Assembly and Parliament since 22 April
            1955. It copies Parliament&apos;s Official Report and links speeches
            to people where it can tell who spoke. Speeches given in Malay,
            Mandarin, or Tamil appear here in the English translation from the
            record, marked with the language used.
          </p>
          {ORIENTATION_PARAGRAPHS.map((paragraph) => (
            <p
              key={paragraph.language}
              lang={paragraph.language}
              className="min-w-0 max-sm:hidden"
            >
              {paragraph.text}
            </p>
          ))}
        </div>

        <div className="grid gap-6 lg:grid-cols-2 lg:gap-12">
          {ABOUT_LINK_COLUMNS.map((column) => (
            <div key={column[0].id} className="space-y-6">
              {column.map((group) => (
                <section key={group.id} aria-labelledby={group.id}>
                  <h2
                    id={group.id}
                    className="text-foreground mb-1 text-sm font-semibold"
                  >
                    {group.heading}
                  </h2>
                  <ul
                    className={cn(
                      'listClassName' in group && group.listClassName
                    )}
                  >
                    {group.links.map((link) => (
                      <li key={link.label}>
                        {'href' in link ? (
                          <a
                            href={link.href}
                            className={LIST_LINK_CLASS_NAME}
                            target="_blank"
                            rel="noreferrer"
                          >
                            {link.label}
                            <ArrowUpRight
                              aria-hidden
                              className="text-muted-foreground ml-1 inline size-3 align-[-1px]"
                            />
                            <span className="sr-only">
                              {' '}
                              (opens in a new tab)
                            </span>
                          </a>
                        ) : (
                          <Link to={link.to} className={LIST_LINK_CLASS_NAME}>
                            {link.label}
                          </Link>
                        )}
                      </li>
                    ))}
                  </ul>
                </section>
              ))}
            </div>
          ))}
        </div>

        <p className="border-separator text-muted-foreground border-t pt-4 text-sm">
          I&apos;m <LinkExternal href={OWNER_SITE_URL}>Royce</LinkExternal>, and
          I run the site on my own.
          {CONTACT_EMAIL && (
            <>
              {' '}
              You can email me at{' '}
              <a
                href={`mailto:${CONTACT_EMAIL}`}
                className={PROSE_LINK_CLASS_NAME}
              >
                {CONTACT_EMAIL}
              </a>
              .
            </>
          )}
        </p>
      </div>
    )
  },
})
