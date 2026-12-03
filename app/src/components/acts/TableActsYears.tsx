import type { ActListItem } from '@/components/acts/ListActs'
import { NoticeCountActs } from '@/components/acts/NoticeCountActs'
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  ACT_TITLE_YEAR_PATTERN,
  CONSTITUTION_SSO_CODE,
} from '@/constants/acts/constants'
import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import { Link } from '@tanstack/react-router'

interface TableActsYearsProps {
  items: ActListItem[]
}

function getTitleYear({ act }: ActListItem): number | null {
  const match = ACT_TITLE_YEAR_PATTERN.exec(act.title)
  return match === null ? null : Number(match[1])
}

// NOTE: the Attorney-General's alphabetical list puts the Constitution in Part 1, so it goes first. The same list names the Pensions (Expatriate Officers) Act among the Acts left out of the 2020 Revised Edition, so its title keeps no year, and every title without a year goes last. The year is read from the title as printed and never inferred (docs/adr/0006).
function sortItemsByYear(items: ActListItem[]): ActListItem[] {
  function getRank(item: ActListItem): number {
    if (item.act.sso_code === CONSTITUTION_SSO_CODE) return 0
    return getTitleYear(item) === null ? 2 : 1
  }
  return [...items].sort((first, second) => {
    const rankDifference = getRank(first) - getRank(second)
    if (rankDifference !== 0) return rankDifference
    const yearDifference =
      (getTitleYear(second) ?? 0) - (getTitleYear(first) ?? 0)
    if (yearDifference !== 0) return yearDifference
    return first.act.title.localeCompare(second.act.title)
  })
}

export function TableActsYears({ items }: TableActsYearsProps) {
  return (
    <div className="space-y-2">
      <NoticeCountActs count={items.length} />
      {items.length > 0 && (
        <Table>
          <TableCaption className="sr-only">Acts by year</TableCaption>
          <TableHeader>
            <TableRow>
              <TableHead scope="col">Year</TableHead>
              <TableHead scope="col">Title</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {sortItemsByYear(items).map((item) => (
              <TableRow
                key={item.act.sso_code}
                className="border-separator bg-background h-12 border-b py-4 last:border-b-0"
              >
                <TableHead
                  scope="row"
                  className="text-foreground py-3 align-top whitespace-normal tabular-nums"
                >
                  {getTitleYear(item)}
                </TableHead>
                <TableCell className="pt-3 align-top whitespace-normal">
                  <Link
                    to="/acts/$ssoCode"
                    params={{ ssoCode: item.act.sso_code }}
                    className={ENTITY_LINK_CLASS_NAME}
                  >
                    {item.act.title}
                  </Link>
                  {item.isCodeMatch && (
                    <p className="text-muted-foreground text-sm">
                      Code {item.act.sso_code}
                    </p>
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      )}
    </div>
  )
}
