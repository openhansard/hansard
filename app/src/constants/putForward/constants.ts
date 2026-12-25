import { PutForwardGroup } from '@/constants/putForward/enums'

export const PUT_FORWARD_TAB_LABEL = 'Put forward'

export const PUT_FORWARD_GROUP_ORDER = [
  PutForwardGroup.BILL,
  PutForwardGroup.MOTION,
  PutForwardGroup.NAMED_MOTION,
  PutForwardGroup.NAMED_BILL,
  PutForwardGroup.ADJOURNMENT_MATTER,
  PutForwardGroup.LEAVE_MOTION,
  PutForwardGroup.PETITION,
  PutForwardGroup.STAND_IN_BILL,
  PutForwardGroup.STAND_IN_MOTION,
]

export const PUT_FORWARD_GROUP_LABELS: Record<PutForwardGroup, string> = {
  [PutForwardGroup.BILL]: 'Bill',
  [PutForwardGroup.MOTION]: 'Motion',
  [PutForwardGroup.NAMED_MOTION]: "Named on another member's motion",
  [PutForwardGroup.NAMED_BILL]: "Named on another member's Bill",
  [PutForwardGroup.ADJOURNMENT_MATTER]: 'Adjournment matter',
  [PutForwardGroup.LEAVE_MOTION]:
    'Motion asking permission to introduce a Bill',
  [PutForwardGroup.PETITION]: 'Petition',
  [PutForwardGroup.STAND_IN_BILL]: 'Bill presented for a Minister',
  [PutForwardGroup.STAND_IN_MOTION]: 'Motion moved for a Minister',
}

export const PUT_FORWARD_NOTE_ON_BEHALF_OF = 'on behalf of'

export const PUT_FORWARD_NOTE_ALSO_IN_NAME = 'also in the name of'

export const PUT_FORWARD_NOTE_ALSO_IN_NAMES = 'also in the names of'

export const PUT_FORWARD_NOTE_MOVED_BY = 'moved by'

export const PUT_FORWARD_NOTE_SECOND_READING_MOVED_BY =
  'second reading moved by'

export const PUT_FORWARD_EXTRACT_OPEN_QUOTE = '\u201c'

export const PUT_FORWARD_EXTRACT_CLOSE_QUOTE = '\u201d'

export const PUT_FORWARD_SCOPE_NOTE =
  "This list leaves out amendments to Bills and proposals to cut a ministry's budget."

export const PUT_FORWARD_NAME_SLOT = '{name}'

export const PUT_FORWARD_EMPTY_TITLE = 'Nothing found'

export const PUT_FORWARD_EMPTY_DESCRIPTION =
  'The archive has no Bills, motions, adjournment matters, or petitions that {name} put forward.'

export const PUT_FORWARD_ERROR_TITLE = "Couldn't load what was put forward"

export const PUT_FORWARD_ERROR_DESCRIPTION = 'Try again in a moment.'
