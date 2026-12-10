import type {
  AttendanceOfficeSource,
  OfficeClass,
  OfficeMisreadNeighbourSide,
} from '@/constants/offices/enums'

export interface MinistryReferenceData {
  id: number
  name: string
}

export interface PrintEvidenceData {
  sitting_date: string
  entry_line_printed: string
  source: AttendanceOfficeSource
  extracted_at: string
}

export interface OfficeLaneData {
  name: string
  role: string
  slug: string | null
}

export interface OfficeMisreadData {
  neighbour_office_printed: string
  neighbour_side: OfficeMisreadNeighbourSide
}

export interface MinutesTitleData {
  office_printed: string
  sitting_count: number
}

export interface PrintedRangeData {
  office_printed: string
  office_class: OfficeClass
  ministries: MinistryReferenceData[]
  lanes: OfficeLaneData[]
  sitting_count: number
  first_print: PrintEvidenceData
  last_print: PrintEvidenceData
  misread: OfficeMisreadData | null
  minutes_titles: MinutesTitleData[]
}
