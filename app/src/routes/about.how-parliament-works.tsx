import { BreadcrumbAbout } from '@/components/about/BreadcrumbAbout'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { PageHeader } from '@/components/layout/PageHeader'
import { NUMBERED_LIST_CLASS_NAME } from '@/constants/about/constants'
import {
  LINK_CLASS_NAME,
  NOTES_HEADING,
  NOTES_HEADING_ID,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  BILLS_INTRODUCED_URL,
  HOW_PARLIAMENT_WORKS_LAST_REVISED,
  LEARNING_RESOURCES_URL,
  LIVESTREAM_URL,
  OFFICIAL_REPORTS_URL,
  ORDER_PAPER_URL,
  VISITING_URL,
} from '@/constants/howParliamentWorks/constants'
import { LATEST_MEMBERSHIP_PARLIAMENT_NUMBER } from '@/constants/people/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { formatSittingDate } from '@/lib/format'
import { getFootnoteRefId } from '@/lib/utils'
import { createFileRoute, Link } from '@tanstack/react-router'

const PAGE_TITLE = 'How Parliament works'

const BULLET_LIST_CLASS_NAME = 'max-w-prose list-disc space-y-2 pl-5'

function renderReportLink(reportSlug: string, text: string) {
  return (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug }}
      className={UNDERLINED_LINK_CLASS_NAME}
    >
      {text}
    </Link>
  )
}

function renderSpeechLink(
  reportSlug: string,
  ordinal: number,
  anchor: string,
  text: string
) {
  return (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug }}
      search={{ s: ordinal, q: anchor }}
      className={UNDERLINED_LINK_CLASS_NAME}
    >
      {text}
    </Link>
  )
}

function getFootnoteId(footnoteNumber: number) {
  return `footnote-${footnoteNumber}`
}

function renderFootnoteMarker(footnoteNumber: number) {
  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(getFootnoteId(footnoteNumber))}
        href={`#${getFootnoteId(footnoteNumber)}`}
        aria-label={`${footnoteNumber}, footnote`}
        className={LINK_CLASS_NAME}
      >
        {footnoteNumber}
      </a>
    </sup>
  )
}

