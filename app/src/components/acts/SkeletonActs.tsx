import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { Skeleton } from '@/components/ui/skeleton'
import {
  Table,
  TableBody,
  TableCaption,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { ActsIndexTab } from '@/constants/acts/enums'

const ACT_ROW_COUNT = 8

interface SkeletonActsProps {
  tab: ActsIndexTab
}

// The count line and rows of one tab. The page draws the title field and the
// tabs itself, so they stay mounted while the list loads.
export function SkeletonActs({ tab }: SkeletonActsProps) {
  return (
    <div className="space-y-2">
      <div role="status">
        <p className="text-muted-foreground text-sm">
          <SkeletonInline className="h-3.5 w-10" /> Acts
        </p>
      </div>
      {tab === ActsIndexTab.BY_YEAR ? (
        <Table>
          <TableCaption className="sr-only">Acts by year</TableCaption>
          <TableHeader>
            <TableRow>
              <TableHead scope="col">Year</TableHead>
              <TableHead scope="col">Title</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {Array.from({ length: ACT_ROW_COUNT }, (_, index) => (
              <TableRow
                key={index}
                className="border-separator bg-background h-12 border-b py-4 last:border-b-0"
              >
                <TableHead
                  scope="row"
                  className="text-foreground py-3 align-top whitespace-normal tabular-nums"
                >
                  <Skeleton className="h-5 w-10" />
                </TableHead>
                <TableCell className="pt-3 align-top whitespace-normal">
                  <Skeleton className="h-6 w-full max-w-md" />
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      ) : (
        <ol>
          {Array.from({ length: ACT_ROW_COUNT }, (_, index) => (
            <li
              key={index}
              className="border-separator border-b py-2 last:border-b-0"
            >
              <Skeleton className="h-6 w-full max-w-md" />
            </li>
          ))}
        </ol>
      )}
    </div>
  )
}
