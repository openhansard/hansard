import { PEN_POINTER_TYPE, TOUCH_POINTER_TYPE } from '@/constants/constants'

export function isFieldHintOpenAfterClick(
  pointerType: string | undefined,
  isOpen: boolean
): boolean {
  const isTap =
    pointerType === TOUCH_POINTER_TYPE || pointerType === PEN_POINTER_TYPE
  return !isTap || !isOpen
}