export const Route = createFileRoute('/about/how-parliament-works')({
  component: function PageHowParliamentWorks() {
    useDocumentTitle(PAGE_TITLE)

    return (
      <div className="space-y-8">
        <PageHeader
          title={PAGE_TITLE}
          titleAction={<ButtonCopyLink path="/about/how-parliament-works" />}
          breadcrumb={<BreadcrumbAbout name={PAGE_TITLE} />}
        />

        <section aria-labelledby="parliament" className="space-y-4">
          <HeadingSection
            id="parliament"
            name="What does Parliament do?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Parliament makes laws, decides what the Government may spend, and
            holds the Government to account. Members of Parliament (MPs) debate
            these matters.
          </p>
        </section>

        <section aria-labelledby="hansard" className="space-y-4">
          <HeadingSection
            id="hansard"
            name="What is the Hansard?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            The Hansard is the official written record of Parliament&apos;s
            debates. In Singapore, it is called the{' '}
            <LinkExternal href={OFFICIAL_REPORTS_URL}>
              Official Report
            </LinkExternal>
            . Its records go back to 1955, when Parliament was known as the
            Legislative Assembly. There were three elected Assemblies, chosen in
            1955, 1959, and 1963. The Assembly elected in 1963 became the First
            Parliament in December 1965.
          </p>
          <p className="max-w-prose">
            Parliament publishes a report for each sitting (a day Parliament
            meets) within seven working days. Before the sitting, it publishes
            the <LinkExternal href={ORDER_PAPER_URL}>Order Paper</LinkExternal>,
            the day&apos;s agenda.
          </p>
        </section>

        <section aria-labelledby="mps" className="space-y-4">
          <HeadingSection
            id="mps"
            name="Who are MPs?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">There are three types of MP:</p>
          <ul className={BULLET_LIST_CLASS_NAME}>
            <li>
              Elected MPs win seats at a general election or a by-election. Each
              represents a Single Member Constituency (SMC) or, as part of a
              team, a Group Representation Constituency (GRC). A GRC team
              includes at least one member of a minority community.
            </li>
            <li>
              Non-Constituency MPs (NCMPs) are opposition candidates who lost at
              the election. Seats go to the losing opposition candidates with
              the highest share of votes.
            </li>
            <li>
              Nominated MPs (NMPs) are appointed by the President to bring
              independent, non-partisan views to Parliament. A committee of
              Parliament selects the nominees.
            </li>
          </ul>
          <p className="max-w-prose">
            Elected MPs, including{' '}
            <Link
              to="/people"
              search={{ parliament: LATEST_MEMBERSHIP_PARLIAMENT_NUMBER }}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              your MP
            </Link>
            , bring their constituents&apos; concerns to Parliament.
          </p>
          <p className="max-w-prose">
            Under the Constitution, Ministers are appointed from among MPs. It
            does not rule out NCMPs or NMPs.{renderFootnoteMarker(1)}
          </p>
        </section>

        <section aria-labelledby="laws" className="space-y-4">
          <HeadingSection
            id="laws"
            name="How are laws made?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            A Bill is a proposed law, usually introduced by a Minister, though
            any MP can introduce one. It goes through three readings in
            Parliament:
          </p>
          <ol className={NUMBERED_LIST_CLASS_NAME}>
            <li>
              At the first reading, the Bill&apos;s title is read out without
              debate. Parliament publishes the text of Bills as first introduced
              on its{' '}
              <LinkExternal href={BILLS_INTRODUCED_URL}>
                Bills Introduced
              </LinkExternal>{' '}
              page.
            </li>
            <li>
              At the second reading, MPs debate the Bill&apos;s main ideas.
              Parliament usually then forms a committee of all MPs to go through
              the Bill. Any MP can propose a change to the Bill&apos;s wording,
              called an amendment. The committee votes on each amendment.
              {renderFootnoteMarker(2)}
            </li>
            <li>
              At the third reading, only minor corrections can be made to the
              Bill. Parliament then votes on whether to pass it.
            </li>
          </ol>
          <p className="max-w-prose">
            {renderReportLink(
              'bill-intro-205',
              "The Active Mobility Bill's first reading"
            )}{' '}
            and {renderReportLink('bill-281', 'its later readings')} are
            examples of these stages.
          </p>
          <p className="max-w-prose">
            Most Bills are then referred to the Presidential Council for
            Minority Rights.{renderFootnoteMarker(3)} Once the President
            approves a Bill, it becomes an Act, as the Active Mobility Bill
            became{' '}
            <Link
              to="/acts/$ssoCode"
              params={{ ssoCode: 'AMA2017' }}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              the Active Mobility Act 2017
            </Link>
            . An Act is published in the Government Gazette, the
            Government&apos;s official public register, and takes effect on
            publication or on the date stated there.
          </p>
          <p className="max-w-prose">
            An Act often sets out the main law and leaves some details to be
            filled in later, without passing a new Act. These details are called
            subsidiary legislation. The Active Mobility Bill, for example, left
            the speed limit on footpaths to subsidiary legislation. Ministers
            and government agencies make subsidiary legislation using powers
            given to them by an Act.
          </p>
          <p className="max-w-prose">
            Subsidiary legislation doesn&apos;t go through the three readings,
            but some Acts require it to be presented to Parliament. It generally
            takes effect on publication in the Government Gazette, unless
            another date is provided. MPs can ask Ministers oral or written
            questions about it in Parliament. The Minister or agency that made
            it can also change or cancel it.
          </p>
        </section>

        <section aria-labelledby="voting" className="space-y-4">
          <HeadingSection
            id="voting"
            name="How does Parliament vote?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Parliament decides most matters by voice vote: MPs call out
            &quot;Aye&quot; (yes) or &quot;No&quot;. The record does not name
            who voted which way.
          </p>
          <p className="max-w-prose">
            If an MP disagrees with the announced result, they can call for a
            counted vote (Parliament calls this a division) with the support of
            at least four other MPs. A counted vote shows how each MP voted:
            Aye, No, or abstained (did not vote either way). An MP can also have
            their disagreement noted by name without calling for a count.
          </p>
          <p className="max-w-prose">
            Constitutional amendments require a two-thirds majority at both the
            second and third readings. The presiding officer (usually the
            Speaker) therefore calls a counted vote even if no MP objects.
          </p>
          <p className="max-w-prose">
            You can browse{' '}
            <Link to="/divisions" className={UNDERLINED_LINK_CLASS_NAME}>
              past recorded votes
            </Link>{' '}
            on Open Hansard.
          </p>
        </section>

        <section aria-labelledby="spending" className="space-y-4">
          <HeadingSection
            id="spending"
            name="How does Parliament decide Government spending?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            The Minister for Finance usually presents the annual Budget in
            February, before the financial year begins on 1 April. Parliament
            debates and votes on the Government&apos;s financial policy.
          </p>
          <p className="max-w-prose">
            Parliament then sits as the Committee of Supply to consider and vote
            on each ministry&apos;s request for funds. An MP may, for example,{' '}
            {renderReportLink(
              'budget-1155',
              "propose a $100 cut to a ministry's budget"
            )}{' '}
            as a way to debate its work.
          </p>
          <p className="max-w-prose">
            At the end, Parliament passes the Supply Bill, which sets how much
            each ministry may spend in the coming financial year.
          </p>
          <p className="max-w-prose">
            After the Supply Bill passes, two select committees (the Estimates
            Committee{renderFootnoteMarker(4)} and the Public Accounts Committee
            {renderFootnoteMarker(5)}) review the Government&apos;s budget and
            spending.
          </p>
          <p className="max-w-prose">
            You can browse{' '}
            <Link to="/budgets" className={UNDERLINED_LINK_CLASS_NAME}>
              past Budgets
            </Link>{' '}
            on Open Hansard.
          </p>
        </section>

        <section aria-labelledby="account" className="space-y-4">
          <HeadingSection
            id="account"
            name="How is the Government held to account?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            MPs can hold the Government to account through questions and
            motions.
          </p>
          <p className="max-w-prose">
            First, MPs ask Ministers questions about the Government&apos;s work.
            {renderFootnoteMarker(6)} Question Time is the period at the start
            of most sittings when Ministers answer questions aloud and MPs can
            ask follow-up questions. MPs can also request written answers, which
            are published in the Official Report.
          </p>
          <p className="max-w-prose">
            In November 2019, for example, one MP asked{' '}
            {renderSpeechLink(
              'oral-answer-2079',
              1,
              'asked the minister for transport a what are',
              'what the Ministry of Transport would do to make footpaths as safe as they were before personal mobility devices were allowed on them'
            )}
            . In reply, the Government{' '}
            {renderSpeechLink(
              'oral-answer-2079',
              15,
              'like france japan and many other countries we',
              'announced that e-scooters would be banned from footpaths from the next day'
            )}
            .
          </p>
          <p className="max-w-prose">
            MPs can also question a Minister after a ministerial statement. A
            Minister chooses when to make one, on a matter of public importance
            such as a Government policy or decision. MPs can ask for
            clarification, but cannot debate it.
          </p>
          <p className="max-w-prose">
            In August 2019, for example, a ministerial statement announced{' '}
            {renderSpeechLink(
              'ministerial-statement-1196',
              16,
              'we will bring forward by six months the',
              'an earlier deadline for personal mobility devices to meet a fire and electrical safety standard'
            )}
            . MPs then asked{' '}
            {renderSpeechLink(
              'ministerial-statement-1196',
              52,
              'mr speaker sir i thank the senior minister',
              'whether more could be done about fires involving the devices'
            )}
            , and{' '}
            {renderSpeechLink(
              'ministerial-statement-1196',
              61,
              'the other question i have for the senior',
              'whether shops selling devices that failed the safety standard could be punished more heavily'
            )}
            .
          </p>
          <p className="max-w-prose">
            Second, MPs can propose motions for Parliament to decide on. A
            motion is a proposal for Parliament to act or express an opinion.
            Through motions, Parliament can endorse or criticise Government
            policies, or express an opinion on other matters. During the debate,
            any MP can propose an amendment to the motion. Parliament votes on
            each amendment first, then on the motion.
          </p>
          <p className="max-w-prose">
            In February 2013, for example, the Deputy Prime Minister proposed{' '}
            {renderSpeechLink(
              'motion-86',
              2,
              'that this house endorses paper cmd 1 of',
              "a motion to endorse a Government plan for Singapore's population"
            )}
            . After five days of debate, Parliament{' '}
            {renderSpeechLink(
              'motion-106',
              174,
              'there are 77 ayes 13 noes and one',
              'amended the motion and agreed to it by 77 votes to 13'
            )}
            .
          </p>
        </section>

        <section aria-labelledby="sitting-day" className="space-y-4">
          <HeadingSection
            id="sitting-day"
            name="What happens on a sitting day?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            A sitting day usually{renderFootnoteMarker(7)} follows this order:
          </p>
          <ol className={NUMBERED_LIST_CLASS_NAME}>
            <li>
              <strong className="font-semibold">Question Time:</strong>{' '}
              Ministers answer MPs&apos; questions at most sittings.
            </li>
            <li>
              <strong className="font-semibold">Ministerial statements:</strong>{' '}
              Parliament hears any ministerial statements.
            </li>
            <li>
              <strong className="font-semibold">New Bills:</strong> Ministers or
              other MPs introduce any new Bills.
            </li>
            <li>
              <strong className="font-semibold">Debates:</strong> MPs discuss
              any Bills or motions on the agenda.
            </li>
            <li>
              <strong className="font-semibold">Motion to adjourn:</strong>{' '}
              Parliament ends the sitting with a motion to adjourn. On this
              motion, one MP can raise one matter and a Minister can reply.
            </li>
          </ol>
          <p className="max-w-prose">
            The Speaker sets the start time, runs the sitting, decides who may
            speak, and stays impartial.
          </p>
        </section>

        <section aria-labelledby="watch" className="space-y-4">
          <HeadingSection
            id="watch"
            name="How can you watch Parliament?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            You can watch sittings live on the{' '}
            <LinkExternal href={LIVESTREAM_URL}>
              Ministry of Digital Development and Information&apos;s YouTube
              channel
            </LinkExternal>{' '}
            or from the{' '}
            <LinkExternal href={VISITING_URL}>public gallery</LinkExternal> in
            Parliament House.{renderFootnoteMarker(8)}
          </p>
        </section>

        <section aria-labelledby="you" className="space-y-4">
          <HeadingSection
            id="you"
            name="What does this mean for you?"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Parliament&apos;s decisions shape the rules you live under and how
            public money is spent. If you walk or ride on footpaths,{' '}
            {renderReportLink(
              'bill-428',
              'the debate on extending the ban to all motorised personal mobility devices'
            )}{' '}
            concerns rules that affect you.
          </p>
          <p className="max-w-prose">
            Parliament&apos;s{' '}
            <LinkExternal href={LEARNING_RESOURCES_URL}>
              learning resources
            </LinkExternal>{' '}
            explain more about MPs and how laws are made.
          </p>
          <p className="max-w-prose">
            In all, the Hansard records what MPs asked, what Ministers said, and
            what Parliament decided.
          </p>
        </section>

        <section aria-labelledby={NOTES_HEADING_ID} className="space-y-4">
          <HeadingSection
            id={NOTES_HEADING_ID}
            name={NOTES_HEADING}
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <ol className="text-muted-foreground max-w-prose list-decimal space-y-3 pl-5 text-sm">
            <li id={getFootnoteId(1)}>
              <p>
                <LinkFootnoteBack noteId={getFootnoteId(1)} /> By convention,
                Ministers are elected MPs from the party that forms the
                Government. NCMPs come from outside the Government, while NMPs
                cannot vote on Government spending Bills or a vote of no
                confidence, making either appointment highly unusual.
              </p>
            </li>
            <li id={getFootnoteId(2)}>
              <p>
                <LinkFootnoteBack noteId={getFootnoteId(2)} /> After the second
                reading, Parliament may send a Bill to a smaller group of MPs
                called a select committee instead of the committee of all MPs.
                It examines complex details or hears views from experts and
                others, can call witnesses and request documents, and reports
                back to Parliament.
              </p>
            </li>
            <li id={getFootnoteId(3)}>
              <p>
                <LinkFootnoteBack noteId={getFootnoteId(3)} /> Money Bills
                (covering only financial matters such as taxation, public
                spending, or Government loans) are exempt, as are Bills the
                Prime Minister certifies as urgent or concerning defence,
                security, public safety, peace, or good order. An urgent Bill
                must still go to the Presidential Council for Minority Rights
                after it becomes an Act.
              </p>
            </li>
            <li id={getFootnoteId(4)}>
              <p>
                <LinkFootnoteBack noteId={getFootnoteId(4)} /> The{' '}
                <strong className="font-semibold">Estimates Committee</strong>{' '}
                examines the Government&apos;s budget. It looks for ways to
                reduce costs and improve how the Government works without
                changing its existing policies. It usually reports to Parliament
                later in the year. For example, in 2026, the committee{' '}
                {renderReportLink(
                  'written-answer-na-24646',
                  'called for clearer information on whether the Pioneer, Merdeka Generation, and Majulah Package Funds would have enough money'
                )}
                .
              </p>
            </li>
            <li id={getFootnoteId(5)}>
              <p>
                <LinkFootnoteBack noteId={getFootnoteId(5)} /> The{' '}
                <strong className="font-semibold">
                  Public Accounts Committee
                </strong>{' '}
                examines how the Government has spent public money. It reviews
                the findings of the Auditor-General&apos;s Office, which audits
                the Government&apos;s accounts. The committee can ask government
                agencies to explain problems and take steps to fix them. It
                usually reports to Parliament in January, before the next
                Budget. For example, Parliament heard in February 2020 that the
                committee had{' '}
                {renderReportLink(
                  'budget-1298',
                  'asked senior officials from four ministries to explain spending problems and how they would fix them'
                )}
                .
              </p>
            </li>
            <li id={getFootnoteId(6)}>
              <p>
                <LinkFootnoteBack noteId={getFootnoteId(6)} /> MPs must usually
                send in questions at least seven full days before a sitting,
                with exceptions for urgent questions.
              </p>
            </li>
            <li id={getFootnoteId(7)}>
              <p>
                <LinkFootnoteBack noteId={getFootnoteId(7)} /> Parliament&apos;s
                rules set the usual order. The Speaker can vary that order, and
                Parliament can vote to change it.
              </p>
            </li>
            <li id={getFootnoteId(8)}>
              <p>
                <LinkFootnoteBack noteId={getFootnoteId(8)} /> Some occasions,
                such as the Opening of Parliament, are not open to the public.
              </p>
            </li>
          </ol>
        </section>

        <p className="text-muted-foreground text-sm">
          Last revised {formatSittingDate(HOW_PARLIAMENT_WORKS_LAST_REVISED)}.
        </p>
      </div>
    )
  },
})
