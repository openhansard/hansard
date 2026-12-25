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
import {
  POLICIES_LAST_REVISED,
  POLICIES_NAMES_SECTION_ID,
  POLICIES_PRIVACY_SECTION_ID,
  POLICIES_REMOVAL_SECTION_ID,
} from '@/constants/about/constants'
import { ANALYTICS_SITE_URL } from '@/constants/analytics/constants'
import {
  ANALYTICS_URL,
  API_DOCS_URL,
  CONTACT_EMAIL,
  OFFICIAL_RECORD_SEARCH_URL,
  REPORT_ERROR_FORM_URL,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  CORRECTIONS_LOG_URL,
  METHODS_ATTRIBUTION_HEADING_ID,
  TAKEDOWN_DEADLINE_WORKING_DAYS,
} from '@/constants/coverage/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { formatSittingDate } from '@/lib/format'
import { createFileRoute, Link } from '@tanstack/react-router'

const PAGE_TITLE = 'Policies'

function renderContactEmailLink() {
  return (
    <a href={`mailto:${CONTACT_EMAIL}`} className={UNDERLINED_LINK_CLASS_NAME}>
      {CONTACT_EMAIL}
    </a>
  )
}

export const Route = createFileRoute('/about/policies')({
  component: function PagePolicies() {
    useDocumentTitle(PAGE_TITLE)

    return (
      <div className="space-y-8">
        <PageHeader
          title={PAGE_TITLE}
          titleAction={<ButtonCopyLink path="/about/policies" />}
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
                  <BreadcrumbPage>{PAGE_TITLE}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />

        <section aria-labelledby="why" className="space-y-4">
          <HeadingSection
            id="why"
            name="Why I built it"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            I built the site to read what Members of Parliament (MPs) have said
            over the years. I wanted to know for myself whether they still stood
            by words from ten or twenty years ago, whether their views had
            changed, and which issues they cared about most.
          </p>
          <p className="max-w-prose">
            Their speeches are public on Parliament&apos;s website, but
            aren&apos;t linked to the people who gave them. That makes following
            an MP across decades difficult. I built this to make
            Singapore&apos;s parliamentary record easier for anyone to look
            through.
          </p>
        </section>

        <section aria-labelledby="conclusions" className="space-y-4">
          <HeadingSection
            id="conclusions"
            name="Leaving the conclusions to you"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            I have political views of my own, and they would inevitably
            influence any analysis I published. For that reason, the site does
            not rank MPs, compare political parties, or offer interpretations of
            the parliamentary record.
          </p>
        </section>

        <section aria-labelledby="whose" className="space-y-4">
          <HeadingSection
            id="whose"
            name="Parliament's text"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            The words belong to the Parliament of Singapore, which publishes
            them as the Official Report on its website. The archive copies that
            text. The site&apos;s code is open source under the MIT licence,
            which doesn&apos;t cover Parliament&apos;s text.
          </p>
          <p className="max-w-prose">
            The archive keeps speech text, report titles, and office titles as
            Parliament&apos;s website prints them, mistakes included. Where I
            think a column number or an office title is wrong, I leave it as
            printed and add a note beside it on report, Member, and ministry
            pages.
          </p>
        </section>

        <section
          aria-labelledby={POLICIES_NAMES_SECTION_ID}
          className="space-y-4"
        >
          <HeadingSection
            id={POLICIES_NAMES_SECTION_ID}
            name="Names, constituencies, and parties"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            The site uses the Elections Department&apos;s spellings for elected
            Members and its names for constituencies. Member pages list other
            spellings found in the record.
          </p>
          <p className="max-w-prose">
            A Member&apos;s party is the one they stood for at the election. If
            I know a Member changed party during the term, I note it with a
            link. Footnotes on Member pages explain when someone left or won a
            seat partway through a Parliament and link to the source.
          </p>
        </section>

        <section aria-labelledby="errors" className="space-y-4">
          <HeadingSection
            id="errors"
            name="Errors and corrections"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            I fix errors anywhere on the site. Within{' '}
            {TAKEDOWN_DEADLINE_WORKING_DAYS} working days of you reporting an
            error, I&apos;ll fix it or hide the affected content until it&apos;s
            fixed. I leave errors in Parliament&apos;s own text unchanged.
          </p>
          <p className="max-w-prose">
            The{' '}
            <LinkExternal href={CORRECTIONS_LOG_URL}>
              corrections log
            </LinkExternal>{' '}
            lists every fix to the archive.{' '}
            <Link
              to="/about/coverage"
              hash={METHODS_ATTRIBUTION_HEADING_ID}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              Coverage
            </Link>{' '}
            shows how often random checks found mistakes and what is known to be
            missing.
          </p>
          <p className="max-w-prose">
            To report an error,{' '}
            {CONTACT_EMAIL && (
              <>use &quot;Report an error&quot; on the relevant page, </>
            )}
            <LinkExternal href={REPORT_ERROR_FORM_URL}>
              open a public issue on GitHub
            </LinkExternal>
            {CONTACT_EMAIL && <>, or email {renderContactEmailLink()}</>}.
          </p>
        </section>

        <section aria-labelledby="citing-and-linking" className="space-y-4">
          <HeadingSection
            id="citing-and-linking"
            name="Citing the record"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Use &quot;Copy citation&quot; on a paragraph or report to copy its
            citation and links to the record.
          </p>
          <p className="max-w-prose">
            For court documents, include the column number as printed in the{' '}
            <LinkExternal href={OFFICIAL_RECORD_SEARCH_URL}>
              Official Report
            </LinkExternal>
            , where one exists. Reports after 10 March 2011 have no column
            numbers. From October 2011 to November 2016, the record prints page
            numbers instead, which this site doesn&apos;t show.
          </p>
        </section>

        <section aria-labelledby="linking" className="space-y-4">
          <HeadingSection
            id="linking"
            name="Linking to the site"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Links to reports and sittings never change.
          </p>
          <p className="max-w-prose">
            Paragraph links continue to work if a paragraph moves within a
            report. If the paragraph can no longer be found, the link opens the
            report instead.
          </p>
          <p className="max-w-prose">
            Older links ending in #s12 can open a different paragraph after an
            archive update.
          </p>
        </section>

        <section
          aria-labelledby={POLICIES_REMOVAL_SECTION_ID}
          className="space-y-4"
        >
          <HeadingSection
            id={POLICIES_REMOVAL_SECTION_ID}
            name="Removing a report"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Anyone can ask me to remove a report.
            {CONTACT_EMAIL && (
              <>
                {' '}
                Email {renderContactEmailLink()} with the report&apos;s address
                and tell me who you are.
              </>
            )}
          </p>
          <p className="max-w-prose">
            If Parliament asks, I&apos;ll remove it within{' '}
            {TAKEDOWN_DEADLINE_WORKING_DAYS} working days without asking for a
            reason. I never remove a report because a Member of Parliament, a
            political party, an election candidate, or someone acting for them
            asks. For other requests, I&apos;ll weigh the harm the report causes
            someone named in it against its value as part of the public record.
            I&apos;ll decide each case.
          </p>
          <p className="max-w-prose">
            Removing a report here doesn&apos;t remove Parliament&apos;s copy.
            Its page will say &quot;Report removed&quot;. The report will
            disappear from search and from the pages of the people who spoke in
            it.
          </p>
        </section>

        <section aria-labelledby="access" className="space-y-4">
          <HeadingSection
            id="access"
            name="Automated access"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Scripts and crawlers may read the site and{' '}
            <LinkExternal href={API_DOCS_URL}>its API</LinkExternal> at one
            request per second or slower. This limit applies to each person or
            organisation across all their scripts together. Send a User-Agent
            header identifying who runs the script or crawler and how to contact
            them, such as{' '}
            <code className="font-mono text-sm">
              research-bot (+name@example.org)
            </code>
            .
          </p>
        </section>

        <section aria-labelledby="who-runs" className="space-y-4">
          <HeadingSection
            id="who-runs"
            name="Who runs the site"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">I maintain Open Hansard independently.</p>
          <p className="max-w-prose">
            The source code is public under the MIT licence.
          </p>
        </section>

        <section aria-labelledby="accessibility" className="space-y-4">
          <HeadingSection
            id="accessibility"
            name="Accessibility"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            I aim to meet WCAG 2.2 Level AA, a web accessibility standard.
            Automated accessibility checks run with every update, and the site
            has been tested with a keyboard alone and with VoiceOver, the Mac
            screen reader.
          </p>
          {CONTACT_EMAIL && (
            <p className="max-w-prose">
              To report an accessibility issue, email {renderContactEmailLink()}
              .
            </p>
          )}
        </section>

        <section
          aria-labelledby={POLICIES_PRIVACY_SECTION_ID}
          className="space-y-4"
        >
          <HeadingSection
            id={POLICIES_PRIVACY_SECTION_ID}
            name="Privacy"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Open Hansard sets no cookies of its own. Cloudflare sets a 30-minute
            cookie to distinguish bots from people. Cloudflare and DigitalOcean
            receive visitors&apos; IP addresses. To limit search traffic, the
            site&apos;s server keeps your IP address only in memory, never on
            disk or in a log. After you stop searching for a minute, the server
            forgets your IP address the next time anyone searches. Restarting
            the server also clears it.
          </p>
          {ANALYTICS_URL && (
            <>
              <p className="max-w-prose">
                The site uses{' '}
                <LinkExternal href={ANALYTICS_SITE_URL}>
                  GoatCounter
                </LinkExternal>{' '}
                to collect anonymous statistics about visits and site usage.
                Search terms, copied text, and IP addresses are not stored by
                GoatCounter.
              </p>
              <p className="max-w-prose">
                Your browser stores the date of your last visit. If you return
                on a later day, GoatCounter counts a returning visit, but
                isn&apos;t told when you last visited.
              </p>
            </>
          )}
        </section>

        <p className="text-muted-foreground border-separator border-t pt-4 text-sm">
          Last revised {formatSittingDate(POLICIES_LAST_REVISED)}.
        </p>
      </div>
    )
  },
})
