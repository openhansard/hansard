import {
  ColumnNote,
  ReportLinkRelation,
  ReportType,
  ReportTypeGroup,
} from '@/constants/reports/enums'

export const REPORT_TYPE_LABELS: Record<ReportType, string> = {
  [ReportType.ORAL_ANSWER]: 'Oral answer',
  [ReportType.WRITTEN_ANSWER]: 'Written answer',
  [ReportType.WRITTEN_ANSWER_NA]: 'Written answer to oral question',
  [ReportType.CLARIFICATION]: 'Clarification',
  [ReportType.MOTION]: 'Motion',
  [ReportType.MATTER_ADJ]: 'Adjournment matter',
  [ReportType.BILL]: 'Bill',
  [ReportType.BILL_INTRO]: 'Bill introduction',
  [ReportType.MINISTERIAL_STATEMENT]: 'Ministerial statement',
  [ReportType.WRITTEN_STATEMENT]: 'Written statement',
  [ReportType.BUDGET]: 'Budget',
  [ReportType.SPEAKER]: "Presiding officer's statement",
  [ReportType.DEPUTY_SPEAKER]: "Deputy Speaker's statement",
  [ReportType.PERSONAL_EXPLANATION]: 'Personal explanation',
  [ReportType.POINT_OF_ORDER]: 'Point of order',
  [ReportType.TRIBUTE]: 'Tribute',
  [ReportType.PRESIDENT_ADDRESS]: "President's address",
  [ReportType.PETITION]: 'Petition',
  [ReportType.ADMIN_OATHS]: 'Administration of oaths',
  [ReportType.OBITUARY_SPEECH]: 'Obituary speech',
  [ReportType.YANG_DI_MESSAGE]: 'Message from the Yang di-Pertuan Negara',
  [ReportType.MISC]: 'Miscellaneous',
  [ReportType.ATBP]: 'Assent to Bills passed',
}

export const SEARCH_REPORT_TYPE_LABELS: Record<
  ReportType | ReportTypeGroup,
  string
> = {
  ...REPORT_TYPE_LABELS,
  [ReportTypeGroup.QUESTION]: 'All questions',
  [ReportTypeGroup.BILLS_AND_BUDGET]: 'All Bills and Budget',
  [ReportTypeGroup.STATEMENT]: 'All statements',
  [ReportTypeGroup.PROCEEDING]: 'All proceedings and occasions',
}

export const REPORT_TYPE_DESCRIPTIONS: Record<ReportType, string> = {
  [ReportType.ORAL_ANSWER]:
    "A member's question asked in a sitting and answered aloud by a minister.",
  [ReportType.WRITTEN_ANSWER]:
    "A question a member sent in for a written reply, with the minister's reply.",
  [ReportType.WRITTEN_ANSWER_NA]:
    'A question a member sent in to be answered aloud. Time for questions ran out before it was reached. The minister replied in writing.',
  [ReportType.CLARIFICATION]:
    'A correction or addition someone makes aloud to something said earlier.',
  [ReportType.MOTION]:
    'A proposal put to Parliament to debate and decide on, including proposals to end a sitting.',
  [ReportType.MATTER_ADJ]:
    'A short debate a member raises at the end of a sitting.',
  [ReportType.BILL]:
    "A Bill's first, second, or third reading. A Bill is a proposed law. Each reading is one stage of Parliament's work on it.",
  [ReportType.BILL_INTRO]:
    'A notice that a Bill was brought before Parliament.',
  [ReportType.MINISTERIAL_STATEMENT]:
    'A statement a minister makes to Parliament, not in answer to a question.',
  [ReportType.WRITTEN_STATEMENT]:
    'A written correction to something a minister or other office holder said earlier. It needs the permission of the person running the sitting.',
  [ReportType.BUDGET]:
    "Parliament's debate on Government spending. This includes the Committee of Supply, where MPs debate each ministry's spending.",
  [ReportType.SPEAKER]:
    'A statement or decision by the presiding officer, the person running the sitting.',
  [ReportType.DEPUTY_SPEAKER]: 'A statement by the Deputy Speaker.',
  [ReportType.PERSONAL_EXPLANATION]:
    'A member explaining or correcting something that concerns them. They need the permission of the person running the sitting.',
  [ReportType.POINT_OF_ORDER]:
    'A member asking the person running the sitting to decide whether Parliament is following its rules.',
  [ReportType.TRIBUTE]: 'Words honouring a member or a public figure.',
  [ReportType.PRESIDENT_ADDRESS]:
    "The President's speech at the opening of a session, a period of Parliament's work. This also covers the debate on the speech and each ministry's written plans.",
  [ReportType.PETITION]: 'A formal written request presented to Parliament.',
  [ReportType.ADMIN_OATHS]:
    'Members taking the Oath of Allegiance or making the Affirmation of Allegiance, a formal promise of loyalty.',
  [ReportType.OBITUARY_SPEECH]:
    'Speeches marking the death of a member or a public figure.',
  [ReportType.YANG_DI_MESSAGE]:
    "A message from Singapore's head of state between 1959 and 1965, when the role was called the Yang di-Pertuan Negara.",
  [ReportType.MISC]: 'Records that fit no other type.',
  [ReportType.ATBP]:
    "The record that Singapore's head of state approved Bills Parliament had passed.",
}

