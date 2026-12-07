import { FormFilterActs } from '@/components/acts/FormFilterActs'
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
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ACTS_INDEX_TAB_LABELS } from '@/constants/acts/constants'
import { ActsIndexTab } from '@/constants/acts/enums'

const ACT_ROW_COUNT = 8

interface SkeletonActsProps {
  tab: ActsIndexTab
  typedTitle: string
  onChangeTab: (nextTab: string) => void
  onChangeTitle: (nextTitle: string) => void
}

function renderCount() {
  return (
    <div role="status">
      <p className="text-muted-foreground text-sm">
        <SkeletonInline className="h-3.5 w-10" /> Acts
      </p>
    </div>
  )
}

export function SkeletonActs({
  tab,
  typedTitle,
  onChangeTab,
  onChangeTitle,
}: SkeletonActsProps) {
  return (
    <div className="space-y-6">
      <FormFilterActs value={typedTitle} onChange={onChangeTitle} />
      <Tabs value={tab} onValueChange={onChangeTab} className="gap-4">
        <TabsList
          variant="line"
          className="flex-wrap group-data-[orientation=horizontal]/tabs:h-auto"
        >
          <TabsTrigger value={ActsIndexTab.A_TO_Z}>
            {ACTS_INDEX_TAB_LABELS[ActsIndexTab.A_TO_Z]}
          </TabsTrigger>
          <TabsTrigger value={ActsIndexTab.BY_YEAR}>
            {ACTS_INDEX_TAB_LABELS[ActsIndexTab.BY_YEAR]}
          </TabsTrigger>
        </TabsList>
        <TabsContent value={ActsIndexTab.A_TO_Z}>
          <div className="space-y-2">
            {renderCount()}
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
          </div>
        </TabsContent>
        <TabsContent value={ActsIndexTab.BY_YEAR}>
          <div className="space-y-2">
            {renderCount()}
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
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}
