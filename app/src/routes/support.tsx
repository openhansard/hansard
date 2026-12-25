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
  Table,
  TableBody,
  TableCell,
  TableFooter,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  CONTACT_EMAIL,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  HOSTING_COST_ROWS,
  HOSTING_COST_TOTAL,
  SPONSORS_PROFILE_URL,
} from '@/constants/support/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { createFileRoute, Link } from '@tanstack/react-router'

const PAGE_TITLE = 'Support the site'

const BREADCRUMB_LABEL = 'Support'

const AMOUNT_CLASS_NAME = 'text-right tabular-nums'

export const Route = createFileRoute('/support')({
  component: function PageSupport() {
    useDocumentTitle(PAGE_TITLE)

    return (
      <div className="space-y-8">
        <PageHeader
          title={PAGE_TITLE}
          titleAction={<ButtonCopyLink path="/support" />}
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
                  <BreadcrumbPage>{BREADCRUMB_LABEL}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />

        <p className="max-w-prose">
          Open Hansard costs about US$42 a month to run. If you find the site
          useful and want to chip in, you can{' '}
          <LinkExternal href={SPONSORS_PROFILE_URL}>
            sponsor it on GitHub
          </LinkExternal>
          .
        </p>

        <section aria-labelledby="costs" className="space-y-4">
          <HeadingSection
            id="costs"
            name="What it costs"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <div className="max-w-xl">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead scope="col">Part</TableHead>
                  <TableHead scope="col" className="text-right">
                    US$ a month
                  </TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {HOSTING_COST_ROWS.map((row) => (
                  <TableRow
                    key={row.part}
                    className="border-separator bg-background h-12 border-b py-4 last:border-b-0"
                  >
                    <TableHead
                      scope="row"
                      className="text-foreground h-auto py-2 whitespace-normal"
                    >
                      {row.part}
                      <span className="text-muted-foreground block font-normal">
                        {row.detail}
                      </span>
                    </TableHead>
                    <TableCell className={AMOUNT_CLASS_NAME}>
                      {row.monthlyCost}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
              <TableFooter>
                <TableRow>
                  <TableCell>Total</TableCell>
                  <TableCell className={AMOUNT_CLASS_NAME}>
                    {HOSTING_COST_TOTAL}
                  </TableCell>
                </TableRow>
              </TableFooter>
            </Table>
          </div>
        </section>

        <section aria-labelledby="who-can-sponsor" className="space-y-4">
          <HeadingSection
            id="who-can-sponsor"
            name="Who can sponsor"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            To keep Open Hansard independent, I follow three rules for funding:
          </p>
          <ul className="max-w-prose list-disc space-y-2 pl-5">
            <li>
              I accept sponsorships only from Singapore citizens giving as
              individuals, wherever they live.
            </li>
            <li>
              I don&apos;t take money from companies, other organisations,
              political parties, Members of Parliament, election candidates, or
              anyone giving on their behalf.
            </li>
            <li>
              I cap contributions at US$10 a month or US$120 a calendar year
              (January to December) per person, counting monthly and one-time
              gifts together.
            </li>
          </ul>
          <p className="max-w-prose">
            GitHub lets you enter any amount and doesn&apos;t tell me whether
            you&apos;re a citizen or who you work for. So I rely on you to keep
            to these rules.
          </p>
          <p className="max-w-prose">
            I&apos;ll cancel any sponsorship that breaks these rules. GitHub
            doesn&apos;t offer refunds, so email{' '}
            <a
              href={`mailto:${CONTACT_EMAIL}`}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              {CONTACT_EMAIL}
            </a>{' '}
            and I&apos;ll arrange one myself. I&apos;ll return the full amount
            if you&apos;re ineligible to sponsor. If you&apos;ve exceeded the
            cap, I&apos;ll return just the amount above it. I&apos;ll give any
            money left unclaimed four months after payment to the Singapore Book
            Council, a registered charity, when I publish the next financial
            statement.
          </p>
        </section>

        <section aria-labelledby="what-sponsors-get" className="space-y-4">
          <HeadingSection
            id="what-sponsors-get"
            name="What sponsors get"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            My heartfelt appreciation for keeping this site alive.
          </p>
          <p className="max-w-prose">
            Your sponsorship keeps it free for the next person who wants to see
            what their MP said, or how a Bill was debated.
          </p>
          <p className="max-w-prose">
            It won&apos;t buy a say in what the site shows. Speeches are
            credited by the rules on{' '}
            <Link to="/about/coverage" className={UNDERLINED_LINK_CLASS_NAME}>
              Coverage
            </Link>
            , whoever pays for the server.
          </p>
        </section>

        <section aria-labelledby="where-the-money-goes" className="space-y-4">
          <HeadingSection
            id="where-the-money-goes"
            name="Where the money goes"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            I keep six months of hosting, about US$254, in reserve. I use it to
            cover the bill if sponsors drop off, and the first few months if the
            database ever needs a bigger plan.
          </p>
          <p className="max-w-prose">
            Once the reserve is full and sponsorships cover the monthly bill,
            I&apos;ll close new sponsorships. I&apos;ll reopen them only when
            the reserve falls below six months. I&apos;ll keep accepting
            existing monthly sponsorships while new ones are closed, so the
            balance can run a little over six months.
          </p>
          <p className="max-w-prose">
            Every January from 2028 I&apos;ll post a financial statement
            covering what came in, what hosting cost, what I sent back, what I
            gave to the Singapore Book Council, and the balance alongside the
            cost of six months of hosting. I&apos;ll include the charity&apos;s
            receipt for any money I gave.
          </p>
        </section>
      </div>
    )
  },
})