// NOTE: the Bills and Budget id stays bills-and-money, so older links to it still work
export const REPORT_TYPE_GROUPS: {
  id: string
  heading: string
  group: ReportTypeGroup
  reportTypes: ReportType[]
}[] = [
  {
    id: 'questions',
    heading: 'Questions',
    group: ReportTypeGroup.QUESTION,
    reportTypes: [
      ReportType.ORAL_ANSWER,
      ReportType.WRITTEN_ANSWER,
      ReportType.WRITTEN_ANSWER_NA,
    ],
  },
  {
    id: 'bills-and-money',
    heading: 'Bills and Budget',
    group: ReportTypeGroup.BILLS_AND_BUDGET,
    reportTypes: [
      ReportType.BILL,
      ReportType.BILL_INTRO,
      ReportType.ATBP,
      ReportType.BUDGET,
    ],
  },
  {
    id: 'statements',
    heading: 'Statements',
    group: ReportTypeGroup.STATEMENT,
    reportTypes: [
      ReportType.MINISTERIAL_STATEMENT,
      ReportType.CLARIFICATION,
      ReportType.WRITTEN_STATEMENT,
      ReportType.PERSONAL_EXPLANATION,
      ReportType.SPEAKER,
      ReportType.DEPUTY_SPEAKER,
    ],
  },
  {
    id: 'proceedings',
    heading: 'Proceedings and occasions',
    group: ReportTypeGroup.PROCEEDING,
    reportTypes: [
      ReportType.MOTION,
      ReportType.MATTER_ADJ,
      ReportType.POINT_OF_ORDER,
      ReportType.PETITION,
      ReportType.PRESIDENT_ADDRESS,
      ReportType.YANG_DI_MESSAGE,
      ReportType.ADMIN_OATHS,
      ReportType.TRIBUTE,
      ReportType.OBITUARY_SPEECH,
      ReportType.MISC,
    ],
  },
]

export const HTTP_GONE = 410

export const TEXTLESS_ASSENT_FIRST_SITTING = '2012-09-10'

export const REPORT_TYPES_LINK_LABEL = 'What the types mean'

export const QUESTION_CREDIT_LINK_LABEL = 'How questions are credited'

export const HIGHLIGHT_STOP_WORDS: ReadonlySet<string> = new Set([
  'i',
  'me',
  'my',
  'myself',
  'we',
  'our',
  'ours',
  'ourselves',
  'you',
  'your',
  'yours',
  'yourself',
  'yourselves',
  'he',
  'him',
  'his',
  'himself',
  'she',
  'her',
  'hers',
  'herself',
  'it',
  'its',
  'itself',
  'they',
  'them',
  'their',
  'theirs',
  'themselves',
  'what',
  'which',
  'who',
  'whom',
  'this',
  'that',
  'these',
  'those',
  'am',
  'is',
  'are',
  'was',
  'were',
  'be',
  'been',
  'being',
  'have',
  'has',
  'had',
  'having',
  'do',
  'does',
  'did',
  'doing',
  'a',
  'an',
  'the',
  'and',
  'but',
  'if',
  'or',
  'because',
  'as',
  'until',
  'while',
  'of',
  'at',
  'by',
  'for',
  'with',
  'about',
  'against',
  'between',
  'into',
  'through',
  'during',
  'before',
  'after',
  'above',
  'below',
  'to',
  'from',
  'up',
  'down',
  'in',
  'out',
  'on',
  'off',
  'over',
  'under',
  'again',
  'further',
  'then',
  'once',
  'here',
  'there',
  'when',
  'where',
  'why',
  'how',
  'all',
  'any',
  'both',
  'each',
  'few',
  'more',
  'most',
  'other',
  'some',
  'such',
  'no',
  'nor',
  'not',
  'only',
  'own',
  'same',
  'so',
  'than',
  'too',
  'very',
  's',
  't',
  'can',
  'will',
  'just',
  'don',
  'should',
  'now',
])

