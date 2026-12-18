// Checks WCAG 2.2 AA contrast for the colour tokens in src/palette.css.
// Run with `pnpm contrast`. Exits 1 if any pair fails or a token is missing.
import { readFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const CSS_PATH = resolve(
  dirname(fileURLToPath(import.meta.url)),
  '../src/palette.css'
)

const TEXT_MINIMUM = 4.5
const UI_MINIMUM = 3

interface Pair {
  foreground: string
  background: string
  minimum: number
}

function pairs(
  foreground: string,
  backgrounds: string[],
  minimum: number
): Pair[] {
  return backgrounds.map((background) => ({ foreground, background, minimum }))
}

const SURFACES = ['background', 'card']

const PAIRS: Pair[] = [
  // Text on its own surface
  ...pairs('foreground', ['background', 'muted', 'secondary'], TEXT_MINIMUM),
  ...pairs('card-foreground', ['card'], TEXT_MINIMUM),
  ...pairs('popover-foreground', ['popover', 'accent', 'muted'], TEXT_MINIMUM),
  ...pairs(
    'primary-foreground',
    ['primary', 'primary-rest', 'primary-hover', 'primary-active'],
    TEXT_MINIMUM
  ),
  ...pairs(
    'secondary-foreground',
    ['secondary', 'secondary-hover', 'secondary-active'],
    TEXT_MINIMUM
  ),
  ...pairs('accent-foreground', ['accent'], TEXT_MINIMUM),
  ...pairs(
    'destructive-foreground',
    ['destructive', 'destructive-hover', 'destructive-active'],
    TEXT_MINIMUM
  ),
  ...pairs('success-foreground', ['success'], TEXT_MINIMUM),
  ...pairs('warning-foreground', ['warning'], TEXT_MINIMUM),
  ...pairs('info-foreground', ['info'], TEXT_MINIMUM),
  ...pairs('highlight-foreground', ['highlight'], TEXT_MINIMUM),
  ...pairs('tag-foreground', ['tag'], TEXT_MINIMUM),
  ...pairs('status-foreground', ['status'], TEXT_MINIMUM),
  ...pairs('budget-foreground', ['budget'], TEXT_MINIMUM),
  ...pairs(
    'band-foreground',
    ['band', 'band-hover', 'band-active'],
    TEXT_MINIMUM
  ),
  // Secondary text, links and state text on every surface they appear on
  ...pairs(
    'muted-foreground',
    [
      ...SURFACES,
      'muted',
      'secondary',
      'secondary-hover',
      'secondary-active',
      'accent',
      'chart-shade',
    ],
    TEXT_MINIMUM
  ),
  ...pairs('link', [...SURFACES, 'muted', 'popover', 'accent'], TEXT_MINIMUM),
  ...pairs('visited', [...SURFACES, 'muted', 'popover'], TEXT_MINIMUM),
  ...pairs('destructive', SURFACES, TEXT_MINIMUM),
  ...pairs('success', SURFACES, TEXT_MINIMUM),
  ...pairs('warning', SURFACES, TEXT_MINIMUM),
  ...pairs('info', SURFACES, TEXT_MINIMUM),
  // Borders and focus rings
  ...pairs('border', SURFACES, UI_MINIMUM),
  ...pairs('status-border', ['status', ...SURFACES], UI_MINIMUM),
  ...pairs('budget-border', ['budget', ...SURFACES], UI_MINIMUM),
  ...pairs('input', [...SURFACES, 'muted', 'secondary'], UI_MINIMUM),
  ...pairs('ring', SURFACES, UI_MINIMUM),
  ...pairs('primary-border', SURFACES, UI_MINIMUM),
  ...pairs('primary-rest-border', SURFACES, UI_MINIMUM),
  ...pairs('band-border', ['band'], UI_MINIMUM),
  ...pairs('band-ring', ['band'], UI_MINIMUM),
  // Chart marks on the page and on a shaded column
  ...pairs('chart-bar', ['background', 'chart-shade'], UI_MINIMUM),
  ...pairs('chart-bar-hover', ['background', 'chart-shade'], UI_MINIMUM),
  ...pairs('vote-no', SURFACES, UI_MINIMUM),
  ...pairs('attendance-leave', SURFACES, UI_MINIMUM),
  // The Seats squares for the Speaker, for members of no party and for each
  // party with one colour, against the card they sit on
  ...pairs('chamber-no-party', SURFACES, UI_MINIMUM),
  ...pairs('chamber-speaker', ['card'], UI_MINIMUM),
  ...[
    'party-psp',
    'party-spa',
    'party-labour-front',
    'party-singapore-alliance',
    'party-progressive-party',
    'party-democratic-party',
    'party-upp',
  ].flatMap((token) => pairs(token, ['card'], UI_MINIMUM)),
]

// A two-colour Seats square reads against the card when one of its halves
// does. The other half may be paler: a white or yellow half on the white card
// can't reach 3:1 and still read as white or yellow.
const SPLIT_SQUARES: [string, string][] = [
  ['party-pap', 'party-pap-bottom-left'],
  ['party-wp', 'party-wp-bottom-left'],
  ['party-barisan', 'party-barisan-bottom-left'],
  ['party-sdp', 'party-sdp-bottom-left'],
  ['party-spp', 'party-spp-bottom-left'],
  ['party-sda', 'party-sda-bottom-left'],
  ['party-umno', 'party-umno-bottom-left'],
]

// Tokens with no contrast minimum (decorative lines and the dialog scrim) that
// must still be defined in both themes.
const REQUIRED = ['separator', 'overlay']

type Theme = Record<string, string>

const HEX_PATTERN = /^#[0-9a-fA-F]{6}$/

function parseBlocks(css: string, selector: string): Theme {
  const theme: Theme = {}
  let from = 0
  for (;;) {
    // NOTE: a theme block starts a line; the indented copy inside @media print
    // holds the light colours and would otherwise override the dark ones
    const start = css.indexOf(`\n${selector} {`, from)
    if (start === -1) break
    const end = css.indexOf('}', start)
    for (const match of css
      .slice(start, end)
      .matchAll(/--([\w-]+):\s*([^;]+);/g)) {
      theme[match[1]] = match[2].trim()
    }
    from = end
  }
  if (from === 0) throw new Error(`no ${selector} block in ${CSS_PATH}`)
  return theme
}

function resolveReferences(theme: Theme): Theme {
  const resolved: Theme = {}
  for (const [name, raw] of Object.entries(theme)) {
    let value = raw
    for (let depth = 0; value.includes('var(') && depth < 10; depth++) {
      value = value.replace(
        /var\(--([\w-]+)\)/g,
        (whole, target: string) => theme[target] ?? whole
      )
    }
    if (HEX_PATTERN.test(value)) resolved[name] = value
  }
  return resolved
}

function luminance(hex: string): number {
  const channel = (index: number) => {
    const value = parseInt(hex.slice(index, index + 2), 16) / 255
    return value <= 0.04045 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4
  }
  return 0.2126 * channel(1) + 0.7152 * channel(3) + 0.0722 * channel(5)
}

function contrast(a: string, b: string): number {
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x)
  return (light + 0.05) / (dark + 0.05)
}

