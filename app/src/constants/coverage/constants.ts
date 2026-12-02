import { SCRAPER_SOURCE_CODE_URL, SOURCE_CODE_URL } from '@/constants/constants'

export const METHODS_LAST_REVISED = '2026-12-01'

export const OFFICE_DATES_DEFINITION =
  'The first and last sittings whose attendance list prints this office beside the name. They are not the dates of appointment or of leaving office.'

export const METHODS_TERMS_SECTION_ID = 'terms'

export const METHODS_ATTRIBUTION_HEADING_ID = 'attribution'

export const METHODS_ANNEX_SECTION_ID = 'annex'

export const ERROR_SHARE_TO_PARLIAMENT_ELEVEN = '0.07%'

export const ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN = '0.02%'

export const LEGISLATIVE_ASSEMBLY_LAST_SITTING = '1965-06-16'

export const PARLIAMENT_ONE_FIRST_SITTING = '1965-12-08'

export const CHANGEOVER_YEAR = 1965

export const SCRAPER_REPORTS_URL = `${SCRAPER_SOURCE_CODE_URL}/tree/master/docs/report`

export const DATA_LOSS_REGISTER_URL = `${SCRAPER_SOURCE_CODE_URL}/blob/master/docs/data-loss-register.md`

export const HOW_THIS_WAS_BUILT_URL = `${SOURCE_CODE_URL}/blob/master/docs/how-this-was-built.md`

export const CORRECTIONS_LOG_URL = `${SOURCE_CODE_URL}/blob/master/docs/corrections.md`

export const ORIENTATION_PARAGRAPHS = [
  {
    language: 'ms',
    text: 'Open Hansard ialah arkib tidak rasmi berbahasa Inggeris sahaja bagi perbahasan Dewan Perundangan dan Parlimen Singapura sejak 22 April 1955. Arkib ini menyalin teks Laporan Rasmi Parlimen, membahagi setiap laporan ketika penutur bertukar, dan memautkan ucapan kepada penuturnya jika dikenal pasti. Ucapan bahasa Melayu, Mandarin atau Tamil dipaparkan dalam terjemahan Inggeris Laporan Rasmi dengan bahasa asal dinyatakan.',
  },
  {
    language: 'zh',
    text: 'Open Hansard 是一个非官方的档案库，以英语作为唯一的收录语言，收录自1955年4月22日以来新加坡立法议会及国会的辩论内容。这个档案库从国会的《正式议事记录》复制文字，在每一位新的发言者开始讲话的地方，将每一份议事记录分成不同的发言；如果能够辨认出讲话的人是谁，就将有关发言与作出这段发言的人关联起来。使用马来语、华语或淡米尔语发表的讲话，在这里呈现的是《正式议事记录》所刊载的英语翻译，并标明讲话时所使用的语言。',
  },
  {
    language: 'ta',
    text: 'Open Hansard அதிகாரப்பூர்வமற்ற காப்பகம். இதில் 22 ஏப்ரல் 1955 முதல் சிங்கப்பூர் சட்டசபை, நாடாளுமன்ற விவாதங்கள் ஆங்கிலத்தில் மட்டும் உள்ளன. நாடாளுமன்ற அதிகாரத்துவ அறிக்கையை நகலெடுத்து, ஒவ்வொன்றையும் பேசுபவர் மாறும்போது பிரித்து, அடையாளம் தெரிந்தவருடன் உரையை இணைக்கிறது. மலாய், மாண்டரின், தமிழ் உரைகள் அதன் ஆங்கில மொழிபெயர்ப்பில் மொழிக் குறிப்புடன் உள்ளன.',
  },
] as const

// NOTE: every block carries the same facts and renders at about the same length as the English, so a change to one means rewriting and measuring all four. api/middleware/page_text.py holds the same templates for crawlers
export const COVERAGE_SUMMARY_TEMPLATES = [
  {
    language: 'en',
    template:
      "The archive covers debates of the Legislative Assembly and Parliament from {first} to {last}, with {reports} reports from {sittings} sittings, {paragraphs} paragraphs and {people} people. It copies text from Parliament's Official Report.",
  },
  {
    language: 'ms',
    template:
      'Arkib ini meliputi perbahasan Dewan Perundangan dan Parlimen dari {first} hingga {last}, dengan {reports} laporan daripada {sittings} sidang, {paragraphs} perenggan dan {people} orang. Teks disalin daripada Laporan Rasmi Parlimen.',
  },
  {
    language: 'zh',
    template:
      '这个档案库收录了立法议会及国会从{first}至{last}期间的辩论内容。其中收录的{sittings}次会议共有{reports}份议事记录，合计{paragraphs}个文字段落，涉及{people}人。这里收录的文字，是从国会所出版的《正式议事记录》中复制而来的。',
  },
  {
    language: 'ta',
    template:
      'காப்பகத்தில் {first} முதல் {last} வரை சட்டசபை, நாடாளுமன்ற விவாதங்கள்: {sittings} கூட்டங்களின் {reports} அறிக்கைகள், {paragraphs} பத்திகள், {people} பேர். பனுவல் நாடாளுமன்ற அதிகாரத்துவ அறிக்கையின் நகல்.',
  },
] as const

export const COVERAGE_SUMMARY_GRID_CLASS_NAME =
  'grid gap-4 lg:grid-cols-2 lg:gap-x-12 lg:gap-y-6'

export const TAKEDOWN_DEADLINE_WORKING_DAYS = 2