export const SPEAKER_NOT_RECORDED_LABEL = 'Speaker not recorded'

export const INFERRED_CREDIT_CLOSE_DELAY_MS = 150
export const INFERRED_CREDIT_METHOD_TEXT =
  'The archive links this speech to whoever held that role at the time, using their dates in office or the names in the sitting record.'
export const INFERRED_CREDIT_CAVEAT_TEXT =
  "If someone else took over the role and the record doesn't say so, the name shown can be wrong."
export const UNLABELLED_CREDIT_SENTENCES = [
  'The record prints no name here.',
  'The archive worked out who spoke from the rest of the report.',
]

export const COLUMN_NOTE_TOOLTIP_DELAY_MS = 500
export const COLUMN_NOTE_LABELS: Record<ColumnNote, string> = {
  [ColumnNote.LIKELY_MISPRINT]: 'likely a misprint',
  [ColumnNote.SPEAKER_NAMED_IN_COLUMN_BEFORE]: 'where the speaker is named',
  [ColumnNote.PRINTED_WITH_L_FOR_1]: 'printed with a letter l',
}

export const DIVISION_COUNTS_DISAGREE_LIST_BELOW_NOTE_TEXT =
  "The names listed below don't add up to these counts."
export const DIVISION_COUNTS_DISAGREE_LIST_ABOVE_NOTE_TEXT =
  "The names listed above don't add up to these counts."
export const DIVISION_COUNTS_DISAGREE_NO_REASON_TEXT =
  "The record doesn't say why."

export const SPEECH_ANCHOR_MAX_LENGTH = 200
export const SPEECH_LINK_NOTICE_ID = 'speech-link-notice'
// NOTE: set on the paragraph a Who spoke pick lands on; RowSpeech gives its text column the speech link's fade through the in-data-[picked] classes. They turn transitions off because the reduced-motion rule in index.css gives every element a 0.01 ms transition, and Firefox then holds the column at its old background while the fade waits out its delay.
export const PICKED_PARAGRAPH_ATTRIBUTE = 'data-picked'
export const SPEECH_LINK_MOVED_NOTICE = 'This paragraph moved after an update.'
export const SPEECH_LINK_MISSING_NOTICE =
  'The paragraph this link pointed to is no longer in this report.'
export const TEXT_CHANGE_NOTICE_PREFIX =
  'Parliament changed this report on its website, and the text below shows the updated version. This site first saw the change on'

export const LOST_CHARACTER = '�'

export const LOST_CHARACTER_DEFINITION =
  "A letter or symbol is missing here on Parliament's website, often a fraction such as ½ or ¾. What it should be isn't known."

export const REFERENCED_WRITTEN_ANSWER_LABEL = 'Related written answer'
export const REFERENCING_ORAL_ANSWER_LABEL = 'Related oral answer'
export const REPORT_LINK_RELATION_LABELS: Record<ReportLinkRelation, string> = {
  [ReportLinkRelation.CORRECTED_BY]: 'Corrected by',
  [ReportLinkRelation.CORRECTS]: 'Corrects',
  [ReportLinkRelation.CONTINUES]: 'Debate resumed from',
  [ReportLinkRelation.REFERS_TO]: 'Answered in',
  [ReportLinkRelation.REFERS_TO_CORRECTED_BY]: 'That report corrected by',
}
export const FOOT_REFERS_TO_LABEL = 'Mentioned here'

export const PREVIOUS_REPORT_LABEL = 'Previous report'
export const NEXT_REPORT_LABEL = 'Next report'
export const BACK_TO_SITTING_LABEL = 'Back to the sitting'

