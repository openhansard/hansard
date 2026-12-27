import { BreadcrumbAbout } from '@/components/about/BreadcrumbAbout'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { PageHeader } from '@/components/layout/PageHeader'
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
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  CORRECTIONS_LOG_URL,
  TAKEDOWN_DEADLINE_WORKING_DAYS,
} from '@/constants/coverage/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { formatSittingDate } from '@/lib/format'
import { createFileRoute } from '@tanstack/react-router'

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
          breadcrumb={<BreadcrumbAbout name={PAGE_TITLE} />}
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
            them as the Official Report on its website. The archive copies them,
            mistakes included. The site&apos;s code is open source under the MIT
            licence, which doesn&apos;t cover Parliament&apos;s text.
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
            Members and its names for constituencies. A Member&apos;s party is
            the one they stood for at the election.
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
            Within {TAKEDOWN_DEADLINE_WORKING_DAYS} working days of you
            reporting an error that isn&apos;t in Parliament&apos;s own copy,
            I&apos;ll fix it or hide the affected content until it&apos;s fixed.
            {CONTACT_EMAIL && (
              <>
                {' '}
                To report an error, use &quot;Report an error&quot; on the
                relevant page or email {renderContactEmailLink()}.
              </>
            )}{' '}
            The{' '}
            <LinkExternal href={CORRECTIONS_LOG_URL}>
              corrections log
            </LinkExternal>{' '}
            lists every fix to the archive.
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
            I never remove a report because a Member of Parliament, a political
            party, an election candidate, or someone acting for them asks. If
            Parliament asks, I remove it within {TAKEDOWN_DEADLINE_WORKING_DAYS}{' '}
            working days without asking for a reason. If anyone else asks, I
            weigh the harm to someone named in the report against its value as
            part of the public record.
            {CONTACT_EMAIL && (
              <>
                {' '}
                To ask me to remove a report, email {renderContactEmailLink()}.
              </>
            )}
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
            The site&apos;s own server holds your IP address briefly in memory
            to limit search traffic and never saves it. The site sets no cookies
            of its own, and Cloudflare sets a 30-minute cookie to tell bots from
            people.
          </p>
          {ANALYTICS_URL && (
            <p className="max-w-prose">
              <LinkExternal href={ANALYTICS_SITE_URL}>GoatCounter</LinkExternal>{' '}
              collects anonymous statistics about visits and stores no search
              terms or IP addresses. It also counts when you come back on a
              later day, without being told who you are or when you last
              visited.
            </p>
          )}
        </section>

        <p className="text-muted-foreground border-separator border-t pt-4 text-sm">
          Last revised {formatSittingDate(POLICIES_LAST_REVISED)}.
        </p>
      </div>
    )
  },
})
