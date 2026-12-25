import type { SiteChangeTier } from '@/constants/changes/enums'
import type { LinkProps } from '@tanstack/react-router'

export interface SiteChangeExample {
  label: string
  options: LinkProps
}

export interface SiteChange {
  date: string
  tier: SiteChangeTier
  heading: string
  body: string
  examples: SiteChangeExample[]
}
