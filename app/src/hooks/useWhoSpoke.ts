import { WHO_SPOKE_HIDDEN_STORAGE_KEY } from '@/constants/reports/constants'
import { createListenerStore } from '@/lib/utils'
import { useSyncExternalStore } from 'react'

// The button whose list is open
export type WhoSpokeList = 'header-start' | 'header-end' | 'bar' | 'icon'

const whoSpokeStore = createListenerStore()

function readStoredIsHidden(): boolean {
  try {
    return localStorage.getItem(WHO_SPOKE_HIDDEN_STORAGE_KEY) !== 'false'
  } catch {
    return true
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
  openList = null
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
