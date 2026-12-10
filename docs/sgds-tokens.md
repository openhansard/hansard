# SGDS non-colour tokens

For frontend developers checking how Singapore Government Design System (SGDS) v3 spacing, typography, radius, breakpoints, and motion map onto our Tailwind v4 theme, where we deliberately depart from SGDS, and which overrides our `components/ui/` components carry over shadcn defaults.

Colour tokens and government identity assets (masthead, crest, logos) were excluded per [ADR 0002](adr/0002-no-government-identity-marks.md). Exact `@theme inline` values live in `app/src/index.css`. Source line numbers, dropped tables, and the older non-`ui/` component migration log live in the [last full version (`b5d1b946`)](https://github.com/openhansard/hansard/blob/b5d1b946/docs/sgds-tokens.md).

## Sources and licences

| Repo | Commit | Licence | Use |
| --- | --- | --- | --- |
| `GovTechSG/sgds-web-component` v3.29.0 | `f61df918f64374c1b47e4c5a91c8a123cf3ee48d` | MIT (`LICENSE.txt`, GovTech 2026; `LICENSE`, upstream notice) | Numeric token values copied; no file copied. |
| `opengovsg/isomer` | `97329a227bf059169b860acf439296821886f325` | MIT plus extra Singapore-law, SIAC arbitration, and restricted-asset terms | Read for orientation only; no value copied. |

We read SGDS `root.css`, `responsive.css`, `utility.css`, `grid.css`, `reboot.css`, and component CSS (the npm package `@govtechsg/sgds` is v2 Bootstrap and was skipped).

## Token mapping

Exact CSS values are defined under `@theme inline` in `app/src/index.css`.

### Spacing

SGDS uses a 4 px base unit matching Tailwind's default (`--spacing: 0.25rem`). Components must use only the SGDS steps below: skip 1.5, 2.5, 3.5, 9, 10, 11, and 14. Step 7 (28 px) is allowed only as the `md` page gutter (`md:px-7`). The page container in `__root.tsx`, `SiteHeader.tsx`, and `SiteFooter.tsx` uses `max-w-page-xl` (1168 px) with `px-5 sm:px-6 md:px-7` gutters (SGDS 20 / 24 / 28 px).

| SGDS token | Our token | Value |
| --- | --- | --- |
| `--sgds-spacer-0` to `-12` | `*-0`, `0.5`, `1`, `2`, `3`, `4`, `5`, `6`, `8`, `12`, `16`, `24`, `32` | 0, 2, 4, 8, 12, 16, 20, 24, 32, 48, 64, 96, 128 px |
| `--sgds-gutter-sm` / `md` / `lg` | `px-4`, `px-6`, `px-8` | 16 / 24 / 32 px |

### Type scale and responsive heading roles

| SGDS token | Our token |
| --- | --- |
| `font-size-12`, `14`, `16`, `18`, `20`, `24`, `30`, `36`, `48` | `--text-xs`, `sm`, `base`, `lg`, `xl`, `2xl`, `3xl`, `4xl`, `5xl` |
| `font-weight-light`, `regular`, `semibold`, `bold` | `font-light` (300), `font-normal` (400), `font-semibold` (600), `font-bold` (700) |
| `letter-spacing-tighter`, `tight`, `normal`, `wide`, `wider` | `--tracking-tighter` (-1 px) to `--tracking-wider` (2 px) |

Responsive roles switch at `lg:` (1024 px, matching SGDS). Mobile sizes pick the nearest Tailwind step at or below SGDS (up to 4 px smaller); the 1440 px step is skipped because 32 px and 28 px have no exact token in our scale. Long headings add `break-words` so single long words wrap at 320 px.

| SGDS role | Mobile / 1024 px / 1440 px | Our classes |
| --- | --- | --- |
| `heading-lg` (page title, `h1`) | 28 / 30 / 32 px | `text-2xl lg:text-3xl` (24 / 30 px) |
| `heading-md` (section, `h2`) | 24 / 26 / 28 px | `text-xl lg:text-2xl` (20 / 24 px) |
| `heading-sm` (group, `h3`) | 20 / 22 / 24 px | `text-lg lg:text-xl` (18 / 20 px) |
| `subtitle-md` (card, dialog, sheet, alert titles) | 18 / 20 / 20 px | `text-base lg:text-lg` (16 / 18 px) |
| `body-md` | 16 / 16 / 16 px | `text-base` (16 px) |

### Radius, breakpoints, containers, shadows, and motion

| Scale | SGDS token | Our token | Notes |
| --- | --- | --- | --- |
| Radius | `border-radius-none`, `xs`, `sm`, `md`, `lg`, `xl`, `2-xl`, `3-xl`, `full` | `rounded-none`, `--radius-xs` (2 px) through `--radius-3xl` (32 px), `rounded-full` | Fixed SGDS values; `--radius` was removed from `:root`, and toasts read `--radius-md`. |
| Breakpoints | `breakpoint-xs`, `sm`, `md`, `lg`, `xl`, `2-xl`, `3-xl` | `--breakpoint-xs` (320 px) through `--breakpoint-3xl` (1680 px) | Shifts two Tailwind defaults: `sm` moves from 640 px to 512 px, and `2xl` from 1536 px to 1440 px. |
| Containers | `text-max-width`, `container-max-width-md` to `3-xl` | `--container-text` (864 px), `--container-page-md` (768 px) to `--container-page-3xl` (1440 px) | Keeps Tailwind's default `--container-*` sizes for dialogs and popovers; uses `page-*` names so no `sgds-*` name leaks in. |
| Shadows | Nav bar, dropdown, card hover, toast/tooltip literals | `--shadow-sm`, `md`, `lg`, `xl` | Built with `color-mix(in srgb, var(--overlay) N%, transparent)` (`--overlay` is `#22110c`, `panelling-20`) so no raw `rgba()` literal appears. |
| Motion durations | `motion-duration-faster` (100 ms) to `slower` (500 ms); hover 0.15 s | `duration-100`, `200`, `300`, `400`, `500`; `--default-transition-duration` (150 ms) | Tailwind v4 has no named duration theme namespace, so numeric utilities are used. |
| Motion easings | `motion-easing-enter`, `exit`, `standard` | `--ease-enter`, `--ease-exit`, `--ease-standard` | Exact SGDS cubic-bezier curves. |

## Where we deliberately differ

- **Serif headings.** Page and section headings use `font-serif` (Source Serif 4) rather than SGDS's sans headings, keeping SGDS sizes and line heights underneath.
- **Body font.** SGDS v3 already uses Inter, so there is no difference. `--font-sans` stays as is. Royce kept Inter after the 14 Oct 2026 AI-look review because SGDS v3 sets `--sgds-font-family-brand` to Inter.
- **Medium weight.** SGDS defines 300, 400, 600, and 700 only. We keep `font-medium` (500) for menu items, buttons, and labels because Inter is variable and the extra step helps small text.
- **Page title one role down.** SGDS maps `h1` to `heading-xl` (32 / 36 / 40 px). We map `h1` to `heading-lg` (24 / 30 px) because a serif `h1` at 30 px already reads large in a dense research tool.
- **Focus ring.** SGDS draws a 2 px inset blue outline. We mark focus in `--ring` (a darker crest gold Royce picked on 11 November 2026 as quieter than a 2 px ring) in three ways: bordered controls (inputs, pickers, tabs, choices, bordered buttons) turn their border gold (`focus-visible:border-ring`) with no outline; links that underline on hover draw that underline in gold (`focus-visible:underline focus-visible:decoration-ring`); other controls (icon buttons, skip link) draw a 1 px outline 2 px outside, while full-width menu rows draw it 1 px inside (`-outline-offset-1`). Controls on the header band use `--band-ring`. Every control keeps `outline-hidden` at rest, and outlined controls add `focus-visible:outline-solid`.
- **Control heights.** shadcn's 32 / 36 / 40 px heights stay (SGDS uses 32 / 40 / 48 / 56 px with 48 px defaults; 36 px / `h-9` is not an SGDS step). People scan dense tables here, and both scales clear WCAG 2.5.8 (decision 28). Office chart bars are the one exception Royce accepted (inbox round 143, 7 December 2026): some short bars stay under the 24 px target because bar position and length encode dates, and widening a bar would show wrong dates. Ministry rows sit 24 px apart and adjacent short bars merge (`mergeOfficeChartBarSpans` in `app/src/lib/officeChart.ts`), which clears most failures, though two short bars side by side in one row can still fall under 24 px under WCAG 2.5.8's essential exception ("an interactive data visualization where targets are necessarily dense", W3C Understanding 2.5.8, checked 7 December 2026).
- **Badge radius.** `Badge` uses `rounded-sm` (4 px), the SGDS indicator radius, in every variant, not shadcn's `rounded-full` pill. Royce accepted this in the 14 Oct 2026 AI-look review (proposal T6), so it overrides the shadcn default.
- **Card shadow and radius.** `Card` uses `rounded-lg` (12 px, SGDS surface radius), keeps its `border-separator` hairline, and drops shadcn's `shadow-sm`. Royce accepted dropping the shadow in the same 14 Oct 2026 review (proposal T5), so it overrides the shadcn default. Menu items keep `rounded-sm` (4 px).
- **Command.** `command.tsx` (added for the search Person picker) uses palette tokens, imports `cn` from `@/lib/utils`, and sets `CommandInput` to `text-base md:text-sm` (like `Input`) so iOS Safari does not zoom focused fields below 16 px. `dialog.tsx` was not overwritten.
- **Switch and checkbox internals.** `h-[1.15rem]` on switches and `size-3.5` icons are control internals, not layout spacing, and stay as generated.

## Not adopted

- Responsive role aliases (`--sgds-layout-*`, `--sgds-component-*`, `--sgds-text-gap-*`); components pick fixed steps.
- Font sizes 22, 26, 28, 32, 40, 44, 52, and 56 px, plus display, subtitle, list, caption, overline, and link roles.
- Opacity scale (banned by `app/STYLE.md`), paragraph/list spacing, icon size tokens, fixed component dimension scales, main-nav sizes, sidebar breakpoints, 3 px border width, form border-radius aliases, and `structure-border-radius`.
- Z-index scale (0 to 1600): Tailwind v4 has no z-index theme namespace and Radix portals rely on `z-50`.
- Isomer extras (`xs` 576 px, `xl` 1240 px, `button-pulse`, `slide-up-fade-in`).

## Overrides to shadcn defaults

Register of intentional overrides on `app/src/components/ui/` components (cited by `app/CLAUDE.md` and `app/STYLE.md`). Re-running `shadcn add` can revert these; record any new `ui/` override here.

| File | shadcn default | Our override |
| --- | --- | --- |
| `ui/tooltip.tsx`, `ui/select.tsx` (2), `ui/dropdown-menu.tsx` (5) | `py-1.5` | `py-2` |
| `ui/sheet.tsx`, `ui/alert-dialog.tsx`, `ui/tabs.tsx`, `ui/calendar.tsx`, `ui/breadcrumb.tsx` (2), `ui/button.tsx` | `gap-1.5` | `gap-2` |
| `ui/breadcrumb.tsx` | `sm:gap-2.5` | `sm:gap-3` |
| `ui/button.tsx` (size `sm`) | `has-[>svg]:px-2.5` | `has-[>svg]:px-2` |
| `ui/pagination.tsx` | `px-2.5 sm:pl-2.5`, `px-2.5 sm:pr-2.5` | `px-3 sm:pl-3`, `px-3 sm:pr-3` |
| `ui/tabs.tsx` | `p-[3px]` | `p-1` |
| `ui/calendar.tsx` (2) | `text-[0.8rem]` | `text-xs` |
| `ui/alert.tsx` | `[&_p]:leading-relaxed` | `[&_p]:leading-5` |
| `ui/dropdown-menu.tsx` | `tracking-widest` | `tracking-wide` |
| `ui/card.tsx` | `rounded-xl` | `rounded-lg` |
| `ui/card.tsx` | `shadow-sm` | no shadow (T5) |
| `ui/badge.tsx` | `rounded-full` | `rounded-sm` (T6) |
| `ui/table.tsx` (row) | `hover:`, `has-aria-expanded:` fills | no fill, since no table row is clickable |
| `ui/card.tsx`, `ui/dialog.tsx`, `ui/alert-dialog.tsx`, `ui/sheet.tsx`, `ui/alert.tsx` (titles) | none or `text-lg` | `text-base lg:text-lg break-words` |