function check(name: string, theme: Theme): boolean {
  console.log(`\n${name}`)
  let passed = true
  for (const token of REQUIRED) {
    const value = theme[token]
    passed &&= value !== undefined
    console.log(
      value ? `pass  ${token} ${value} (no minimum)` : `MISSING  ${token}`
    )
  }
  for (const pair of PAIRS) {
    const foreground = theme[pair.foreground]
    const background = theme[pair.background]
    if (!foreground || !background) {
      passed = false
      console.log(
        `MISSING  ${pair.foreground} on ${pair.background}: no 6-digit hex value`
      )
      continue
    }
    const ratio = contrast(foreground, background)
    const ok = ratio >= pair.minimum
    passed &&= ok
    console.log(
      `${ok ? 'pass' : 'FAIL'}  ${ratio.toFixed(2).padStart(5)}  ${pair.foreground} on ${pair.background}  (${foreground} on ${background}, min ${pair.minimum})`
    )
  }
  for (const [topRight, bottomLeft] of SPLIT_SQUARES) {
    const halves = [theme[topRight], theme[bottomLeft]]
    if (!halves[0] || !halves[1] || !theme.card) {
      passed = false
      console.log(
        `MISSING  ${topRight} or ${bottomLeft} on card: no 6-digit hex value`
      )
      continue
    }
    const ratio = Math.max(...halves.map((half) => contrast(half, theme.card)))
    const ok = ratio >= UI_MINIMUM
    passed &&= ok
    console.log(
      `${ok ? 'pass' : 'FAIL'}  ${ratio.toFixed(2).padStart(5)}  ${topRight} or ${bottomLeft} on card  (${halves.join(' or ')} on ${theme.card}, min ${UI_MINIMUM} for one half)`
    )
  }
  return passed
}

const css = readFileSync(CSS_PATH, 'utf8')
const lightTheme = parseBlocks(css, ':root,\n.light')
const darkTheme = { ...lightTheme, ...parseBlocks(css, '.dark') }
const lightPassed = check('light', resolveReferences(lightTheme))
const darkPassed = check('dark', resolveReferences(darkTheme))
process.exit(lightPassed && darkPassed ? 0 : 1)
