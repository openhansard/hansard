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
} from '@/constants/about/constants'
import { ANALYTICS_SITE_URL } from '@/constants/analytics/constants'
import {
  ANALYTICS_URL,
  CONTACT_EMAIL,
  OFFICIAL_RECORD_SEARCH_URL,
  REPORT_ERROR_FORM_URL,
  RESEARCHERS_FORM_HEADING_ID,
  RESEARCHERS_FORM_URL,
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
            an MP across decades difficult. I&apos;ve spent the past three years
            building this, mostly for fun, to make Singapore&apos;s
            parliamentary record easier for anyone to look through.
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
            The archive keeps speech text and office titles as Parliament&apos;s
            online copy reads them, faults included. Parliament&apos;s printed
            record numbers its columns of text. I add notes beside two kinds of
            value I think are wrong: column numbers out of step with
            neighbouring numbers and misread office titles on a Member&apos;s
            Offices chart.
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
            The site uses one form for each member&apos;s name, constituency
            (the area they represent), and party. Names put the given name first
            and omit titles such as Dr or Mdm. Elected Members&apos; names use
            the Elections Department&apos;s spellings; constituencies use its
            division names. Member pages list other spellings found in the
            record.
          </p>
          <p className="max-w-prose">
            Parties are those on the ballot at the election that seated the
            Member. A Speaker who holds a seat shows that party. If a member
            changes party during that Parliament, a note beside the party gives
            the date, what happened, and a source.
          </p>
          <p className="max-w-prose">
            A Nominated Member, appointed rather than elected, shows
            &quot;Nominated Member of Parliament&quot;, as Parliament&apos;s
            list of Members does. &quot;Non-partisan&quot; is kept for
            Presidents, and for the Speaker and the nominated and official
            Members of the Legislative Assembly before 1963.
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
            I&apos;ll fix text that doesn&apos;t match the Official Report and
            speeches credited to the wrong person. Errors in Parliament&apos;s
            text stay as Parliament&apos;s copy reads them. The{' '}
            <LinkExternal href={CORRECTIONS_LOG_URL}>
              corrections log
            </LinkExternal>{' '}
            lists every fix, newest first, with what changed and when.{' '}
            <Link
              to="/about/coverage"
              hash={METHODS_ATTRIBUTION_HEADING_ID}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              Coverage
            </Link>{' '}
            explains the accuracy checks and their limits.
          </p>
          <p className="max-w-prose">
            You can report an error through the{' '}
            <LinkExternal href={REPORT_ERROR_FORM_URL}>
              Report an error form
            </LinkExternal>{' '}
            on GitHub, where issues are public.
            {CONTACT_EMAIL && (
              <>
                {' '}
                There are also two email options: &quot;Report an error&quot; on
                a paragraph, report page, or Member page opens an email with the
                link filled in, or you can email {renderContactEmailLink()}{' '}
                directly.
              </>
            )}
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
            Copy citation on a paragraph copies its citation, a link to the
            paragraph here, and a link to the Official Report. The copied
            citation includes the printed column number where one exists, even
            if the site marks it as a likely misprint. Copy citation on a report
            adds no column number.
          </p>
          <p className="max-w-prose">
            For a court document citing a report before 10 September 2012, you
            should include the printed column number where one exists. If the
            citation has none, find the passage in the{' '}
            <LinkExternal href={OFFICIAL_RECORD_SEARCH_URL}>
              Official Report
            </LinkExternal>{' '}
            and add its printed column number. For reports from that date
            onwards, there is no column number to add. The copied citation is
            complete as it stands: &quot;Singapore Parliamentary Debates,
            Official Report&quot;, the sitting&apos;s date in brackets, then
            &quot;vol&quot; and the volume number.
          </p>
        </section>

        <section aria-labelledby="linking" className="space-y-4">
          <HeadingSection
            id="linking"
            name="Linking to a page"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Links to reports and sittings never change.
          </p>
          <p className="max-w-prose">
            A paragraph link carries its number and first 8 words. When the link
            opens, the site checks those words. If the paragraph moved within
            the report, the link opens its new place and says so. If no
            paragraph starts with those words, the link opens the report and
            says the paragraph is no longer there. Older links ending in #s12
            carry no words to check, so an archive update can make them open a
            different paragraph.
          </p>
        </section>

        <section aria-labelledby="removal" className="space-y-4">
          <HeadingSection
            id="removal"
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
            reason. For anyone else, I&apos;ll decide whether to remove it. The
            page at that address will say &quot;Report removed&quot;, and the
            report will disappear from search, its sitting&apos;s list, and the
            pages of the people who spoke in it.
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
            Scripts and crawlers may read the site and its API at one request
            per second or slower. This limit applies to each person or
            organisation across all their scripts together. Send a User-Agent
            header identifying who runs the script or crawler and how to contact
            them, such as{' '}
            <code className="font-mono text-sm">
              research-bot (+name@example.org)
            </code>
            .
          </p>
          <p className="max-w-prose">
            Copying the whole archive through the site is not allowed, and there
            is no bulk download yet.
            {RESEARCHERS_FORM_URL && (
              <>
                {' '}
                To ask for more data, use the{' '}
                <Link to="/researchers" hash={RESEARCHERS_FORM_HEADING_ID}>
                  researchers&apos; form
                </Link>{' '}
                to describe what you need and what it is for.
              </>
            )}
          </p>
        </section>

        <section aria-labelledby="who-runs" className="space-y-4">
          <HeadingSection
            id="who-runs"
            name="Who runs the site"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            The scraper is scheduled to check for new records daily, although
            keeping it running still means paying for hosting and updating it
            when Parliament&apos;s website changes. I&apos;m currently the only
            person with access to the hosting and database accounts, which
            leaves the project dependent on me for that upkeep. I&apos;ve made
            the scraper and the site public under the MIT licence so that
            someone else could rebuild the database from Parliament&apos;s
            website and run their own copy if I stop maintaining this one.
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
            I aim to meet WCAG 2.2 at level AA, a standard for making websites
            usable by people with disabilities. Before each update, a script
            checks text, border, and focus ring colours for enough contrast
            against their intended backgrounds. After each update, an automated
            checker tests the live home page, a report, and a search.
          </p>
          <p className="max-w-prose">
            I&apos;ve tested those three pages with the keyboard alone and
            VoiceOver, the Mac screen reader, and found no problems. Automated
            checks find only some problems, and no daily screen-reader user has
            tested the site.
            {CONTACT_EMAIL && (
              <> To report a problem, email {renderContactEmailLink()}.</>
            )}
          </p>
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
            The site sets no cookies of its own. A cookie is a small file kept
            in your browser. Cloudflare, the network in front of the site, sets
            one cookie, __cf_bm, to tell bots from people; it lasts 30 minutes.
            Cloudflare and DigitalOcean, which hosts the site, see each
            request&apos;s IP address, your device&apos;s address on the
            internet.
          </p>
          {ANALYTICS_URL && (
            <>
              <p className="max-w-prose">
                The site counts visits with{' '}
                <LinkExternal href={ANALYTICS_SITE_URL}>
                  GoatCounter
                </LinkExternal>
                , which stores no IP addresses or other personal data. It
                records the page address, the site the visitor came from, the
                browser, the screen size, and the country and region. Search
                words are never sent.
              </p>
              <p className="max-w-prose">
                The site counts uses of Copy link, Copy citation, and links in
                search notes, without copied text or search words. It also
                counts displays of &quot;Search is busy&quot;. The site keeps
                your last visit&apos;s date in your browser to count return
                visits, without sending the date or anything identifying you.
                When WhatsApp, Telegram, or another app fetches a link preview,
                the site counts it under the page address and app&apos;s name.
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
