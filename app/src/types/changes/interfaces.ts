import type { LinkProps } from '@tanstack/react-router'

export interface SiteChangeExample {
  label: string
  options: LinkProps
}

export interface SiteChange {
  date: string
  heading: string
  body: string
  examples: SiteChangeExample[]
}
