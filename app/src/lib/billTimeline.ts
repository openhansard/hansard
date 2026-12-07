import type { ActEntryData, GetActResponse } from '@/api/acts/getAct'
import type { ReportBillActData, ReportBillData } from '@/api/reports/getReport'
import { BillStage } from '@/constants/bills/enums'
import {
  getFirstReadingIndex,
  getReportLabels,
  normaliseLawName,
} from '@/lib/actTimeline'
import { formatCount, sortBySittingDateOldestFirst } from '@/lib/utils'

export interface TimelineReading {
  reportSlug: string
  sittingDate: string
  label: string
  billTextUrl: string | null
}

export interface TimelineSelectCommitteeReport {
  parliamentReportId: number
  presentationDate: string
  pdfUrl: string
}

export type TimelineRow = TimelineReading | TimelineSelectCommitteeReport

const BILL_TITLE_BRACKETS_PATTERN = /\([^)]*\)/g
const BILL_TITLE_AMENDING_BRACKETS_PATTERN =
  /\((?:amendment[^)]*|no\.?\s*\d+)\)/gi
const BILL_WORD_PATTERN = /\s*\bbill\b/gi
const TRAILING_ACT_PATTERN = /\s+act$/

// NOTE: a law name is compared without its closing Act, since Bills always end in Bill but some laws end in Code, Charter or no word at all: the Penal Code (Amendment) Bill names the Penal Code 1871.
function getLawNameStem(lawTitle: string): string {
  return normaliseLawName(lawTitle).replace(TRAILING_ACT_PATTERN, '')
}

function getBillLawNameStem(
  billTitle: string,
  bracketsPattern: RegExp
): string {
  return getLawNameStem(
    billTitle.replace(bracketsPattern, '').replace(BILL_WORD_PATTERN, '')
  )
}

function findNamedAct(
  acts: ReportBillActData[],
  billTitle: string
): ReportBillActData | undefined {
  for (const bracketsPattern of [
    BILL_TITLE_AMENDING_BRACKETS_PATTERN,
    BILL_TITLE_BRACKETS_PATTERN,
  ]) {
    const billLawNameStem = getBillLawNameStem(billTitle, bracketsPattern)
    const namedAct = acts.find(
      (act) => getLawNameStem(act.title) === billLawNameStem
    )
    if (namedAct !== undefined) return namedAct
  }
  return undefined
}

// NOTE: the Timeline follows one Act: the Act the Bill made, else the Act its title names, else its only Act. A Bill that changed several Acts and names none follows none, since any one of them would be an arbitrary pick. The title is read first without its amending brackets, so the Land Titles (Strata) (Amendment) Bill names the Land Titles (Strata) Act, then without any brackets, so the Merchant Shipping (Miscellaneous Amendments) Bill names the Merchant Shipping Act.
export function findTimelineAct(
  bill: ReportBillData
): ReportBillActData | null {
  const madeActs = bill.acts.filter((act) => act.is_made_by_bill)
  return (
    findNamedAct(madeActs, bill.title) ??
    madeActs[0] ??
    findNamedAct(bill.acts, bill.title) ??
    (bill.acts.length === 1 ? bill.acts[0] : null)
  )
}

export function isTimelineShown(bill: ReportBillData): boolean {
  return (
    bill.acts.length > 0 ||
    bill.reports.length + bill.select_committee_reports.length > 1 ||
    (bill.bill_text_url !== null &&
      bill.reports.some((report) =>
        report.stages.includes(BillStage.FIRST_READING)
      ))
  )
}

function getTimelineRowDate(row: TimelineRow): string {
  return 'reportSlug' in row ? row.sittingDate : row.presentationDate
}

export function getBillTimelineReadings(bill: ReportBillData): TimelineRow[] {
  const reportsOldestFirst = sortBySittingDateOldestFirst(bill.reports)
  const labels = getReportLabels(reportsOldestFirst)
  const firstReadingIndex = getFirstReadingIndex(reportsOldestFirst)
  const readings = reportsOldestFirst.map((report, index): TimelineRow => ({
    reportSlug: report.report_slug,
    sittingDate: report.sitting_date,
    label: labels[index],
    billTextUrl: index === firstReadingIndex ? bill.bill_text_url : null,
  }))
  const selectCommitteeRows = bill.select_committee_reports.map(
    (report): TimelineRow => ({
      parliamentReportId: report.parliament_report_id,
      presentationDate: report.presentation_date,
      pdfUrl: report.pdf_url,
    })
  )
  return [...selectCommitteeRows, ...readings].sort((a, b) =>
    getTimelineRowDate(a).localeCompare(getTimelineRowDate(b))
  )
}

// NOTE: every Act the Bill changed bar the one the rail ends with, by title. With no such Act, every Act.
export function getTimelineOtherActs(
  bill: ReportBillData,
  leadAct: ReportBillActData | null
): ReportBillActData[] {
  return bill.acts
    .filter((act) => act.sso_code !== leadAct?.sso_code)
    .sort((a, b) => a.title.toLowerCase().localeCompare(b.title.toLowerCase()))
}

export function formatChangedActCount(actCount: number): string {
  return `Changed ${formatCount(actCount, 'Act', 'Acts')}`
}

// NOTE: the Act's entry for this Bill is its first entry whose Bill has a reading on this Bill's reports, so the rail can print the date the record gives it in force.
export function findBillEntry(
  act: GetActResponse,
  bill: ReportBillData
): ActEntryData | null {
  const reportSlugs = new Set(bill.reports.map((report) => report.report_slug))
  return (
    [...act.entries]
      .sort((a, b) => a.ordinal - b.ordinal)
      .find((entry) =>
        entry.bill?.reports.some((report) =>
          reportSlugs.has(report.report_slug)
        )
      ) ?? null
  )
}
