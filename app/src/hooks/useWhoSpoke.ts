import {
  WHO_SPOKE_HIDDEN_STORAGE_KEY,
  WHO_SPOKE_NOTICE_ID,
} from '@/constants/reports/constants'
import { createListenerStore } from '@/lib/utils'
import { useSyncExternalStore } from 'react'
import { toast } from 'sonner'

// The place whose list is open below the column widths
export type WhoSpokeList = 'header-start' | 'header-end' | 'bar'

const whoSpokeStore = createListenerStore()

function readStoredIsHidden(): boolean {
  try {
    return localStorage.getItem(WHO_SPOKE_HIDDEN_STORAGE_KEY) === 'true'
  } catch {
    return false
  }
}

let isHidden = readStoredIsHidden()
let openList: WhoSpokeList | null = null

export function setIsWhoSpokeHidden(nextIsHidden: boolean) {
  isHidden = nextIsHidden
  try {
    localStorage.setItem(WHO_SPOKE_HIDDEN_STORAGE_KEY, String(nextIsHidden))
  } catch {
    /* storage unavailable: the choice lasts for this visit */
  }
  toast.dismiss(WHO_SPOKE_NOTICE_ID)
  whoSpokeStore.notify()
}

export function setOpenWhoSpokeList(nextOpenList: WhoSpokeList | null) {
  openList = nextOpenList
  whoSpokeStore.notify()
}

export function useWhoSpoke() {
  return {
    isHidden: useSyncExternalStore(whoSpokeStore.subscribe, () => isHidden),
    openList: useSyncExternalStore(whoSpokeStore.subscribe, () => openList),
  }
}
