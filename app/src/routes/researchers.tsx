import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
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
import { Button } from '@/components/ui/button'
import {
  RESEARCHERS_FORM_HEADING_ID,
  RESEARCHERS_FORM_URL,
  SCRAPER_SETUP_URL,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
} from '@/constants/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { createFileRoute, Link, redirect } from '@tanstack/react-router'

const PAGE_TITLE = 'For researchers'

export const Route = createFileRoute('/researchers')({
  beforeLoad: function redirectWhileFormUnset() {
    if (RESEARCHERS_FORM_URL === '') throw redirect({ to: '/' })
  },
  component: function PageResearchers() {
    useDocumentTitle(PAGE_TITLE)

    return (
      <div className="space-y-8">
        <PageHeader
          title={PAGE_TITLE}
          titleAction={<ButtonCopyLink path="/researchers" />}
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
                  <BreadcrumbLink asChild>
                    <Link to="/about">About</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbLink asChild>
                    <Link to="/about/policies">Policies</Link>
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

        <section aria-labelledby="holdings" className="space-y-4">
          <HeadingSection
            id="holdings"
            name="What the archive holds"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            If you&apos;re following a person&apos;s contributions across
            Parliaments, the archive brings their speeches together. It copies
            text from the Official Report, splits it into speeches, and links
            each to a person when the speaker label is enough to tell who spoke.
          </p>
          <p className="max-w-prose">
            The coverage page has the sample check and the known gaps.
          </p>
        </section>

        <section aria-labelledby="download" className="space-y-4">
          <HeadingSection
            id="download"
            name="Bulk data"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            The archive has no bulk download. Follow the scraper&apos;s{' '}
            <LinkExternal href={SCRAPER_SETUP_URL}>
              Setup instructions
            </LinkExternal>{' '}
            to copy reports, speeches, sittings, and members for the dates you
            crawl. Setup leaves out Bills, Acts, and their links. A full crawl
            takes more than a day.
          </p>
        </section>

        <section
          aria-labelledby={RESEARCHERS_FORM_HEADING_ID}
          className="space-y-4"
        >
          <HeadingSection
            id={RESEARCHERS_FORM_HEADING_ID}
            name="Ask for a download"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            If you want a download, tell me through the form. Your answers come
            to me, and I use them only to decide whether to offer one.
          </p>
          <Button asChild>
            <a href={RESEARCHERS_FORM_URL} target="_blank" rel="noreferrer">
              Request a download
              <span className="sr-only"> (opens in a new tab)</span>
            </a>
          </Button>
        </section>
      </div>
    )
  },
})
