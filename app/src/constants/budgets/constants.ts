export const BUDGET_TITLE_TEMPLATE = 'Budget {year}'
export const BUDGET_PERIOD_TEMPLATE = 'Financial year {period}'
export const BUDGET_YEAR_COVERED_TEMPLATE =
  'The record names {year} as the year covered.'
export const BUDGET_PAPER_TEMPLATE = '{estimates} in Paper {paper}'
export const BUDGET_STATEMENT_HEADING = 'Budget Statement'
export const BUDGET_COMMITTEE_HEADING = 'Committee of Supply'
export const BUDGET_COMMITTEE_DEFINITION =
  "Parliament or the Legislative Assembly sits as the Committee of Supply to debate and vote on each request for funds, such as a ministry's budget. Each request is called a head."
export const BUDGET_VOTE_ON_ACCOUNT_LABEL = 'Vote on account'
export const BUDGET_VOTE_ON_ACCOUNT_DEFINITION =
  "A vote to approve funds for part of a year before the year's spending law passes."
export const BUDGET_STATEMENT_IN_BILL_TEMPLATE =
  'The Budget speech was made in a {reading}.'
export const BUDGET_STATEMENT_IN_BILL_LINK_TEXT =
  'reading of the Appropriation Bill'
export const BUDGET_HEAD_TEMPLATE = 'Head {heads}'
export const BUDGET_HEADS_TEMPLATE = 'Heads {heads}'
export const BUDGET_WITHOUT_DEBATE_TEMPLATE = 'Voted without debate, {date}'
export const BUDGET_TOTALS_HEADING = 'Totals voted'
export const BUDGET_NO_TOTALS_LINE =
  "Parliament's online record has no text for the last Committee of Supply debate on 9 March 2006. The totals are usually printed there."
export const BUDGET_APPROPRIATION_BILL_HEADING = 'Appropriation Bill'
export const BUDGET_SUPPLY_BILL_HEADING = 'Supply Bill'
// NOTE: the record prints the Bill's title as APPROPRIATION BILL for every Budget to 1963 and as SUPPLY BILL or Supply Bill from 1964
export const BUDGET_FIRST_SUPPLY_BILL_YEAR = 1964
export const BUDGET_ESTIMATES_LABEL = 'Estimates'
export const BUDGET_MAIN_ESTIMATES_LABEL = 'Main Estimates'
export const BUDGET_DEVELOPMENT_ESTIMATES_LABEL = 'Development Estimates'
export const BUDGET_MAIN_ESTIMATES_DEFINITION =
  "Spending on public services that Parliament approves, paid from the Consolidated Fund. That fund holds Singapore's government income that no law sets aside for another purpose."
export const BUDGET_DEVELOPMENT_ESTIMATES_DEFINITION =
  'Spending from the Development Fund. By law, this fund can pay for buildings and works, land, and lasting assets such as vehicles and equipment, as well as preparatory research and grants or loans to public authorities, corporations, or other bodies for the same work.'
export const BUDGET_HEAD_DOCUMENT_TITLE_TEMPLATE =
  '{body}, Head {head}, Budget {year}'
export const BUDGET_HEAD_DEFINITION =
  'One request for funds in the Budget, usually for a ministry, department, or other public body. Members often propose a small cut, such as $100, as a way to raise subjects before voting on the sum.'
export const BUDGET_HEAD_LINK_LABEL = 'Debate overview'
export const BUDGET_HEAD_MINISTRY_LINK_TEMPLATE =
  'All {ministry} Budget debates'
export const BUDGET_HEAD_DEBATED_TEMPLATE = 'Debated on {date}'
export const BUDGET_SUBJECT_RAISERS_HEADING = 'MPs who raised subjects'
export const BUDGET_MEMBERS_HEADING = 'Members who spoke'
export const BUDGET_OFFICE_HOLDERS_HEADING = 'Office holders who spoke'
export const BUDGET_SUM_HEADING = 'Sum voted'
export const BUDGET_SUMS_HEADING = 'Sums voted'
export const BUDGET_WRONG_HEAD_TEMPLATE =
  'This sum belongs here, though the record gives Head {head} instead.'
// The record prints a zero for the letter O on some heads, and the two look alike
export const BUDGET_ZERO_HEAD_PRINTED = '0'
export const BUDGET_ZERO_HEAD_TEXT = '0 (zero)'
export const BUDGET_MISPRINTED_FIGURE_NOTE =
  "Parliament's copy gives this figure as shown."
export const NOTICE_ERROR_BUDGET_TITLE = "Couldn't load the page"
export const NOTICE_ERROR_BUDGET_DESCRIPTION = 'Try again in a moment.'
export const NOTICE_NOT_FOUND_BUDGET_TITLE = 'Page not found'
export const NOTICE_NOT_FOUND_BUDGET_DESCRIPTION = 'No page has this address.'

export const BUDGET_YEAR_SLOT = '{year}'
export const BUDGET_PERIOD_SLOT = '{period}'
export const BUDGET_ESTIMATES_SLOT = '{estimates}'
export const BUDGET_PAPER_SLOT = '{paper}'
export const BUDGET_HEAD_SLOT = '{head}'
export const BUDGET_HEADS_SLOT = '{heads}'
export const BUDGET_READING_SLOT = '{reading}'
export const BUDGET_DATE_SLOT = '{date}'
export const BUDGET_BODY_SLOT = '{body}'
export const BUDGET_MINISTRY_SLOT = '{ministry}'

// The first Budget year whose head debates print the subjects MPs raised
export const BUDGET_FIRST_SUBJECTS_YEAR = 2004

export const BUDGET_NOT_FOUND_ERROR_CODE = 'budget.not_found'

// NOTE: Parliament's copy of this year has no text for the last debate, so it prints no total. A year still sitting has none either and takes no line, and no field tells the two apart.
export const BUDGET_YEAR_WITHOUT_TOTAL_TEXT = 2006

export const BUDGET_LIST_CLASS_NAME =
  'gap-x-8 sm:columns-2 md:columns-1 lg:columns-2 xl:columns-3'
// A head page has no year column beside it, as the Ministries index has none
export const BUDGET_HEAD_LIST_CLASS_NAME = 'gap-x-8 sm:columns-2 lg:columns-3'
export const BUDGET_HEADING_CLASS_NAME = 'font-serif text-lg lg:text-xl'

export const BUDGET_STATEMENT_HEADING_ID = 'budget-statement'
export const BUDGET_COMMITTEE_HEADING_IDS = [
  'committee-of-supply',
  'committee-of-supply-development',
]
export const BUDGET_TOTALS_HEADING_ID = 'totals-voted'
export const BUDGET_BILL_HEADING_ID = 'bill'
export const BUDGET_SUBJECT_RAISERS_HEADING_ID = 'subjects-raised'
export const BUDGET_MEMBERS_HEADING_ID = 'members-who-spoke'
export const BUDGET_OFFICE_HOLDERS_HEADING_ID = 'office-holders'
export const BUDGET_VOTES_HEADING_ID = 'voted'
