import { SOURCE_CODE_URL } from '@/constants/constants'

export const METHODS_LAST_REVISED = '2026-12-25'

export const OFFICE_DATES_DEFINITION =
  "Office dates are not appointment or leaving dates. They run from the first to the last sitting where the attendance list shows the office beside the person's name."

export const METHODS_TERMS_SECTION_ID = 'terms'

export const METHODS_QUESTIONS_ASKED_TERM_ID = 'questions-asked'

export const METHODS_ATTRIBUTION_HEADING_ID = 'attribution'

export const ERROR_SHARE_TO_PARLIAMENT_ELEVEN = '0.07%'

export const ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN = '0.02%'

export const SPLIT_SHARE_TO_PARLIAMENT_ELEVEN = '0.96%'

export const SPLIT_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN = '0.03%'

export const HOW_THIS_WAS_BUILT_URL = `${SOURCE_CODE_URL}/blob/master/docs/how-this-was-built.md`

export const CORRECTIONS_LOG_URL = `${SOURCE_CODE_URL}/blob/master/docs/corrections.md`

export const CHECKS_AND_GAPS_URL = `${SOURCE_CODE_URL}/blob/master/docs/checks-and-gaps.md`

export const ORIENTATION_PARAGRAPHS = [
  {
    language: 'ms',
    text: 'Open Hansard ialah arkib tidak rasmi dalam bahasa Inggeris sahaja bagi perbahasan Dewan Perundangan dan Parlimen Singapura sejak 22 April 1955. Ia menyalin Laporan Rasmi Parlimen dan memautkan ucapan kepada orang yang berucap jika dikenal pasti. Ucapan bahasa Melayu, Mandarin atau Tamil dipaparkan dalam terjemahan Inggeris daripada laporan itu, dan bahasa asalnya dicatat.',
  },
  {
    language: 'zh',
    text: 'Open Hansard 是一个非官方的档案库，收录了新加坡立法议会和国会自1955年4月22日以来的辩论记录，网站只提供英文版。本站的内容抄录自国会的《正式议事记录》；只要能够辨认出是谁发言，就会把这段发言链接到这名发言者，无法辨认的则不链接到任何人。如果发言原本是以马来语、华语或淡米尔语发表的，这里呈现的是《正式议事记录》中的英文译文，并注明发言时所使用的语言。',
  },
  {
    language: 'ta',
    text: 'Open Hansard என்பது 1955 ஏப்ரல் 22 முதல் நடந்த சிங்கப்பூர் சட்டசபை, நாடாளுமன்ற விவாதங்களை ஆங்கிலத்தில் மட்டுமே தரும் அதிகாரபூர்வமற்ற காப்பகம். இது நாடாளுமன்ற அதிகாரத்துவ அறிக்கையை நகலெடுத்து, பேசியவர் தெரிந்தால் உரையை அவருடன் இணைக்கிறது. மலாய், மாண்டரின், தமிழ் உரைகள் அறிக்கையின் ஆங்கில மொழிபெயர்ப்பில் பேசிய மொழிக் குறிப்புடன் உள்ளன.',
  },
] as const

export const TAKEDOWN_DEADLINE_WORKING_DAYS = 2
