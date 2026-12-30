import { useGetAct } from '@/api/acts/getAct'
import type {
  ReportBillActData,
  ReportBillData,
  ReportLinkedBillData,
} from '@/api/reports/getReport'
import { ButtonTimelineOtherActs } from '@/components/reports/ButtonTimelineOtherActs'
import { ListTimelineActs } from '@/components/reports/ListTimelineActs'
import { ListTimelineReadings } from '@/components/reports/ListTimelineReadings'
import { PopoverTimelineMenu } from '@/components/reports/PopoverTimelineMenu'
import { RowTimelineAct } from '@/components/reports/RowTimelineAct'
import { BILL_TIMELINE_LABEL } from '@/constants/bills/constants'
import {
  findBillEntry,
  findTimelineAct,
  formatChangedActCount,
  getBillTimelineRows,
  getTimelineBill,
  getTimelineOtherActs,
} from '@/lib/billTimeline'

interface RowTimelineLeadActProps {
  bill: ReportLinkedBillData
  act: ReportBillActData
}

// NOTE: the Act's answer can run to 159 KB (the Income Tax Act), so the lead Act is fetched when the menu opens, only for the date this Bill's entry came into force. While it loads, if it fails, or where the record gives no date, the row reads Made if the Bill made the Act and Changed otherwise.
function RowTimelineLeadAct({ bill, act }: RowTimelineLeadActProps) {
  const { data } = useGetAct({ sso_code: act.sso_code })
  return (
    <RowTimelineAct
      ssoCode={act.sso_code}
      title={act.title}
      isMadeByBill={act.is_made_by_bill}
      inForceDate={
        data ? (findBillEntry(data, bill)?.commencement_date ?? null) : null
      }
    />
  )
}

interface PopoverTimelineProps {
  bill: ReportBillData
  reportSlug: string
  align: 'start' | 'end'
}

export function PopoverTimeline({
  bill,
  reportSlug,
  align,
}: PopoverTimelineProps) {
  const timelineBill = getTimelineBill(bill)
  const leadAct = findTimelineAct(timelineBill)
  const otherActs = getTimelineOtherActs(timelineBill, leadAct)
  return (
    <PopoverTimelineMenu label={BILL_TIMELINE_LABEL} align={align}>
      <ListTimelineReadings
        rows={getBillTimelineRows(bill)}
        reportSlug={reportSlug}
        tail={
          leadAct !== null && (
            <RowTimelineLeadAct bill={timelineBill} act={leadAct} />
          )
        }
      />
      {leadAct !== null && otherActs.length > 0 && (
        <ButtonTimelineOtherActs acts={otherActs} />
      )}
      {leadAct === null && otherActs.length > 0 && (
        <div className="border-separator border-t py-1">
          <p className="text-muted-foreground px-4 pt-2 pb-1 text-sm">
            {formatChangedActCount(otherActs.length)}
          </p>
          <ListTimelineActs acts={otherActs} />
        </div>
      )}
    </PopoverTimelineMenu>
  )
}
