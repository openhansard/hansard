import { QUERY_SEARCH_PARAM, SPEECH_SEARCH_PARAM } from '@/constants/constants'

export const ANALYTICS_SITE_URL = 'https://www.goatcounter.com/'
export const ANALYTICS_SCRIPT_URL = 'https://gc.zgo.at/count.v5.js'
export const ANALYTICS_SCRIPT_INTEGRITY =
  'sha384-atnOLvQb9t+jTSipvd75X2yginT4PjVbqDdlJAmxMm+wYElFmeR6EmLP5bYeoRVQ'
export const ANALYTICS_SCRIPT_CROSS_ORIGIN = 'anonymous'
export const ANALYTICS_SCRIPT_SETTINGS = '{"no_onload": true}'
export const QUERY_COUNTED_PATH_PREFIX = '/reports/'
export const SEARCH_RESULT_PATH_PREFIXES = ['/reports/', '/people/']
export const COUNTED_REPORT_QUERY_KEYS = [
  SPEECH_SEARCH_PARAM,
  QUERY_SEARCH_PARAM,
]
export const COUNT_QUERY_FIELD = QUERY_SEARCH_PARAM
export const COUNT_TITLE_FIELD = 't'
export const COUNT_REFERRER_FIELD = 'r'
export const LAST_VISIT_STORAGE_KEY = 'last-visit'