// The rule ends where the text ends, because its 70ch is measured in the font it inherits, as the text column's is
export const REPORT_HEADER_CLASS_NAME =
  'after:border-separator relative grid grid-cols-[minmax(0,1fr)_auto] items-start gap-x-2 gap-y-2 pb-4 after:absolute after:inset-x-0 after:bottom-0 after:max-w-[70ch] after:border-b in-data-[width=wide]:after:max-w-none sm:gap-x-4 sm:gap-y-3'
export const REPORT_HEADER_TRAIL_CLASS_NAME =
  'col-start-1 row-start-1 self-center sm:col-span-2'
export const REPORT_HEADER_MAIN_CLASS_NAME =
  'col-span-2 row-start-2 flex min-w-0 flex-col gap-1 sm:col-span-1'
export const REPORT_HEADER_ACTION_CLASS_NAME =
  'col-start-2 row-start-1 sm:row-start-2'

export const EMBED_QUOTE_MAX_LENGTH = 900
export const EMBED_LINE_HEIGHT = 28
export const EMBED_CHARACTERS_PER_LINE = 78
export const EMBED_SOURCE_LINE_HEIGHT = 70

export const TRANSCRIPT_FOOTNOTE_CLASS_NAME =
  'text-muted-foreground before:bg-separator font-sans text-sm leading-5 before:mb-2 before:block before:h-px before:w-12'

export const POPOVER_SIDE_OFFSET = 6

export const POPOVER_COLLISION_PADDING = 16

export const QUESTION_REPORT_TYPES: ReportType[] = [
  ReportType.ORAL_ANSWER,
  ReportType.WRITTEN_ANSWER,
  ReportType.WRITTEN_ANSWER_NA,
]

export const WHO_SPOKE_MIN_MEMBER_COUNT = 3
// The xl breakpoint, from which the list sits beside the text
export const WHO_SPOKE_COLUMN_QUERY = '(min-width: 80rem)'
export const WHO_SPOKE_HIDDEN_STORAGE_KEY = 'who-spoke-hidden'
// A turn counts as being read once the top of its first heading or paragraph passes this far down the screen
export const WHO_SPOKE_READING_LINE_PX = 140
// The share of the screen's height the list in the bar may take, as its max-h says
export const WHO_SPOKE_BAR_LIST_SHARE = 0.4
// Where a history entry keeps the scroll position Back returns to
export const RETURN_SCROLL_STATE_KEY = 'whoSpokeReturnY'

// The record prints the line in several short forms, some with stray punctuation, so a paragraph matches on its words
export const QUESTION_PUT_AGREED_WORDINGS = new Set([
  'question put and agreed to',
  'question put agreed to',
  'original question put and agreed to',
  'main question put and agreed to',
  'question on the motion put and agreed to',
  'question for third reading put and agreed to',
  'question as amended put and agreed to',
  'original question as amended put and agreed to',
  'main question as amended put and agreed to',
])

export const REPEAT_LABEL_ONE_REPORT = '(counted in another report)'

export const REPEAT_LABEL_SEVERAL_REPORTS = '(counted in other reports)'

export const REPEAT_LABEL_CONTINUED = '(continued in another report)'

export const REPEAT_DEFERRED_NOTE =
  "This question was put off. This member's page counts it only in the report where it was answered."

export const REPEAT_WRITTEN_COPY_NOTE =
  "This question was answered in another report. This member's page counts it only in that report."

export const REPEAT_CONTINUED_NOTE =
  "This exchange began in another report. This member's page counts the question only in that report."

export const REPEAT_FURTHER_INFORMATION_NOTE =
  "This report adds information to an earlier answer. This member's page counts the question only in the earlier report."

export const REPEAT_TAKEN_IN_STATEMENT_NOTE =
  "Permission was requested to take this question in a ministerial statement. This member's page counts it only in the other report that prints it."

export const REPEAT_SEVERAL_DEFERRED_NOTE =
  "These questions were put off. This member's page counts them only in the reports where they were answered."

export const REPEAT_SEVERAL_REPORTS_NOTE =
  "These questions also appear in other reports. This member's page counts them only in those reports."

export const REPEAT_CONTINUED_REPORT_NOTE =
  "This exchange continues in another report. This member's page counts the question only in this report."

export const REPEAT_START_OF_EXCHANGE_LINK_LABEL = 'Start of the exchange'

export const REPEAT_REST_OF_EXCHANGE_LINK_LABEL = 'Rest of the exchange'
