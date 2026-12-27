# STYLE.md

Personal coding idioms for this codebase. Follow these when writing or reviewing code.
This document only contains things a contributor would get wrong without being told — not standard React/TypeScript conventions, and not patterns already covered in `CLAUDE.md`.

**Automated enforcement:** ESLint via `pnpm lint`. `eslint.config.js` enforces `import type`, `interface` over `type`, no `console`, no raw `fetch` outside `api/client.ts`, `cn()` for conditional classes, no `select` or `invalidateQueries` in the hooks, a type parameter on `useState`, named storage keys and named timeouts. Everything else is code-review only.

**Rule strength:** All rules are hard requirements unless marked **Preference**.

## API Hooks

### Folder Structure

API files are grouped by feature subfolder. `client.ts` is the only file that lives at the root of `src/api/` — every hook file goes in a subfolder matching its domain:

```
api/
├── client.ts          # HTTP client — the only root-level file
├── sittings/
├── speeches/
├── speakers/
├── searches/
├── common/
└── ...
```

When adding a new endpoint, place it in the subfolder for its domain. If no appropriate subfolder exists, create one rather than dropping the file at the root.

### File and Hook Naming

One file per endpoint, one exported hook per file. Both follow the same verb-resource pattern:

|               | Pattern               | Example                                         |
| ------------- | --------------------- | ----------------------------------------------- |
| File          | `{verb}{Resource}.ts` | `getSittingMetadata.ts`, `deleteSavedSearch.ts` |
| Query hook    | `use{Verb}{Resource}` | `useGetSittingMetadata`                         |
| Mutation hook | `use{Verb}{Resource}` | `useDeleteSavedSearch`, `useCreateSavedSearch`  |

A file may hold only the interfaces that mirror an API schema, for the contract test, as `api/seats/getSeatHistory.ts` does. It then has no hook.

A query that a route's `loader` starts on hover also exports its options as `get{Resource}QueryOptions`, built with `queryOptions`, and its hook passes them to `useQuery`, so the loader and the hook share one key and one fetch (`getPerson.ts`, started by the `loader` in `routes/people.$personSlug.tsx`). The fetch function stays private. The loader starts the request with `void queryClient.prefetchQuery(...)` and returns nothing, so a click never waits for it. The route sets `codeSplitGroupings: [['loader', 'component']]`, so the loader and the query modules it imports load with the page's own chunk and stay out of the JavaScript every first visit loads (`pnpm size`).

### File Structure

**Query (GET):**

```typescript
// Private — never exported
async function getSittingMetadataResponse(
  request: GetSittingMetadataRequest
): Promise<GetSittingMetadataResponse> {
  return apiGet<GetSittingMetadataResponse>(`/sittings/${request.sitting_id}`)
}

export function useGetSittingMetadata(request: GetSittingMetadataRequest) {
  return useQuery({
    queryKey: ['sittings', request.sitting_id],
    queryFn: () => getSittingMetadataResponse(request),
  })
}
```

**Mutation (POST / PUT / DELETE):**

```typescript
// Private — never exported
async function createSavedSearch(
  request: CreateSavedSearchRequest
): Promise<CreateSavedSearchResponse> {
  return apiPost<CreateSavedSearchResponse>('/searches', request)
}

export function useCreateSavedSearch() {
  return useMutation({
    mutationFn: createSavedSearch,
  })
}
```

### Query Keys

Use a resource hierarchy, never the function name. This enables prefix-based cache invalidation — `queryClient.invalidateQueries({ queryKey: ['sittings'] })` clears all sitting queries at once.

```typescript
// Good — resource hierarchy
queryKey: ['sittings']
queryKey: ['sittings', sitting_id]
queryKey: ['searches', 'list']
queryKey: ['searches', 'item', search_id]

// Bad — function name as key, cannot be prefix-invalidated meaningfully
queryKey: ['getSittings']
queryKey: ['getSittingMetadata', sitting_id]
```

Include dynamic values at the end of the key in the order they appear in the URL path. Optional filter params come last:

```typescript
queryKey: ['searches', 'list', request?.report_types]
```

### Request and Response Interfaces

Both `Request` and `Response` interfaces live in the same file as the hook. Export `Request` interfaces — callers need them to type their form values and handler arguments. Export `Response` interfaces — callers need them to type variables holding query data.

```typescript
export interface GetSittingMetadataRequest {
  sitting_id: number
}

export interface GetSittingMetadataResponse {
  sitting_id: number
  sitting_date: string
}
```

Always PascalCase — `GetSittingMetadataRequest`, not `getSittingMetadataRequest`.

### Response Unwrapping

The `apiGet` wrapper in `@/api/client` already returns the parsed JSON body typed as `T`. Return that value directly from the async function, and pass the response interface as the type argument. Never wrap the body in another `data` property of your own, and never reshape it via `select` in the hook — the hook's `data` should be immediately the right type without an extra transformation step.

```typescript
// Good — the wrapper returns the body, typed
async function getSittingsResponse(): Promise<GetSittingsResponse> {
  return apiGet<GetSittingsResponse>('/sittings')
}

// Bad — body typed as a { data } envelope the API does not send, select needed in the hook
async function getSittingsResponse(): Promise<{ data: GetSittingsResponse }> {
  return apiGet<{ data: GetSittingsResponse }>('/sittings')
}

export function useGetSittings() {
  return useQuery({
    queryFn: getSittingsResponse,
    select: (res) => res.data, // shouldn't be needed
  })
}
```

### Cache Invalidation

`invalidateQueries` always belongs in the component or form, never inside the hook. The hook doesn't know what else needs refreshing after a mutation — the caller does.

```typescript
// Good — invalidation in the component
const { mutate } = useCreateSavedSearch()

mutate(request, {
  onSuccess: () => {
    queryClient.invalidateQueries({
      queryKey: ['searches', 'list'],
    })
  },
})

// Bad — hook pre-emptively invalidates
export function useCreateSavedSearch() {
  return useMutation({
    mutationFn: createSavedSearch,
    onSuccess: () => {
      queryClient.invalidateQueries({
        queryKey: ['searches', 'list'],
      })
    },
  })
}
```

### Conditional Queries

Use `enabled: !!param` to prevent a query from firing until its required parameter exists. Always `!!`, not `Boolean()` or an explicit null check.

The one exception is a parameter whose valid values include `0`, such as a Parliament number (Parliament 0 is the Legislative Assembly). There `!!` would disable the query for a real value, so the check is `param !== undefined`, and the hook says so by that comparison alone.

```typescript
export function useGetSavedSearch(request: GetSavedSearchRequest) {
  return useQuery({
    queryKey: ['searches', 'item', request.search_id],
    queryFn: () => getSavedSearchResponse(request),
    enabled: !!request.search_id,
  })
}
```

### HTTP Client

Always use the typed `fetch` wrapper from `@/api/client` (`apiGet<T>`) — never call `fetch` directly and never add another HTTP library. The wrapper resolves the base URL from `VITE_API_URL`, parses the JSON body as `T`, and throws an `ApiError` (with `status` and `body`) on any non-2xx response. Code that bypasses it loses all of that silently.

### `mutationKey`

Only add `mutationKey` when the mutation needs to be referenced from outside — for example, a query that polls differently while the mutation is running. Do not add it by default.

```typescript
// Only when needed externally
useMutation({
  mutationKey: ['searches', 'export'],
  mutationFn: ...,
})

// Reading it elsewhere
queryClient.isMutating({ mutationKey: ['searches', 'export'] }) > 0
```

---

## Page Loading States

Use `isLoading` (not `isFetching`) to gate a full-page loading screen. `isFetching` is also true during background refetches — using it would flash a full-page spinner over already-rendered content whenever a query silently revalidates (e.g. polling).

A page loader has the shape of the page it stands in for: the header, headings, rows and fields in their real places and rough widths, so nothing jumps when the data arrives. A single box the size of the page tells the reader nothing about what is coming. Build it from `<Skeleton />` bars in a `Skeleton<Name>` component in the feature folder, such as `SkeletonPerson` or `SkeletonSittingsByYear`, and reuse the shared pieces: `SkeletonPageHeader` for a page that renders `PageHeader`, `SkeletonReportRows` for a list of divided report rows, `SkeletonReportsBySitting` for reports grouped by sitting, `SkeletonSearchResults` for both lists on Search when words are typed. Keep it coarse: a bar for each line of text the data will fill, and no icons. Words the page prints whatever the data, such as headings, row labels, tab names and links, show as words, and a bar stands only where a name or number will land, as the person hover card keeps its labels and links and shows a bar for each value. A section that can draw part of itself from data already loaded draws it, with bars for the rest, as `ChartPersonRecord` does inside `SkeletonPerson`. A filter form or row of tabs works before its data arrives, so the page renders it outside the loading branch, with empty option lists, and swaps only what the data fills, as `routes/people.index.tsx` does. Inside a skeleton it would mount again when the data lands, and a reader typing in it would lose the field. Royce's pick of 7 Dec 2026 (inbox round 142, draft 1), which replaced the 5 Dec rule of no copy. A line whose words are known before the data arrives keeps them too, because a bar cannot wrap the way the words do on a phone. `SkeletonSearchCountLine`, which both search skeletons use, renders the note on word forms itself, marked `invisible` and `aria-hidden="true"`, as `NoticeNotFoundSitting` does. Royce's ruling of 5 Dec 2026. A skeleton that stands in for a whole page fills the space between the header and the footer, with `flex-1` on its root (`main` is a flex column), so a short page keeps its footer where the skeleton put it and a long page grows below the fold. Never `min-h-screen`, which pushes the footer out of view and makes a short page shrink on load. Royce's pick of 15 Dec 2026 (`SkeletonMinistry`). When a page's layout changes, change its skeleton in the same commit. Never inline your own spinner wrapper; a `<Spinner />` belongs inside a button, not in place of a page.

Not everything that loads draws a skeleton. The rule under every loading state is that nothing moves when the data arrives, because content that jumps under the reader is worse than a short wait ([web.dev, Optimize CLS](https://web.dev/articles/optimize-cls)). A skeleton that flashes for a fraction of a second tells the reader nothing ([NN/g, Skeleton Screens 101](https://www.nngroup.com/articles/skeleton-screens/)). A wait under a second needs no loading state of its own. Shorten it by fetching on hover, as the `loader` in `routes/people.$personSlug.tsx` does, and draw the skeleton for the waits readers see, which on this site are first loads and phones. Royce's ruling of 7 Dec 2026. Pick the case that fits:

- **A page or section that waits for data** draws its shape in skeleton bars, as above.
- **A small piece that arrives after the page**, such as a line or a date, keeps its space and shows nothing. While its query loads, render the same element holding the real sentence with today's date as the placeholder, marked `invisible` and `aria-hidden="true"`, so it wraps like the real line at every width (`SiteFooter`, `NoticeNotFoundSitting`, `NoticeAttendanceUnavailable`).
- **A block that may or may not appear** keeps what sits below it in its skeleton until the block's query finishes, so the two arrive together. On Search the people matches sit above the results, so the results wait on `usePersonMatches` as well as their own query.
- **Content inside a popover or hover card** keeps its own pattern. A list shows a `<Spinner />` while it loads (`PopoverPersonFilter`), and a card with fixed labels shows a bar for each value (`HoverCardPerson`).

Royce's ruling of 5 Dec 2026.

```typescript
// Good
const { data, isLoading, isLoadingError } = useGetPerson({ person_slug })

if (isLoading) return <SkeletonPerson />
```

```typescript
// Bad — isFetching triggers on background refetches
if (isFetching) return <SkeletonPerson />

// Bad — one box with nothing of the page's shape
if (isLoading) return <Skeleton className="h-96 w-full" />

// Bad — inline spinner wrapper
if (isLoading) return (
  <div className="flex w-full flex-col items-center justify-center py-48">
    <Spinner />
  </div>
)
```

When a page depends on multiple queries, combine their `isLoading` flags:

```typescript
const { data: metadata, isLoading: isLoadingMetadata } = useGetSittingMetadata({ sitting_id })
const { data: speeches, isLoading: isLoadingSpeeches } = useGetSittingSpeeches({ sitting_id })

if (isLoadingMetadata || isLoadingSpeeches) return <SkeletonSitting />
```

---

## File and Folder Naming

| Thing                 | Convention        | Example                                                 |
| --------------------- | ----------------- | ------------------------------------------------------- |
| Folders               | `camelCase`       | `sittings/`, `tableSittingSpeeches/`                    |
| Component files       | `PascalCase.tsx`  | `FormSearchSpeeches.tsx`, `DialogDeleteSavedSearch.tsx` |
| Hook files            | `useCamelCase.ts` | `useHover.ts`, `useTheme.ts`                            |
| All other `.ts` files | `camelCase.ts`    | `getSittings.ts`, `interfaces.ts`                       |

Route files (`routes/`) use `kebab-case` and shadcn UI files (`components/ui/`) use their own conventions — both are exceptions driven by external tooling, not project rules.

## Component Naming

Components follow `[Category][Context].tsx`. The category is a prefix that describes what kind of component it is. The context is the specific subject it operates on — add as much as needed to disambiguate within the folder, but no more.

| Category          | Used for                                       | Example                                  |
| ----------------- | ---------------------------------------------- | ---------------------------------------- |
| `Index`           | Entry point for a feature folder               | `Index.tsx`                              |
| `Form`            | Form components                                | `FormSearchSpeeches.tsx`                 |
| `Dialog`          | Modal dialogs                                  | `DialogDeleteSavedSearch.tsx`            |
| `Table`           | Table renderers                                | `TableSittingSpeeches.tsx`               |
| `TableIndex`      | Table state owner + orchestrator               | `TableIndexSittingSpeeches.tsx`          |
| `TableFilters`    | Table filter controls                          | `TableFiltersSittingSpeeches.tsx`        |
| `TablePagination` | Table pagination wrapper                       | `TablePaginationSittingSpeeches.tsx`     |
| `TableColumns`    | Column definitions (hook file)                 | `useTableColumnsSittingSpeeches.tsx`     |
| `Button`          | Standalone button components                   | `ButtonCopyCitation.tsx`                 |
| `Card`            | Card display components                        | `CardSittingSummary.tsx`                 |
| `Chart`           | A chart drawn from records                     | `ChartPersonRecord.tsx`                  |
| `Badge`           | Status badges                                  | `BadgeReportType.tsx`                    |
| `Notice`          | Empty states and informational blocks          | `NoticeEmptySpeeches.tsx`                |
| `Popover`         | A trigger with its popover                     | `PopoverUnofficialTranscript.tsx`        |
| `HoverCard`       | A link with a card that opens on hover         | `HoverCardPerson.tsx`                    |
| `Sheet`           | A trigger with its side or bottom sheet        | `SheetSiteMenu.tsx`                      |
| `Row`             | One record rendered as a block in a list       | `RowSpeech.tsx`                          |
| `ActionBar`       | A group of actions on one record               | `ActionBarSpeechCopy.tsx`                |
| `Skeleton`        | A page or section's loading shape              | `SkeletonPerson.tsx`                     |
| `Icon`            | Icon wrapper components                        | `IconReportType.tsx`                     |
| `Section`         | A titled block of a page                       | `SectionForms.tsx`                       |
| `Heading`         | A section or notice heading                    | `HeadingSection.tsx`                     |
| `Swatch`          | A colour sample                                | `SwatchColour.tsx`                       |
| `Group`           | A titled list inside a section                 | `GroupColours.tsx`                       |
| `List`            | A list of records rendered as `ul` or `ol`     | `ListSpeeches.tsx`, `ListPartyNotes.tsx` |
| `Text`            | A text renderer with inline markup             | `TextTranscript.tsx`                     |
| `Snippet`         | A short excerpt with matches marked            | `SnippetHighlighted.tsx`                 |
| `Pagination`      | A shared pager (lives in `components/layout/`) | `PaginationInfiniteScroll.tsx`           |
| `Tooltip`         | A trigger with its tooltip                     | `TooltipColumnNote.tsx`                  |
| `Fieldset`        | A labelled group of related controls           | `FieldsetAppearanceChoice.tsx`           |
| `Link`            | A link with the site's shared styling          | `LinkExternal.tsx`                       |

When the category alone is self-explanatory within the folder, the context suffix can be omitted — e.g. `ActionBar.tsx` in a folder that only has one action bar. Add context when disambiguation is needed — e.g. `ActionBarSpeechCopy.tsx` when multiple action bars exist in the same folder.

`Index.tsx` in `routes/` stays lowercase (`index.tsx`) — that is a TanStack Router requirement, not a project convention.

---

## Function Naming

Function names reflect their specific use in context — never a generic description of the operation in the abstract.

```typescript
// Good — name tied to the specific domain operation
filterSpeechesBySpeaker(speeches: Speech[], speaker: string)
validateSearchTermAsync(term: string)

// Bad — generic, could apply anywhere
filterList(speeches: Speech[], speaker: string)
```

Functions read as verbs (`validateSearchTermAsync`), not nouns or class names (`SearchTermValidator`). If a name reads like a class, rename it to the action it performs.

---

## General Conventions

- Never write comments or JSDoc — names must be self-documenting. The only exception is a comment that gives a reason the name cannot carry: a non-obvious business constraint, or a technical reason such as a browser quirk, cache timing, or a port that must stay in step with the api (`hooks/useTheme.ts`, `lib/searchQuery.ts`, `api/client.ts`). The comment says why, never what the code does.
- Always use `import type` for type-only imports — makes the compile-time boundary explicit and keeps module evaluation clean.
- Never wrap a single element in a fragment — only use fragments when returning multiple siblings with no container element needed.
- Never leave `console.log` in production code. If an error needs surfacing, display a user-readable message — see [Error Display](#error-display).
- Shared helper functions used in more than one place belong in `src/lib/utils.ts`. Don't duplicate utilities across components.

```typescript
// Good
import type { Speaker } from '@/types/interfaces'
import type { ColumnDef } from '@tanstack/react-table'

// Bad
import { Speaker } from '@/types/interfaces'
import { ColumnDef } from '@tanstack/react-table'
```

## Navigation and Menu Items

Define nav and menu items as a typed constant array and map over them in JSX. Never hardcode items inline — a constant array makes the list easy to extend without touching render logic.

```tsx
// Good
const NAV_ITEMS = [
  { label: 'Home', to: '/' },
  { label: 'Design', to: '/design' },
] as const

{NAV_ITEMS.map((item) => (
  <NavButton key={item.label} to={item.to}>
    {item.label}
  </NavButton>
))}

// Bad — items hardcoded inline
<NavButton to="/">Home</NavButton>
<NavButton to="/design">Design</NavButton>
```

A list gets a word in the bar (`NAV_ITEMS`) only when readers start from it. Any other list is linked under the title of the list it belongs to, through `ListSubpageLinks` in `PageHeader`'s `belowDescription`, in the look of the Act page's details line. Sittings links Recorded votes and Budgets, People links Ministries and Seats, and Ministries links Organisations. Put the list readers use most first. Royce's pick of 25 Dec 2026 (inbox round 198, draft 1), with Ministries before Seats because Seats is "honestly not very useful". The breadcrumb of a list linked this way, and of each page under it, names every list above it, so every step up is one click. Organisations reads Home, People, Ministries, Organisations. On a phone the trail gives way to one back link to the page's parent, as on a person page. `/budgets` opens the latest Budget and is no list, so a Budget's trail goes from Sittings straight to the Budget. A report's trail starts Home, Sittings too, and the pages under About show "About" as their back link on a phone (`BreadcrumbAbout`). The bar marks the item a page's trail goes through (`pathsUnder` in `NAV_ITEMS`), so Ministries marks People. Royce's rulings of 27 Dec 2026.

A tab, and the type filter on a Member's page, changes the address with `replace: true`, so one press of the browser's Back button leaves the page however many tabs the reader opened. Royce's ruling of 27 Dec 2026.

## Named Handlers

Extract event handlers as named functions rather than inlining anonymous functions in JSX. Inline handlers make JSX harder to scan and the logic harder to reuse.

```tsx
// Good
function toggleSpeechSearch() {
  setIsSearching((prev) => !prev)
}

<button onClick={toggleSpeechSearch}>Search</button>

// Bad — anonymous handler inline
<button onClick={() => setIsSearching((prev) => !prev)}>Search</button>
```

## Boolean Naming

Boolean variables always use an `is`/`can`/`has` prefix — `isSubmitted`, `canSubmit`, `hasSpeeches`. A plain noun or verb without the prefix doesn't read as a boolean predicate at the call site.

```typescript
// Good
const isSubmitted = true
const canSubmit = false
const isViewingAttendance = true

// Bad — not immediately readable as a boolean
const submitStatus = true
const viewingAttendance = false
```

## State Typing

Always pass an explicit type parameter to `useState`. When the initial value is `false`, `0`, or `''`, TypeScript infers the primitive type and loses the domain type — be explicit.

```typescript
// Good
const [sortOrder, setSortOrder] = useState<SortOrder>(SortOrder.NEWEST)
const [dateRange, setDateRange] = useState<DateRangeFilterValue>(
  DateRangeFilterValue.ALL
)
const [isOpen, setIsOpen] = useState<boolean>(false)

// Bad — loose typing, domain type lost
const [sortOrder, setSortOrder] = useState('newest')
const [isOpen, setIsOpen] = useState(false)
```

## Enum State Machines

When a UI component can be in more than two mutually exclusive states, model it as an enum rather than multiple boolean flags. Boolean flags compound — two flags give four possible states, most of which are invalid.

```typescript
// Good — enum state machine, one valid state at a time
enum SittingView {
  TRANSCRIPT = 'Transcript',
  ATTENDANCE = 'Attendance',
}

const [view, setView] = useState<SittingView>(SittingView.TRANSCRIPT)

if (view === SittingView.TRANSCRIPT) return <Transcript />
if (view === SittingView.ATTENDANCE) return <Attendance />

// Bad — two flags, three invalid combinations possible
const [isViewingTranscript, setIsViewingTranscript] = useState(true)
const [isViewingAttendance, setIsViewingAttendance] = useState(false)
```

## Hook Return Shape

Custom hooks always return a named object, never a tuple — positional unpacking breaks silently when a hook grows a new value.

```typescript
// Good
const { customRef, hovering } = useHover()
const { theme, setTheme } = useTheme()

// Bad
const [customRef, hovering] = useHover()
```

## Dialogs

### State Ownership

Use the self-contained pattern by default — the dialog owns its own `open` state and embeds a `DialogTrigger`. This keeps the trigger and the dialog co-located and minimises boilerplate at the call site.

```tsx
export function DialogDeleteSavedSearch({ searchId }: Props) {
  const [open, setOpen] = useState<boolean>(false)

  function stopRowClick(event: MouseEvent) {
    event.stopPropagation()
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <button onClick={stopRowClick}>
          <Trash2 size={20} />
        </button>
      </DialogTrigger>
      <DialogContent>...</DialogContent>
    </Dialog>
  )
}
```

Use the parent-controlled pattern only when the dialog needs to be opened without a dedicated trigger button, or from more than one place:

```tsx
// Dialog — no DialogTrigger, state comes from outside
export function DialogRenameSavedSearch({ isOpen, setIsOpen, ...props }: Props) {
  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogContent>...</DialogContent>
    </Dialog>
  )
}

// Parent controls when it opens
const [isOpen, setIsOpen] = useState<boolean>(false)
<DialogRenameSavedSearch isOpen={isOpen} setIsOpen={setIsOpen} ... />
```

### `DialogTrigger` inside clickable containers

When the trigger sits inside a clickable parent (e.g. a table row), always call `e.stopPropagation()` on the trigger to prevent the row click from firing as well:

```tsx
<DialogTrigger asChild>
  <button onClick={stopRowClick}>
    <Trash2 size={20} />
  </button>
</DialogTrigger>
```

### Structure

Every dialog follows this structure:

```tsx
<DialogContent className="bg-background flex flex-col gap-8 p-8">
  <DialogHeader>
    <DialogTitle>Title</DialogTitle>
    <DialogDescription hidden />
  </DialogHeader>

  {/* Body content */}

  {errorMessage && (
    <div className="flex flex-row gap-4">
      <TriangleAlert className="text-destructive" />
      <p className="text-destructive">{errorMessage}</p>
    </div>
  )}

  {/* Action buttons */}
</DialogContent>
```

`<DialogDescription hidden />` is always required — Radix emits an accessibility warning without it.

### Cancel button

Always use `DialogClose` to wrap the cancel button so Radix handles closing. Never call `setOpen(false)` manually for cancel:

```tsx
// Good
<DialogClose asChild>
  <Button variant="outline">Cancel</Button>
</DialogClose>

// Bad
<Button onClick={() => setOpen(false)}>Cancel</Button>
```

## Error Display

Render inline errors with `TriangleAlert` and the message text, both in `text-destructive`. Place the error below the main content and above any action buttons so it is conspicuous without obscuring the content.

```tsx
{
  errorMessage && (
    <div className="flex flex-row gap-4">
      <TriangleAlert className="text-destructive" />
      <p className="text-destructive">{errorMessage}</p>
    </div>
  )
}
```

Any user action that could resolve the error must clear it first — see [Mutation Error Pattern](#mutation-error-pattern) for the clearing behaviour.

Inside a popover, an inline load error may use the small icon (`size-4`) and no retry button, because closing and opening the popover loads again (`PopoverPersonFilter`).

The `TriangleAlert` + `text-destructive` treatment above is for **inline** errors — a failed mutation inside a form or dialog. A **failed page-level fetch** (a query's `isLoadingError`) uses an error notice instead — see [Error Notices](#error-notices).

## Error Notices

When a page-level query fails with no data to show (`isLoadingError`), render a dedicated `Notice{Error}{Feature}` component — never inline the fallback JSX in the page/`Index` component, and never reuse the inline [Error Display](#error-display) treatment for a full-page state. The error notice is a sibling to the feature's empty-state notice (e.g. `NoticeErrorSpeeches` next to `NoticeEmptySpeeches`) and shares its centred layout, so the error and empty states sit identically in the page. Most error notices are thin wrappers over `components/layout/NoticeError.tsx`, which builds the layout below and takes `title`, `description`, `onRetry` and `isRetrying`.

The page component owns the query and branches on its flags — the notice only renders and reports intent back up:

```tsx
const { data, isLoading, isLoadingError, refetch, isRefetching } =
  useGetSittingSpeeches({ sitting_id })

function retrySpeeches() {
  void refetch()
}

if (isLoading) return <SkeletonSitting />
if (isLoadingError) {
  return (
    <NoticeErrorSpeeches onRetry={retrySpeeches} isRetrying={isRefetching} />
  )
}
```

**Branch on `isLoadingError`, never `isError`.** `isError` is also true when a background refetch fails on a query that still holds data. The query keeps that state the next time a page mounts it, until its refetch succeeds, so a page that branches on `isError` flashes the error notice over data it already has. `isLoadingError` is true only when there is no data to show. The one exception is a check that must hide data already on screen, such as the 410 for a report taken down.

**Retry is the primary action.** A failed fetch is usually transient, so the notice must let the user recover in place rather than only navigating away. Expose retry via an `onRetry: () => void` prop wired to the query's `refetch`, and an `isRetrying: boolean` prop wired to `isRefetching` — the notice never calls the API hook itself, exactly as a form receives mutation state from its parent.

The one exception is a failure that a retry would repeat. A search stopped at the API's time limit times out again on the same words and filters, so `NoticeErrorSearchTimedOut` has no retry button, its body names the filters that narrow the search, and `shouldRetryQuery` in `main.tsx` does not retry it. On a phone the Sort control stays above it, because the notice takes the place of the results list that holds the control. A notice whose retry would fail the same way and that needs no escape has no actions row, as `NoticeErrorSearchExcludedWordsOnly` and `NoticeErrorSearchTooManyAlternatives`. It takes no props, and its body says what to change.

The anatomy is fixed:

- **Container** — centred column, owning its own vertical rhythm: `flex w-full flex-col items-center justify-center gap-12 py-24`. Never wrap the notice in an `h-[100vh]` / `h-screen` shell — `py-24` is the standard, matching the empty-state notice.
- **Icon** — `TriangleAlert` at `size={40}` in `text-destructive`. Red is reserved for the icon; it is the only red element.
- **Headline**. An `h2`, one short line, `text-base font-semibold text-foreground`. States what failed, not how (e.g. "Couldn't load the speeches"). A notice that replaces the whole page passes `level="h1"` to `NoticeError` or `NoticeEmpty`, so the page keeps a first-level heading and the tab takes the headline as its title (`HeadingNotice`). A notice inside a section takes the level under the section's heading, `level="h3"` under an `h2` (`ListPersonReports`).
- **Body** — muted supporting copy, `max-w-100 text-sm text-muted-foreground`. Explains the failure and suggests trying again.
- **Actions** — a row that wraps and is centred (`flex flex-row flex-wrap items-center justify-center gap-4`). The secondary escape is a `Link` to `/` inside `<Button variant="outline" asChild>` ("Back to home"), so it is a real link, not a click handler. Retry is the primary `variant="default"`. The retry button follows [Button Pending State](#button-pending-state) — disabled while `isRetrying`, `Spinner` + progressive label ("Retrying…").

When the failure carries detail worth showing, read it from the `ApiError` thrown by `@/api/client` (`error.status`, `error.body`) rather than from the raw error object. The notice itself still receives only `onRetry` and `isRetrying`.

```tsx
interface NoticeErrorProps {
  title: string
  description: string
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeError({
  title,
  description,
  onRetry,
  isRetrying,
}: NoticeErrorProps) {
  return (
    <div
      role="alert"
      className="flex w-full flex-col items-center justify-center gap-12 py-24"
    >
      <div className="flex flex-col items-center justify-center gap-3 text-center">
        <TriangleAlert
          size={40}
          aria-hidden="true"
          className="text-destructive"
        />
        <h2 className="text-foreground text-base font-semibold">{title}</h2>
        <p className="text-muted-foreground max-w-100 text-sm">{description}</p>
      </div>
      <div className="flex flex-row flex-wrap items-center justify-center gap-4">
        <Button variant="outline" asChild>
          <Link to="/">
            <ChevronLeft />
            Back to home
          </Link>
        </Button>
        <Button variant="default" disabled={isRetrying} onClick={onRetry}>
          {isRetrying ? (
            <>
              <Spinner />
              Retrying…
            </>
          ) : (
            <>
              <RotateCw />
              Try again
            </>
          )}
        </Button>
      </div>
    </div>
  )
}
```

## Mutation Error Pattern

Always clear `errorMessage` to `''` before calling `mutate`, then set it in `onError`. Setting it only in `onError` leaves a stale error from the previous attempt visible while a new attempt is in flight.

`onError` receives the `ApiError` thrown by `@/api/client`. Pick the user-facing message from `error.status` when the status matters; never render `error.body` straight into the UI.

```typescript
// Good
const onSubmit = (values: FormValues) => {
  setErrorMessage('')
  mutate(values, {
    onSuccess: () => {
      /* ... */
    },
    onError: (error: ApiError) =>
      setErrorMessage(
        error.status === 422
          ? 'Check the form and try again.'
          : 'Failed to save changes.'
      ),
  })
}

// Bad — previous error stays on screen during new attempt
const onSubmit = (values: FormValues) => {
  mutate(values, { onError: showSaveError })
}
```

## Button Pending State

Loading buttons always: disable on `isPending`, render `Spinner`, and change the label to the progressive verb form. Never use a generic "Loading…" label. The `Button` component's `gap-2` base class handles spacing between the spinner and label automatically.

```tsx
// Good
<Button disabled={isPending} type="submit">
  {isPending ? (
    <>
      <Spinner />
      Saving…
    </>
  ) : (
    'Save'
  )}
</Button>
```

`Spinner` draws in the current text colour, so it matches the button variant without a colour prop. The `Button` base class sizes child icons to `size-4`, so do not pass a size.

## Form Character Limits

Character limits must be defined as named constants at function scope, never inlined at the display site.

```typescript
// Good
const SEARCH_NAME_CHAR_LIMIT = 256

<p>{name.length} / {SEARCH_NAME_CHAR_LIMIT} Characters</p>

// Bad
<p>{name.length} / 256 Characters</p>
```

## Forms

### File Placement

Forms live in their component's folder by default. Move a form to `src/forms/` only when it is used in more than one place — the shared location signals that it is intentionally reusable.

### Schema Co-location

The Zod schema always lives in the same file as the form component. Never extract a schema into a separate file — if a schema needs to be shared, that means the form itself should be shared and moved to `src/forms/`.

```typescript
const formSchema = z.object({
  name: z.string().min(1, { error: 'Name is required.' }),
  export_format: z.enum(ExportFormat),
})

export function FormExportSpeeches(...) {
  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: { name: '', export_format: ExportFormat.CSV },
  })
}
```

### Static Constants at Module Scope

Define `formSchema` and other static constants at module scope, not inside the component function. A constant defined inside a component is recreated on every render — if it does not close over props or state, it belongs outside.

```typescript
// Good — defined once at module scope
const formSchema = z.object({
  name: z.string().min(1, { error: 'Name is required.' }),
})

export function FormCreateSavedSearch() {
  const form = useForm<z.infer<typeof formSchema>>({ ... })
}

// Bad — recreated on every render
export function FormCreateSavedSearch() {
  const formSchema = z.object({
    name: z.string().min(1, { error: 'Name is required.' }),
  })
  const form = useForm<z.infer<typeof formSchema>>({ ... })
}
```

This applies to any constant that doesn't depend on component state or props — option arrays, config objects, default values, and similar static data.

### Validation Error Messages

Validation error messages belong in the Zod schema, not rendered manually in JSX. This keeps validation logic and its messaging co-located.

```typescript
// Good
const formSchema = z.object({
  query: z.string().min(1, { error: 'Enter a search term.' }),
})

// Bad
{!queryValue && <p className="text-destructive">Enter a search term.</p>}
```

### Enum Fields

Always use `z.enum()` with the TypeScript enum to validate enum-typed fields — never `z.string()` for a field whose values come from an enum.

```typescript
// Good
const formSchema = z.object({
  sort_order: z.enum(SortOrder),
  export_format: z.enum(ExportFormat),
})

// Bad — string allows any value, loses type safety
const formSchema = z.object({
  sort_order: z.string(),
})
```

### Mutation Ownership

By default, a form owns its mutation internally — it calls the hook, calls `mutate()` in `onSubmit`, and manages `isPending` and `errorMessage` itself.

Pass mutation state as props (`onSubmit`, `isPending`, `errorMessage`) only when the parent needs to observe the pending state for UI outside the form — for example, a loading indicator in a results list while the form submits.

```typescript
// Default — form owns the mutation
export function FormRenameSavedSearch({ searchId }: Props) {
  const { mutate, isPending } = useRenameSavedSearch()
  const [errorMessage, setErrorMessage] = useState<string>('')
  // ...
}

// Exception — parent owns mutation because pending state drives external UI
export function FormRefineSearch({ onSubmit, isPending, errorMessage }: Props) {
  // form handles field state only
}
```

### Pre-populating Edit Forms

Edit forms receive existing data as props from a parent that has already resolved the query. Pass the data directly into `defaultValues` — never use `useEffect` + `form.reset()` to populate after mount.

The parent gates rendering behind `isLoading` so the form always initialises with real data.

```typescript
// Parent
if (isLoading) return <SkeletonFormEditSavedSearch />
return <FormEditSavedSearch description={data.description} />

// Form
export function FormEditSavedSearch({ description }: Props) {
  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: { description },
  })
}
```

### Reset

Call `form.reset()` in `onSuccess` after a successful submission. Do not reset on close or cancel — a failed or abandoned form preserves its state. The one exception is Search's Filters sheet on a phone, as [Filter forms](#filter-forms) says.

```typescript
function closeAfterSave() {
  form.reset()
  setIsOpen(false)
}

function showSaveError() {
  setErrorMessage('Failed to save changes.')
}

mutate(values, { onSuccess: closeAfterSave, onError: showSaveError })
```

### Pending State

Disable all form inputs while `isPending` — not just the submit button. This prevents the user from editing fields mid-submission.

```typescript
<Input {...field} disabled={isPending} />
<Select disabled={isPending}>...</Select>
<Button type="submit" disabled={isPending}>...</Button>
```

### Filter forms

A filter or sort control applies as soon as its value changes, with no Apply button. A date field applies on blur, and only when its value changed. Free-text words sent to the API wait for Enter or the Search button. Words that filter a list already loaded in the page, such as Name on /people, apply as they are typed, and those boxes have no Search button. On a phone, where filters sit in a sheet over the results, the sheet's "Show results" button applies them. Closing Search's sheet any other way, by its ×, a tap outside it or Escape, puts its fields back to the search on screen, so the next search does not pick up a choice made by mistake (`FormSearch`, Royce's ruling of 20 Dec 2026). On /people they apply as they change, so the button only closes the sheet.

The two filter forms differ on purpose. Search keeps its constituency field without the Find your constituency link People has (`TextConstituencyHint`), and the clear controls stay different: an outline Clear search button that People always shows (`FormFilterPersons`), and a Clear filters link beside the active-filter chips on Search (`ListActiveFilters`). Royce rejected aligning them on 2 Dec 2026 (round 85).

Person and Constituency open a list with a search box. Ministry, Parliament and Type are selects. Ministry became a select on every screen because it lists 23 ministries, about as many as Parliament's 19 (`SelectMinistryFilter`, Royce's ruling of 20 Dec 2026). Every list starts with the row that reads what its field shows when nothing is chosen (Any person, Any constituency, Any ministry, All Parliaments, All types), and the chosen row carries the select's tick (`IconChosenRow`). Picking the first row clears the choice. A list with a search box shows that row while the box is empty and starts its highlight on the chosen row, as a select does. It still opens at its top, so the row stays in view when the chosen row sits far down the list (`useListOpenedAtTop`). On Search the active-filter chips still remove a filter too, and a first row that leaves the search with no words and no filter clears it as the chip does, instead of asking for words or a filter. Royce's ruling of 20 Dec 2026. It replaced his pick of 3 Dec 2026 (round 92, draft 1), under which only People had the Any constituency row, shown once a constituency was chosen, and Search cleared a constituency only through its chip. In a list with a search box, Return picks the highlighted row only once something is typed or the arrow keys have moved the highlight, so Return in an empty box picks nothing (`useReturnInEmptyBox`, Royce's ruling of 20 Dec 2026). On a phone such a list opens near the top of the screen, over the Filters sheet, in a box that copies the desktop popover, with no title or back link. Its rows end above the keyboard, and a tap anywhere outside it closes it, as a select does (`SheetFilterList`, Royce's ruling of 20 Dec 2026). It replaced the page with a back link from his pick of that morning (inbox round 177, draft 4).

---

## Buttons

### Variants and Sizes

Always use a defined variant and size from `button.tsx`. Never use `className` to override button colours, dimensions, or spacing. If the right variant or size doesn't exist, add it to `button.tsx`. Placement classes, which set where the button sits in its parent rather than how it looks, are fine: `flex-1` in `FormSearch` and `FormFilterPersons`, `self-end` in `DialogEmbedCode`.

`button.tsx` also holds three variants and three sizes with a few callers each. Variant `field` is an outlined, normal-weight button whose content spreads to both ends (`justify-between`), for the person and constituency filters in the search form (`PopoverPersonFilter`). Variant `inverse` is a transparent button with a band border and band text, for controls on the dark header band (`SheetSiteMenu`, `PopoverAppearance`). Variant `quiet-outline` is `quiet` with a separator border on the page background, for the copy button in the corner of each example prompt on `/about/ai-assistants` (`ButtonCopyPrompt`). Size `touch` is 36px high and 44px on a coarse pointer, for a button with a label and a small icon (`ButtonJumpToTop`). Size `icon-line` is a 28px square whose hit area extends 8px past its edge, for a button set in a line of text (the speech actions button in `PopoverSpeechActions`). Size `full-row` is a 44px high, full-width, left-aligned row, for the items of a menu (`PopoverSpeechActions`).

### Naming New Variants and Sizes

When adding a new variant or size to `button.tsx`:

- **Variants** describe visual role and hierarchy — not where the button is used. Use names like `default`, `secondary`, `outline`, `ghost`, `link`, `destructive`.
- **Sizes** describe dimensions — not where the button is used. Use names like `sm`, `default`, `lg`, `icon`.

### Button States

Every variant in `button.tsx` must define all three states using the corresponding semantic tokens, e.g. `bg-primary hover:bg-primary-hover active:bg-primary-active`:

| State   | Tailwind prefix | Token pattern                     |
| ------- | --------------- | --------------------------------- |
| Default | —               | variant's base bg and text tokens |
| Hover   | `hover:`        | `{variant}-hover` token           |
| Pressed | `active:`       | `{variant}-active` token          |

The disabled state is handled globally in the base class — do not override it per variant unless the variant requires a transparent background when disabled (e.g. `ghost` variants).

Recorded exception: `default` rests on `primary-rest`, a step darker than `primary`, so its hover and pressed fills get lighter rather than darker. `primary` stays the fill of checked controls such as the radio and the switch.

Recorded exception: `outline`, `ghost`, `quiet`, `quiet-toggle` and `quiet-outline` have no fill of their own, so they use the shared `accent` surface for hover (`hover:bg-accent hover:text-accent-foreground`) and `secondary-active` for pressed. `quiet` is a ghost button with muted text for small actions repeated on every item in a list, such as the per-speech copy buttons. `quiet-toggle` is `quiet` that keeps its hover fill while its popover is open, for the paragraph menu button on phones. `link` has no background in any state; its hover is the underline only.

Recorded exception: `field` uses the shared `accent` surface for hover and `secondary-active` for pressed, as `outline` does. `inverse` sits on the header band, so it uses the band tokens: `band-hover` for hover and `band-active` for pressed.

---

## Conditional Branching

Use `if` for rendering UI — early returns for loading/error states and enum-driven JSX. Always include a final fallback return to make exhaustive intent visible and catch enum additions at review time.

```typescript
// Good
if (isLoading) return <SkeletonSitting />
if (isLoadingError) return <NoticeErrorSitting onRetry={retrySitting} isRetrying={isRefetching} />

if (view === SittingView.TRANSCRIPT) return <Transcript />
if (view === SittingView.ATTENDANCE) return <Attendance />
if (view === SittingView.SUMMARY) return <Summary />
return <UnknownView />
```

Use `switch` for longer non-rendering logic chains — filter functions, value mappings, and similar pure computations.

```typescript
// Good
filterFn: (row, columnId, filterDate) => {
  switch (filterDate) {
    case DateRangeFilterValue.ALL:
      return true
    case DateRangeFilterValue.TODAY:
      return isToday(rowDateValue)
    case DateRangeFilterValue.LAST_7_DAYS:
      return isWithinLastNDays(rowDateValue, 7)
    case DateRangeFilterValue.LAST_30_DAYS:
      return isWithinLastNDays(rowDateValue, 30)
    default:
      return false
  }
}
```

When there is a single positive condition, return it directly rather than splitting into two `return` statements:

```typescript
// Good — single condition, returned directly
return isPending ? <Spinner /> : null

// Bad — unnecessary early-return split for a single condition
if (isPending) return <Spinner />
return null
```

The early-return style is for multiple guard clauses (loading, error, enum branches) — not for a single binary condition.

## Styling

### Colours

Always use the named semantic tokens generated into `src/palette.css` — never raw Tailwind palette names, arbitrary hex values, colour-named tokens like `text-crimson`, or the named source colours through arbitrary-value syntax (`bg-(--panelling)`):

```tsx
// Good
<div className="bg-background text-foreground border-border" />
<p className="text-destructive" />

// Bad — raw palette name
<div className="bg-white text-black border-gray-300" />

// Bad — arbitrary hex
<div className="text-[#FFFFFF]" />

// Bad — colour-named token, not semantic
<p className="text-crimson" />
```

If a colour is needed that doesn't exist as a token yet, add it — don't inline it:

- Add a named source colour (or reuse one) and a semantic token that points at it for light and dark in `src/palette/palette.ts`, run `pnpm palette` to regenerate `src/palette.css`, then register the token in the `@theme inline` block in `index.css` as `--color-<name>`
- Theme-invariant tokens still get both a light and a dark entry in `palette.ts`, pointing at the same named colour

Never use opacity utilities to lighten a colour. The on-screen colour is a composite of the token and whatever is behind it — it will differ across backgrounds and between light and dark mode. Define a dedicated lighter token instead.

```tsx
// Good — dedicated token at the right lightness
<p className="text-muted-foreground" />

// Bad — opacity-derived colour, varies by background
<p className="text-foreground opacity-50" />
<p className="text-foreground/50" />
```

The one exception is when opacity is _necessary_ to show what sits behind the coloured element — a semi-transparent overlay or scrim, where seeing through to the content underneath is the point. Even then, the base colour is still a semantic token, never a raw palette name.

```tsx
// Good — scrim over the page, opacity is intentional so the content shows through
<div className="absolute inset-0 bg-overlay/60" />

// Bad — same intent, but raw palette name instead of a token
<div className="absolute inset-0 bg-black/60" />
```

### Animations

**Loading indicators** always use `Spinner` from `@/components/ui` — never a custom `div` spinner or a bare `Loader2`. Size to context with a `size-*` class:

```tsx
// Good
<Spinner />   // inside a button, sized by the Button base class
<Spinner className="size-6" />  // standalone inline indicator

// Bad — custom div spinner
<div className="h-4 w-4 animate-spin rounded-full border-2 border-white border-t-transparent" />

// Bad — Loader2
<Loader2 className="h-4 w-4 animate-spin" />
```

**No decorative animation.** Motion answers a user action (open, close, expand, hover) or shows real progress. Nothing moves on its own: no entrance fades, no scroll reveals, no pulsing status dot, no bounce easing. The app is a read-only record with no background process to signal. If an animation is needed, define it in `src/index.css` with an `--animate-*` variable in the `@theme` block and the matching `@keyframes`, and never inline `style={{ animation: ... }}`. Built-in animations from `tw-animate-css` are fine to use as they are.

**Transitions** name the property they animate and follow standard durations by context. Never use `transition-all`, which animates layout properties nobody asked for. Primitives in `components/ui/` keep the classes shadcn ships with.

| Context                 | Classes                                                              |
| ----------------------- | -------------------------------------------------------------------- |
| Hover (colour, opacity) | `transition-colors duration-150` / `transition-opacity duration-150` |
| Expand/collapse content | `transition-[grid-template-rows] duration-300 ease-in-out`           |
| Drawer / sidebar        | `transition-transform duration-200 ease-out`                         |

For expand/collapse, put the transition on a grid wrapper that moves between `grid-rows-[0fr]` and `grid-rows-[1fr]`. Use `transition-[height]` instead when the open height is fixed.

Hover never scales (`hover:scale-*`). It is a colour or background step.

Do not use `duration-1000` or similar long durations to simulate a progress bar. If a real progress value is unavailable, use a `Spinner`.

### Custom CSS (`index.css`)

`index.css` is only for things that genuinely cannot be expressed in a Tailwind `className` — Radix `data-state` attribute selectors, scrollbar overrides, and global resets. All other styling belongs in `className`. The Tailwind import, the `@import` of the generated `palette.css` and the `@theme inline` block are the other permitted contents. `palette.css` is generated; never edit it by hand.

```css
/* Good — data-state selector not expressible in Tailwind */
.accordion-trigger[data-state='open'] {
  background-color: var(--color-accent);
}

/* Bad — this belongs in className */
.my-button {
  background-color: var(--color-primary);
  padding: 1rem;
}
```

### `className` Strings

Use a plain string for `className` when the value is static. Never wrap it in `{}` or a template literal unnecessarily.

```tsx
// Good
<div className="flex flex-col gap-4" />

// Bad — unnecessary JSX expression
<div className={"flex flex-col gap-4"} />

// Bad — unnecessary template literal
<div className={`flex flex-col gap-4`} />
```

Only reach for `{}` when the value is actually dynamic — and then use `cn()`.

### Conditional classes

Always use `cn()` for conditional classes — never string interpolation or raw ternaries in `className`. `cn()` handles class deduplication and merge conflicts that string interpolation cannot.

```tsx
// Good
<div className={cn('base-class', isActive && 'bg-muted', isDisabled && 'text-muted-foreground cursor-not-allowed')} />

// Bad
<div className={`base-class ${isActive ? 'bg-muted' : ''} ${isDisabled ? 'text-muted-foreground' : ''}`} />
```

## Visual design

Most of this app is written by Claude, and Claude's defaults with shadcn and Tailwind produce AI tells. An AI tell is a visible pattern that people associate with AI-generated websites. This section lists the AI tells in layout, type, colour, radius, shadow, icons and motion that apply to a record browser. AI tells in copy are in [Copy](#copy). Each symptom below links its source once. The rules come from a review of AI tells run on 14 Oct 2026, and the examples are the changes Royce accepted from it.

**Clear fix or taste proposal.** Fixing an AI tell is a clear fix when the fix removes something broken, fake or non-functional, or brings code into line with a hard rule below. Apply a clear fix without asking. Fixing an AI tell is a taste proposal when the fix changes type, colour, spacing, layout, radius, shadow, icons or component choice beyond what a rule requires, or reverses a pick recorded here. A taste proposal goes to Royce as a before and after screenshot with the AI-look reason, and nothing reaches master until he accepts it.

### Symptoms

- **Cards for a list of records** (also: card grid, cards for everything). Search results, reports, sittings and links rendered as a column or grid of bordered cards. Fix: divided rows, `border-separator border-b py-3 last:border-b-0` on each `<li>`, as on search results (`ListReportMatches`). The People and Acts indexes tighten their rows to `py-2` (`ListPersons`, `ListActs`, Royce's picks of 3 Dec 2026, round 89). Both lists on Search use `py-4` when words are typed, as round 65 ruled for search results (`RowReportWithSpeeches`). Card is for a self-contained object shown side by side, never for a list item. [Impeccable](https://www.impeccable.style/slop).
  Before: home as three equal cards in `grid gap-4 md:grid-cols-3`, and search results as 20 shadowed cards. After: full-width row links (`routes/index.tsx`) and divided rows (`ListReportMatches.tsx`).
- **Stat grid** (also: hero metric, big number with small label). A grid of large figures with captions above any real content. Fix: a table with a "Measure" and a "Count" column, [Numeric Columns](#numeric-columns) rules, and figures at body weight. [Anthropic, frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md).
  Before: nine big serif numbers in `grid sm:grid-cols-2 lg:grid-cols-3` on `/about/coverage`, a full screen at 375 px. After: `TableCoverageCounts`, a two-column table, which left the site with the rest of the Full counts section on 6 Dec 2026.
- **Stacked elevation** (also: elevation soup). A border and a shadow on the same element, or a ring on top of both. Fix: a border for anything on the page. A shadow is only for a layer that floats above the page (popover, dropdown, tooltip, sheet, dialog), and those primitives already set it in `components/ui/`. [Impeccable](https://www.impeccable.style/slop).
  Before: `card.tsx` with `border` and `shadow-sm`. After: `border` only.
- **Rounded everything** (also: pills by reflex). `rounded-full`, `rounded-xl` or `rounded-2xl` on tags, controls and sections because it is the default. Fix: SGDS radii from `docs/sgds-tokens.md`. Use `rounded-sm` (4px) for indicators such as badges, `rounded-md` (8px) for interactive and form controls, and `rounded-lg` for a card. `rounded-full` is only for something round, such as an avatar placeholder. [DeSlop](https://github.com/nate-zz/DeSlop).
  Before: `badge.tsx` with `rounded-full`, about 25 pills in one viewport on a sitting page. After: `rounded-sm`.
- **Loud repeated actions.** The same outlined or filled buttons repeated on every item, competing with the content. Fix: per-item actions use the `quiet` button variant (see [Buttons](#buttons)). Only the page-level action is outlined. [Anthropic, frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md).
  Before: one ghost and one outline button under every speech, including "Question put, and agreed to." After: `ActionBarSpeechCopy` with `quiet` icon buttons.
- **Decorative effects.** Gradient backgrounds, gradient text (`bg-clip-text`), glassmorphism (`backdrop-blur`), glow shadows, a coloured border stripe wider than 1px on one side of a card, blobs, grain and floating shapes. Fix: delete them. Colour comes from the semantic tokens in [Colours](#colours) and means something. [DeSlop](https://github.com/nate-zz/DeSlop).
  Before (illustrative): `<h1 className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">`. After: `<h1 className="font-serif">`.
- **Template chrome.** A tracked all-caps eyebrow label above a heading, 01/02/03 markers on content that isn't a sequence, one word of a heading in italic or a colour, middle-dot meta strings, "→" appended to link text, an icon in a tinted rounded square above a heading, emoji as icons, and monospace used to look technical. Fix: delete it. A heading needs no label above it, and icons come from `lucide-react` at one size and stroke. [Anthropic, frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md).
  Before (illustrative): `<p className="text-xs tracking-wider uppercase">Archive</p>` above `<h1>Sittings</h1>`. After: `<h1>Sittings</h1>`.
- **Scaffold in the product** (also: generator residue). Placeholder `href="#"` links, specimen pages such as `/design` in the primary nav, and the same destination linked twice in one view. Fix: every link goes somewhere real, `/design` is not linked from the site, and each destination is linked once per view. The footer and header are part of every view. A body link to a page or URL either one already links is a duplicate, unless it points somewhere more specific (a section anchor, one report's URL, a mailto with a pre-filled subject) or is a step in instructions the reader is following. Breadcrumbs are exempt, because they show where a page sits, which the header does not. An error notice's escape link to home is exempt too, because it is the reader's way out of a failed page. The home page's rows are the exception, because they are the home page's content: they may repeat a header or footer link. A search result's title may open the same paragraph as the first excerpt under it, because a reader who presses the bold title expects the match (Royce's ruling of 7 Dec 2026). [Hallmark](https://github.com/Nutlope/hallmark).
  Before: a header nav of Home, Search, Sittings, People, Coverage, Design and Palette that wrapped to two rows at 375 px, and "Read on the official record" in both the metadata list and the alert below it. After: `NAV_ITEMS` of Search, Sittings, People and Coverage (the wordmark links home), and one official-record link per page: on a report, the "Source" link after the details row in `SectionReportHeader`, and on a sitting, the lowercase "source" link after the lowercase details line in the header in `routes/sittings.$sittingDate.tsx`, with `TextSource` printing its Source line as plain text; on an Act, the link in `TextSource`.
- **Decorative motion.** See [Animations](#animations): no `transition-all`, no hover scale, nothing that moves on its own. [Hallmark](https://github.com/Nutlope/hallmark).

### Rules for this codebase

- **Records are rows.** Any list of reports, speeches, sittings, people or links is a list of divided rows. A table is for values a reader compares down a column, such as the person record, the costs table on `/support` and the recorded votes on `/divisions`, whose Ayes, Noes and Abstentions each take a column (`TableDivisions`, Royce's ruling of 26 Dec 2026, round 206). The page's `Dissents and abstentions` tab copies it (`TableDissents`, his ruling of the same day, round 208), and both draw through `TableVotes`. The person page's Recorded votes tab lists that member's counted votes, dissents and abstentions in the same table by date, with one Listed as column (`TablePersonDivisions`, Royce's ruling of 26 Dec 2026, inbox round 212, draft 1). The ministry page's Budget debates tab is a table of the year, the debates and their dates, because a year can hold many debates and a reader looks for one by year (`TableMinistryBudgetHeads`, their ruling of the same day, inbox round 210, draft 1). A list in columns with no dividers, as the attendance columns on a sitting page (round 73) and the Ministries index columns (round 4), is for names a reader scans. Outside `/design` there are three exceptions on a timeline rail with no dividers: the events on an Act page (Royce's ruling of 13 Nov 2026), the changes on `/about/changes` (Royce's ruling of 2 Dec 2026, on the Act page's dated rail with a tab for each tier since his ruling of 25 Dec 2026, `docs/adr/0018-whats-new-shows-major-changes-first.md`), and the Timeline and Who spoke popovers in the report header (`ListTimelineReadings`, Royce's round 82 pick), which use the Act page's rail at menu size. Royce's ruling of 3 Dec 2026 (round 86). On a phone the Act page's reading rows keep the desktop's two columns, with the date beside its readings, so each sitting reads as one row. The Bill link sits at the end of the First reading row, the search link sits beside Source, and the tabs scroll sideways (`RowActGroup`, `FormFilterActEvents`). Royce's picks of 20 Dec 2026 (inbox round 177, draft 4, and inbox round 178, suggestion 4). They change only the phone layout, and each entry still gives its title and then its reading rows, as the 13 Nov 2026 ruling kept. A sitting page lists its reports as bulleted title lines with no dividers, under a muted heading for each run of one report type in the order the record prints them, such as "Bill (12)" (`ListSittingReports`). The bullets copy the gap lists Coverage carried until 20 Dec 2026, the same bullets as How Parliament works (`BULLET_LIST_CLASS_NAME`), so a title that wraps hangs under its own first line and reads as one report. The headings copy the Ministries index's counted headings. A sitting of one type gets no heading. Royce's picks of 5 Dec 2026 (round 109, draft 5, then the bullets in chat). The person page's All reports and Questions asked tabs and the ministry page's Questions list copy it under a serif date heading for each sitting, newest first, each list continuing on scroll (`ListPersonReports`, `ListMinistryReports`, `ListReportsBySitting`). Royce's pick of 14 Dec 2026 (inbox round 166, draft 1, with infinite scroll in chat). The Bills tab copies the same bulleted title lines under its Parliament headings, with each Bill's dates in muted text after its title, because a Bill runs over several sittings and so has no one sitting to sit under (`ListPersonBills`). It shows no Budget debate badge and no paragraph count. Royce's ruling of 14 Dec 2026, in chat. Search's Report matches tab copies them too when only filters are set (`ListReportTextMatches`), with the sitting headings and type runs. When words are typed it takes the Paragraph matches row, in every sort and with no date headings: title, meta line, then one quote with its speaker, and no quote where only the title holds the words. Royce's pick of 24 Dec 2026 (inbox, draft 1). A Bill report takes the label the Act page gives it, such as "Second reading continued, Third reading", in the same muted text, in both Search lists and in the sitting-heading view too (`reading_label`, `get_bill_reading_label`). A Bill introduction and every other type take none. Royce's ruling of 23 Dec 2026, in chat, to build the recommended draft 1 (beside the tag) without a mockup round. An "Answered in" or Corrects line sits under its title. Both Search lists use the divided rows when words are typed, because each row quotes what was said. Royce's ruling of 14 Dec 2026, in chat: a list with one line per report takes the title lines, and a list that shows what was said in each report keeps the rows. An Act off the statute book uses the same rows. Where we hold no In force date for a law, its last reading's date and name stand in that place, never "In force", and the title is the Bill's (`RowBillGroup`). Royce's ruling of 21 Dec 2026. A Bill that lapsed takes the same row, with Lapsed after its title. Royce's ruling of 22 Dec 2026.
- **A report row is a title line over a meta line.** In a list of reports the title link sits on its own line, and the date, type, count and any badge sit under it in one muted wrapping line: `flex flex-col gap-1` on the `<li>` and `text-muted-foreground flex flex-wrap items-center gap-x-3 gap-y-1 text-sm` on the meta line. The Divisions list had this shape until 26 Dec 2026, when it became a table (`TableDivisions`). The person page's Bills tab had this shape until 14 Dec 2026. `ListPersonReports` took this shape on 3 Dec 2026 (Royce's pick, round 86, draft 1) and left it on 14 Dec 2026 for the sitting page's title lines (round 166, draft 1). `ListSittingReports` took it too, until the sitting page's title lines replaced it on 5 Dec 2026 (round 109, draft 5). People rows and search results stack already. The Terms list on `/about/coverage` copies it too: each term over its definition in `text-muted-foreground text-sm`, one ruled row per pair (`TERM_ROW_CLASS_NAME`, Royce's pick of 3 Dec 2026, round 93, draft 4).
- **A link's weight and visited colour follow what it opens.** Links to documents (reports and sittings) are medium weight and turn lilac once opened, because the reader has read them (`VISITED_EMPHASISED_LINK_CLASS_NAME`, as in `RowSitting`). The title lines on a sitting page are regular weight (`VISITED_LINK_CLASS_NAME`), as the report titles on Search are when only filters are set (`ListReportTextMatches`), from Royce's pick of 5 Dec 2026 (round 109, draft 5), and so are the report lists on person and ministry pages, which copy them. Links to entities (people and Acts) are semibold and never turn lilac (`ENTITY_LINK_CLASS_NAME`, as in `ListActs`). Ministry links are underlined, as Royce ruled for the Ministries pages. A link inside a sentence is underlined whatever it opens (`UNDERLINED_LINK_CLASS_NAME`, locked in round 28). So is a link that sits in a line of grey text: the constituency link on the people index and the single `^` back link of a footnote (`LinkFootnoteBack`), which the link-in-text-block check failed while only hover underlined them (round 151, draft 1, 9 Dec 2026). The small italic letters of an a and b footnote are already set apart by size and style and keep `LINK_CLASS_NAME`. Royce's ruling of 2 Dec 2026 (round 85).
- **Tabs are underlined.** Every tab list is `TabsList variant="line"`, copying the search page's tabs (`routes/search.tsx`). Royce's pick of 2 Dec 2026 (round 85). Steps that differ by product, such as the three assistants on `/about/ai-assistants`, take one closed fold each, copying the Ministries index's "No longer printed" fold, because tabs of different heights moved everything under them each time a reader switched. Royce's pick of 15 Dec 2026 (inbox round 167, draft 3).
- **A report without text carries an outlined badge.** In any list of reports, a report whose text the archive lacks shows `<Badge variant="outline">` with `TEXT_NOT_IN_ARCHIVE_LABEL` beside its type, copying `ListSittingReports`. Royce's pick of 2 Dec 2026 (round 85, draft 2).
- **A report with a recorded vote carries a gold badge.** In any list of reports, a report with one or more divisions shows `BadgeDivision` at the end of its meta line: `<Badge variant="warning">` reading Recorded vote, or the count and "recorded votes" when there are two or more. It takes the gold the design page shows under Badge, all variants. It counts every division of the report, including one whose names don't add up to its count and so has no panel. Royce's pick of 3 Dec 2026 (round 94, draft 4). A tap on the badge opens `DIVISION_DEFINITION`, the Terms entry, through `PopoverDivision`, which copies `PopoverReportType` (Royce's ruling of 3 Dec 2026). The head of a report shows the same badge beside its type, and its panel holds a link to each of the report's votes above the definition (`PopoverReportVotes`, Royce's ruling of 25 Dec 2026). A report on Search takes it at the end of its meta line too (`RowReportWithSpeeches`).
- **Numbers line up.** Numeric table columns follow [Numeric Columns](#numeric-columns), and counts in prose use `NUMBER_LOCALE`.
- **Check the rendered page.** Open every changed route at 375 px, 1024 px and 1280 px before calling it done. The page has no horizontal scroll, and nav links and buttons don't wrap onto a second line.
- **Every state is designed.** Loading, empty, error and not-found follow [Page Loading States](#page-loading-states), [Error Notices](#error-notices) and the table [Empty State](#empty-state). Test them with real content, such as a long all-caps report title, a person with one speech and a Parliament with no reports.
- **What repeats is needed every time.** The header, the footer, a line at the end of every page, and anything printed on every record carry only what every reader needs on every visit. Help a returning reader learns after one visit, contact details and credits go behind a tap or onto one page. Before: the contact address in the footer of every page, and a type's definition under the badge on every report. After: the address on `/about/coverage` only, and the definition one tap away on the badge.
- **Long lists continue on scroll.** A list that runs past one page loads the next page as the reader nears its end, through `useInfiniteQuery` and `PaginationInfiniteScroll`, never with Previous and Next. The router restores the scroll position on Back.
- **Preference:** one thing per screen is the focal point, and everything around it stays quiet. Spend emphasis (size, weight, the `primary` colour) on that one thing.
- **Preference:** density matches the task. Record lists and tables are compact. Reading pages give the transcript room.
- **Explanatory pages keep their own headings.** About and its pages put a rule under each section heading (`SECTION_HEADING_ROW_CLASS_NAME`) and set third-level headings in sans-serif semibold (`SUBHEADING_CLASS_NAME` in `about.coverage.index.tsx`), the Terms style Royce picked in round 27. Record pages keep serif third-level headings (`ListPersonBillsByParliament`) and no rule under their section headings, except the Notes section, which takes the footnote standard's rule (`ListPartyNotes`), and the People index's letter headings, which copy it (`ListPersons`, round 89). Round 27's reason, that the rule stops a bold subheading outranking its section, applies only where bold subheadings sit under a section, and density already sets reading pages apart from record pages. Royce kept the two styles on 2 Dec 2026 (round 85), so don't propose merging them.
- **Copy an existing design.** A new component copies the markup and classes of a component already on the site, and the plan or commit names the one it copies. When nothing on the site fits, the design goes to Royce as a taste proposal before it is built. A stated reason is not enough to invent a style (Royce's ruling of 2 Dec 2026, after the Ministries notes were built in a style of their own instead of the people page's). Avoiding the AI tells listed here and reaching for a different default creates a new AI tell.

### Visibility against noise

Royce's ruling of 7 Dec 2026: "We give users only information that they will find useful by default; everything else should take a backseat."

Every control and every piece of information is either on the page, one tap from a visible mark, or an accelerator. Decide which by asking what a newcomer loses if they never find it. A newcomer learns the site from the UI alone (Royce's ruling of 17 Nov 2026), so the mark or word that promises a hidden thing has to be on the page. Royce's ruling of 6 Dec 2026 set the middle ground this rule generalises: the copy buttons show on hover on desktop and behind one ⋮ on a phone.

- **The record is always on the page.** Text, names, dates, counts and every printed value show on every device, never behind hover, a tap, a fold or a tooltip. Four forms are allowed. A list of names may fold under a row that shows the list's name and count, and opens for find-in-page and print (`RowPanel`, `hidden="until-found"`, Royce's pick of 5 Dec 2026). A secondary list on an index may fold under a summary that names it with its count (`<details>`, "No longer printed" on the Ministries index). Tabs may split one set of records into worded views, each with its count where the counts differ (`TabsList variant="line"`, round 85). A chart bar carries its printed title, seat and dates in a tooltip that opens on tap, focus and hover, with the same lines in its `aria-label` (`ChartRecordBar`, ADR 0006). Reference apparatus most readers skip, such as column numbers, may sit behind a reader setting that is off by default. One list is an exception: on a phone the People index gives each seat with the years it was held and leaves out the party, which stands in only for a term with no seat, and leaves out the Notes that explain those parties (`ListPersons`, Royce's pick of 20 Dec 2026, inbox round 177, draft 2). Wider screens keep every value, and each person's page keeps the party.
- **A reading or definition is one tap from a visible mark.** Our note on a printed value and a term's definition each sit behind a mark the reader can see: a dotted underline, a badge, a superscript i, a coloured square. The mark opens on tap, on keyboard focus and, where the device can hover, on hover. Nothing vital opens on hover alone. A term opens `PopoverDefinition`. A note beside a printed value keeps its tooltip (`TooltipColumnNote`, `TooltipRowDefinition`, Royce's pick of 2 Dec 2026, round 85). Two hover-only layers are allowed because a tap on the same mark reaches the same facts another way: the person hover card, whose trigger is the link to the person's page, and the name tooltips on attendance and vote squares, whose tap opens the row's names. Three terms keep a tooltip: the Absent label in `ChartAttendance`, the Paired label in `ChartDivisionVotes` and the Ex officio Members label in `ChartSeats`, because each sits inside its row's button and a popover's button cannot nest there. Royce's rulings of 5 and 25 Dec 2026.
- **An action on the record is quiet.** Copy link, copy citation, embed, report an error and the like are not what the reader came for. On a record page the page-level action is visible once, as an icon beside the title (`ButtonCopyLink` through `PageHeader`'s `titleAction`), and a reader learns the icon there. The nine guide and index pages show it too: Coverage, Policies, How Parliament works, AI assistants, Support, the People index, the Sittings index, Divisions and the Ministries index. Search takes none, because its title icon would copy a query. Royce's ruling of 7 Dec 2026. The same action repeated on every item is quiet. The paragraph bar shows on hover or keyboard focus from 512 px of viewport up, and only when the main pointer is fine. Every other screen, a tablet or a phone held sideways included, gets the ⋮, one visible mark per item with worded rows (`PopoverSpeechActions`). The two tests are exact complements, so no screen gets both or neither. Royce's ruling of 7 Dec 2026. A heading's Copy link shows on hover or focus where the main pointer is fine and is absent on touch. A heading link's substitute is the page link. A paragraph link has no substitute, so the ⋮ is required. Royce's ruling of 6 Dec 2026.
- **Secondary controls sit behind one worded control.** Filters, the phone menu and hints open from a visible control that names what it holds ("Filters, 2 active", "Menu", "Search tips"), with a count where one applies, never from an unlabelled icon or a hover. Main navigation is visible on desktop. On a phone it may fold behind ☰ while it has more than four entries.
- **An icon-only control has an `aria-label`, and a tooltip is optional.** On desktop an icon-only button may carry a tooltip of two or three words that names the action, in the look of the ones the site has. Royce allowed it on 25 Dec 2026, "but it must be tasteful", in place of the reject of 2 Dec 2026 (round 85). On touch an icon's action is named in words where it is reached, as the ⋮ menu's rows are. Icons the web has fixed (☰ menu, ⋮ more, × close, ↑ beside "Top", the i or ? of a hint, a chevron on a fold) carry their `aria-label` and nothing more.
- **One mark, one promise, everywhere.** The same underline, icon, badge or colour means the same thing and opens the same way on every page. A dotted underline opens an explanation on tap, with the one exception above, and on `/divisions` a vote's short name carries it and opens how each member voted in a side panel (`SheetDivisionVotes`, Royce's pick of 26 Dec 2026, round 206). The link icon always copies a link. A badge with no underline is only a label.
- **A device switch keeps the function.** What a phone hides it replaces: the trail with a back link, inline filters with a Filters sheet, four icons with one ⋮, a year column with a year select. Content shows on every device. The exceptions are a repeat of content already on the page in another form, such as the About translations (Royce's ruling of 2 Dec 2026), and the People index line on a phone, as the first rule in this list says.
- **Print carries the record and its address, never a control.** Folded panel rows open in print. A `<details>` fold stays closed, so a printed Ministries index leaves out its "No longer printed" list and a printed Coverage page on a phone leaves out Report types. Royce's ruling of 7 Dec 2026: "It is unlikely that your everyman user is interested in no longer printed offices". A skeleton draws the shape of the record and no control. A control arrives with its data, in the spot the skeleton left for it.

Review test for a new element: what does a newcomer lose if they never find it? The record goes on the page. A reading goes one tap behind a visible mark. An action goes quiet, with its page-level icon visible once. Then check that nothing vital opens on hover alone, that every hidden thing has a mark or word on every device, that it prints as the print clause says, and that the same mark behaves the same way everywhere else on the site.

### Footnotes

A footnote follows Wikipedia's form, Royce's pick of 2 Dec 2026 (inbox round 85, draft 3), as the people pages (`components/people/ListPartyNotes.tsx`), the Ministries index (`components/ministries/ListMinistryNotes.tsx`) and How Parliament works do.

- The marker is a `<sup className="ml-1 text-xs">` around a link to the note's id, with `LINK_CLASS_NAME`, an `aria-label` that names the note, and an id from `getFootnoteRefId` that the note links back to.
- The notes sit in a `<section>` labelled by a `HeadingSection` named Notes (`NOTES_HEADING`), whose row is classed `border-separator border-b pb-1` and whose heading takes the size of the page's own section headings: `font-serif text-xl lg:text-2xl` on person pages, the people index, search and How Parliament works, and `font-serif text-lg lg:text-xl` on the Ministries index. The section is `space-y-4` around `<ol className="text-muted-foreground max-w-prose list-decimal space-y-3 pl-5 text-sm">`.
- Each note is an `<li>` with its id, holding one `<p>` and no title. It opens with `LinkFootnoteBack`, a `^` that links back to the marker. Where two markers point at one note, as the header and the record chart do on a person page, the `^` is plain and a small italic a and b link to each marker.
- Each fact sits in `<span className="text-foreground">`, any muted words follow it, and its source follows in brackets. Facts in a row that share a source show it once, after the last of them (`groupFootnoteFactsBySource`).
- The source is one link: `Hansard` to the report page when the source is a report on this site, otherwise the host without `www.` (`formatSourceUrlHost`) through `LinkExternal`. The source's title is not printed. One note has two sources, both in the one bracket: the name note on Fong Sip Chee's page (`ListHandAliasNote`), because the link was made by hand and those two pages are its only evidence. It is also the one exception to the host: when one note cites two pages on the same host, the link text is each page's title (`Fong Sip Chee; 3rd Legislative Assembly of Singapore`), because two links reading `en.wikipedia.org` would be told apart only by their address. Royce's ruling of 3 Dec 2026.
- A note with no source is the `^` and its paragraph, as on How Parliament works.

### House choices where sources disagree

These choices stay on purpose, even though one or more sources call them AI tells. Don't flag them in review.

- **Inter for UI text.** Hallmark, anti-ai-slop and Impeccable list Inter as the most overused AI font. SGDS v3 sets `--sgds-font-family-brand` to Inter, and Royce kept it after the 14 Oct 2026 review, which compared it with Source Sans 3 (`docs/sgds-tokens.md`). It is paired with Source Serif 4, so it is not the only face.
- **Serif headings and speech text.** Source Serif 4, for a reading product. Since 17 Oct 2026 the background is the chamber's floor-carpet cream (#f8f2dc, chroma 0.03), so the site has two of the three marks of frontend-design's cream, serif and terracotta cluster. Links and buttons are the mahogany panelling, a dark red-brown rather than the orange of terracotta, so the site stays out of that cluster (ADR 0005).
- **Lucide icons.** Hallmark calls Lucide a SaaS default. Here Lucide marks functions only (search, copy, theme, retry) and the notice anatomy in [Error Notices](#error-notices), never decoration.
- **shadcn primitives.** anti-ai-slop and Hallmark name the untouched shadcn card as an AI tell. The primitives here carry the overrides in `docs/sgds-tokens.md`, and new overrides are recorded there.
- **Lilac opened links.** Purple is the most cited AI colour. `--visited` is the browser's own convention for an opened link, in a lilac sampled from the national flower (`docs/palette.md`), not a purple brand accent or a gradient.
- **Monospace in the search help.** It sets the exact characters a reader types, such as the quotes in `"carbon tax"`, which is functional.
- **Monospace for other text the reader types or pastes.** The same reason covers the embed code in `DialogEmbedCode`, the User-Agent example on Policies, the connection address and example prompts on AI assistants, and the search syntax in a site change (`TextSiteChange`).
- **All-caps report titles.** They come from the Official Report source data.

### Review checklist

Run on every diff that touches `app/src`:

- `git diff -U0 -- app/src ':!app/src/components/ui' | rg '^\+' | rg -n 'bg-gradient|bg-linear|bg-radial|bg-clip-text|backdrop-blur|transition-all|hover:scale|rounded-(full|xl|2xl|3xl)|shadow-|uppercase.*tracking|tracking.*uppercase|href="#"'` returns nothing, or each hit is justified by a rule above (an avatar's `rounded-full`, a floating layer's shadow).
- `git diff -U0 -- app/src | rg '^\+' | rg -n '[\x{1F300}-\x{1FAFF}\x{2600}-\x{27BF}]'` returns nothing.
- No list of records is wrapped in `Card`, and no grid holds equal cards.
- Each changed route was opened at 375 px, 1024 px and 1280 px, with no horizontal scroll and no wrapped nav or button text.
- A change that alters type, colour, spacing, layout, radius, shadow, icons or component choice beyond a rule above is a taste proposal with a before and after for Royce.
- Every new component names the existing component it copies. One with nothing to copy went to Royce before it was built.

## Tables

### File Structure

Every table lives in its own folder and is split into exactly five files, each with a single responsibility:

```
tableSittingSpeeches/
├── TableIndexSittingSpeeches.tsx      # State owner + orchestrator
├── TableSittingSpeeches.tsx           # Table renderer (receives table instance)
├── TableFiltersSittingSpeeches.tsx    # Filter controls
├── TablePaginationSittingSpeeches.tsx # Thin wrapper around shared pagination
└── useTableColumnsSittingSpeeches.tsx # Column definitions
```

**`TableIndex`** owns all TanStack state (`columnFilters`, `sorting`, `pagination`), calls `useTable`, and composes the other three components. Nothing else touches state.

**`TableFilters`** receives `columnFilters`, `setColumnFilters`, and `defaultFilters` as props. It defines `getFilterValue` and `setFilterValue` helpers internally. It never owns state.

**`Table`** (the main renderer) receives only the `table` instance as a prop and renders the `<Table>` shell. It handles the empty state and nothing else. The empty-state message says what is empty, for example "No reports match the search."

**`TablePagination`** is a thin wrapper that forwards its props to the shared pagination component built on `@/components/ui/pagination`. Never re-implement pagination logic. Always delegate to the shared component. Only the `/design` specimen (`components/design/tableSittingSpeeches/`) pages a table. A live table never pages with Previous and Next, and one that runs past a page loads more on scroll, as [Rules for this codebase](#rules-for-this-codebase) says.

### State Initialisation

`defaultFilters` must be defined as a named variable in `TableIndex` and passed to both `useState` and `TableFilters` — this is how the reset button knows what "cleared" looks like:

```typescript
const defaultFilters: ColumnFiltersState = []
const [columnFilters, setColumnFilters] =
  useState<ColumnFiltersState>(defaultFilters)
```

In the `/design` specimen, pagination initialises at page 0, size 10:

```typescript
const [pagination, setPagination] = useState<PaginationState>({
  pageIndex: 0,
  pageSize: 10,
})
```

### Layout

`TableIndex` always wraps its children in `flex w-full flex-col gap-6`. The table itself sits inside a centering wrapper:

```tsx
<div className="flex w-full flex-col gap-6">
  <TableFilters... />
  <div className="flex w-full flex-col items-center justify-center">
    <Table... />
  </div>
  <TablePagination... />
</div>
```

### Empty State

The empty row uses these exact classes — `border-none` removes the bottom divider that would otherwise float in an empty table:

```tsx
<TableRow className="bg-background text-foreground hover:bg-background border-none">
  <TableCell
    colSpan={table.getAllColumns().length}
    className="border-none py-[15px] text-center"
  >
    No reports match the search.
  </TableCell>
</TableRow>
```

The message says what is empty. Never ship the shadcn template default `No Results.`

### Numeric Columns

A column of counts, shares or other figures is right-aligned with `tabular-nums` on every cell, and its head is right-aligned to match, so digits line up by place value. A year or date column stays left-aligned and still takes `tabular-nums`. Format counts with `toLocaleString(NUMBER_LOCALE)`, as described in [Copy](#copy).

```tsx
// Good
<TableHead scope="col" className="text-right">Speeches</TableHead>
<TableCell className="text-right tabular-nums">
  {count.speech_count.toLocaleString(NUMBER_LOCALE)}
</TableCell>

// Bad: proportional figures, left-aligned, no separators, so "1366" and "914" don't line up
<TableCell>{count.speech_count}</TableCell>
```

### Row Classes

Data rows always use this class string:

```tsx
<TableRow
  key={row.id}
  className={cn(
    'h-12 border-b border-separator bg-background py-4 last:border-b-0',
    row.getIsSelected() && 'bg-muted'
  )}
>
```

---

**Always define `getRowId` explicitly.** TanStack Table defaults to array index as row ID, which breaks selection state when rows reorder or the dataset changes.

```typescript
// Good
const table = useTable({
  features,
  columns,
  data,
  getRowId: (row) => row.id.toString(),
  // ...
})
```

**Register features once, at module scope.** TanStack Table v9 exposes an API only when its feature is passed to `tableFeatures()`, and each client row model is a slot in the same call. Define `features` outside the component so it stays stable between renders:

```typescript
const features = tableFeatures({
  columnFilteringFeature,
  rowSortingFeature,
  rowPaginationFeature,
  filteredRowModel: createFilteredRowModel(),
  sortedRowModel: createSortedRowModel(),
  paginatedRowModel: createPaginatedRowModel(),
  filterFns: { includesString: filterFn_includesString },
  sortFns: { alphanumeric: sortFn_alphanumeric },
})

const table = useTable({
  features,
  columns,
  data,
  getRowId: (row) => row.id.toString(),
  state: { columnFilters, sorting, pagination },
  onColumnFiltersChange: setColumnFilters,
  onSortingChange: setSorting,
  onPaginationChange: setPagination,
})
```

Render cells with `flexRender` (or `<table.FlexRender cell={cell} />`). Row selection (`row.getIsSelected()`) needs `rowSelectionFeature` in the same call.

**Column definitions** are exported as `export const columns` when cells are self-contained, or `export function createColumns(...)` when cells need to close over external values such as IDs passed to actions inside cells. Use the simpler constant form by default; only reach for the function form when a cell references something from outside the column definition itself.

```typescript
// Static columns — no external data needed in cells
const columnHelper = createColumnHelper<typeof features, SittingSpeech>()

export const columns = columnHelper.columns([
  columnHelper.accessor('speaker', { ... }),
  columnHelper.accessor('sitting_date', { ... }),
])

// Parameterised columns — cell references sittingId from outside
export function createColumns(sittingId: number) {
  return columnHelper.columns([
    columnHelper.accessor('speaker', { ... }),
    columnHelper.display({
      id: 'actions',
      cell: ({ row }) => (
        <DialogDeleteSavedSearch sitting_id={sittingId} search_id={row.original.search_id} />
      ),
    }),
  ])
}
```

### Long-Text Columns

Columns containing long text — speech transcripts, report titles, free-text fields — must truncate and pair with a tooltip that reveals the full value on hover. Use `delayDuration={500}` and always pass `asChild` to `TooltipTrigger`.

```tsx
cell: (title) => (
  <Tooltip delayDuration={500}>
    <TooltipTrigger asChild>
      <p className="truncate px-4">{title.getValue()}</p>
    </TooltipTrigger>
    <TooltipContent
      side="bottom"
      className="max-w-80 rounded-md bg-muted p-2 text-foreground"
    >
      <p className="p-1 px-2 text-start">{title.getValue()}</p>
    </TooltipContent>
  </Tooltip>
),
```

Plain `truncate` without a tooltip is not sufficient — the truncated content becomes inaccessible.

## Enums and Constants

Never use magic strings or numbers directly in code — promote them to a named constant or enum. The character limit and timeout cases are covered in their own sections; this rule applies everywhere else.

```typescript
// Good
<Select defaultValue={SortOrder.NEWEST}>

// Bad — magic string
<Select defaultValue="newest">
```

### Folder Placement

Place enums and constants in the folder that matches their scope:

- **Used by one feature** → `constants/{feature}/enums.ts` or `constants/{feature}/constants.ts`
- **Used across multiple features** → `constants/enums.ts` or `constants/constants.ts`

If a value starts in the root and later becomes feature-specific (or vice versa), move it. The root files are not a catch-all — they should only contain genuinely shared values.

### `enums.ts` vs `constants.ts`

| File           | Contains                                                                           |
| -------------- | ---------------------------------------------------------------------------------- |
| `enums.ts`     | TypeScript `enum` declarations                                                     |
| `constants.ts` | Everything else — option arrays, string maps, config values, plain named constants |

Enum values and their paired dropdown option arrays always live in separate files:

```typescript
// constants/sittings/enums.ts
export enum SortOrder {
  NEWEST = 'newest',
  OLDEST = 'oldest',
  RELEVANCE = 'relevance',
}

// constants/sittings/constants.ts
export const SORT_ORDER_DROPDOWN_OPTIONS = [
  { value: SortOrder.NEWEST, label: 'Newest' },
  { value: SortOrder.OLDEST, label: 'Oldest' },
  { value: SortOrder.RELEVANCE, label: 'Relevance' },
]
```

### Naming

All constants are `SCREAMING_SNAKE_CASE`. Enums are `PascalCase` with `SCREAMING_SNAKE_CASE` members.

Dropdown option arrays are `SCREAMING_SNAKE_CASE` and always include `_DROPDOWN_OPTIONS` as a suffix — e.g. `SORT_ORDER_DROPDOWN_OPTIONS`, `DATE_RANGE_FILTER_DROPDOWN_OPTIONS`. This makes them immediately distinguishable from plain lists or config arrays, and consistent with all other constants.

### No duplicate enums

Never define the same enum in two places with differing values. If two features need slightly different variants (e.g. one includes an `ALL` option for filtering), name them distinctly — `ReportType` for the core domain values, `ReportTypeFilterValue` for the filter variant that adds `ALL`.

---

## Types

### `interface` vs `type`

Use `interface` for object shapes you write by hand — domain models, API shapes, component props. Use `type` for anything computed or derived from another type.

```typescript
// Good — hand-written object shape
interface Speaker {
  id: number
  name: string
  party: string
}

// Good — derived from Zod schema
type FormValues = z.infer<typeof formSchema>

// Good — union
type Status = 'active' | 'inactive'

// Good — utility type
type SpeakerWithSpeeches = Speaker & { speeches: Speech[] }

// Bad — type used for a plain hand-written object shape
type Speaker = {
  id: number
  name: string
}
```

### Placement

Types follow the same scoping rule as enums and constants:

- **Used by one feature** → `src/types/{feature}/interfaces.ts`
- **Used across multiple features** → `src/types/interfaces.ts`

If a type starts shared and becomes feature-specific (or vice versa), move it. The root file is not a catch-all.

### Co-located Types

Some types always live with the code that defines or owns them, regardless of the above rule:

| Type                            | Lives in                                                        |
| ------------------------------- | --------------------------------------------------------------- |
| API request/response interfaces | Same file as the hook (`src/api/{feature}/{verb}{Resource}.ts`) |
| Zod-derived form value types    | Same file as the form component                                 |
| Hook-scoped types               | Same file as the hook (`src/hooks/`)                            |
| Component prop interfaces       | Same file as the component, when only used there                |

### File Naming

Always `interfaces.ts` — never `interface.ts` (singular).

---

## Timeout Constants

Long-running request timeouts are module-level named constants, never inline numbers. When the value is configurable, derive from the env var with a hard-coded fallback. Pass the timeout to the wrapper as an abort signal.

```typescript
// Good
const REQUEST_TIMEOUT_15_MINUTES = 15 * 60 * 1000
const REQUEST_TIMEOUT =
  Number(import.meta.env.VITE_SEARCH_QUERY_TIMEOUT) ||
  REQUEST_TIMEOUT_15_MINUTES

await apiGet<SearchResponse>('/endpoint', {
  signal: AbortSignal.timeout(REQUEST_TIMEOUT),
})

// Bad — magic number buried at the call site
await apiGet<SearchResponse>('/endpoint', {
  signal: AbortSignal.timeout(900000),
})
```

## SessionStorage Keys

SessionStorage keys must include the owning resource ID to prevent cross-resource state collisions. Use the pattern `${resourceId}{FeatureName}` with no separator.

```typescript
// Good
sessionStorage.getItem(`${sittingId}SpeechFilters`)

// Bad — key is global, collides across sittings
sessionStorage.getItem('SpeechFilters')
```

## Copy

Every user-facing string in `app/src` follows these rules: buttons, labels, toasts, notices, empty and error states, tooltips, `aria-label` values, `sr-only` text, page and section text, placeholders, meta titles, `/design`, and any API error message the app shows. Copy states a fact the reader needs, in the words the interface already uses. Each symptom below is a way copy fails; the sources are linked once per symptom.

Page and section prose also follows [`app/WRITING.md`](WRITING.md), the writing guide, which wins where the two differ.

### Symptoms

- **Leaking system internals** (also: developer voice, internal jargon). Words the reader never sees on screen: parse, re-parse, cache, payload, status codes. Fix: say what happened or what to do, or drop it. [NN/g heuristic 2](https://www.nngroup.com/articles/ten-usability-heuristics/).
  Before: `Link copied. Speech links are best-effort and may move after a re-parse.` After: `Link copied`.
- **Hedging** (also: caveat creep, disclaimer stuffing). "May", "might", "best-effort", "typically", "in some cases". Fix: state the fact or the exact condition; if you can't, the caveat belongs on `/about/coverage`. [Wikipedia, Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing).
  Before: `Links to individual speeches are best-effort, because a re-parse can renumber them.` (`NoticeDerivedText`) After: `A speech link can lead to a different speech after the archive is rebuilt.`
- **Over-explaining** (also: padding). A second sentence that adds a reason, history or mechanism nobody asked for. Fix: cut to the outcome; a confirmation is one short phrase. [Atlassian, success messages](https://atlassian.design/foundations/content/designing-messages/success-messages).
- **Asides and extra figures** (also: parenthetical clutter). A bracketed definition or qualifier, a second figure that qualifies the first, a label the sentence already carries, or a date or count the same view already shows. Fix: delete it. A definition goes in Terms on `/about/coverage`. A figure stays only where it is the point of that spot. A short date or a plain meaning of a few words may stay in brackets where it is quicker to read there (Royce, 25 Dec 2026).
  Before: `3,915 reports (3,915 with text)`; `3,915 reports (one item of business each, such as an oral answer) from 277 sittings (days the House met)`; `Source: Hansard, 12 September 1957`. After: `3,915 reports`; `3,915 reports from 277 sittings`; `Hansard`.
  Before: `Citation copied. The column number will be added once the archive has it.` (`ButtonCopyCitation`) After: `Citation copied`, with the column gap kept in the known gaps on `/about/coverage`.
- **Unrequested warning on a routine action, wrong surface** (also: toast overload). A caveat attached to a success, or lasting information in a toast that vanishes in seconds. Fix: confirm only; put the warning where the reader decides, or on `/about/coverage`. [NN/g, indicators, validations and notifications](https://www.nngroup.com/articles/indicators-validations-notifications/).
  Before: the two toasts above carry data gaps that `/about/coverage` already lists. After: both toasts confirm and nothing else.
- **Redundant confirmation and "successfully"** (also: success filler). "Successfully", "Success!", "Done", "You have copied the link to your clipboard". Fix: noun plus past participle that names the result. [Atlassian, success messages](https://atlassian.design/foundations/content/designing-messages/success-messages).
  Before (illustrative): `Citation was successfully copied to your clipboard!` After: `Citation copied`.
- **Puffery and AI vocabulary** (also: promotional language). "Seamless", "powerful", "robust", "crucial", "serves as", "delve". Fix: delete the adjective and name the capability. [Wikipedia, Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing).
  Before (illustrative): `Seamlessly browse the full parliamentary record.` After: `Browse every report and sitting.`
- **Apologising and "please"** (also: politeness padding, "Oops" voice). "Sorry", "oops", "unfortunately", "please", "kindly". Fix: say what failed and the next step. [GOV.UK error message](https://design-system.service.gov.uk/components/error-message/).
  Before: `There was an issue fetching the speeches. Please try again.` After: `Couldn't load the speeches` as the heading, with `Try again in a moment.` below it.
- **Passive or narrated system voice** (also: log-line voice). "Has been", "was processed", a missing actor. Fix: active voice, or a result phrase. A plain agentless failure ("Changes weren't saved") is fine. [GOV.UK A to Z](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/style-guides/a-to-z-style-guide/).
  Before (illustrative): `Your link has been generated and copied.` After: `Link copied`.
- **Restating the label** (also: echo copy). A tooltip, placeholder or `aria-label` that repeats the visible label, or adds "button" or "icon". Fix: delete it, or say what the label does not. [Microsoft, writing for all abilities](https://learn.microsoft.com/en-us/style-guide/accessibility/writing-all-abilities).
  Before (illustrative): `<Button aria-label="Search button">Search</Button>` After: `<Button>Search</Button>`.
- **Title case** (also: headline capitalisation). Two or more capitalised words in a label that is not a proper noun. Fix: sentence case. "Parliament" and "Legislative Assembly" are proper nouns in this app. [GOV.UK A to Z](https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/style-guides/a-to-z-style-guide/).
  Before (illustrative): `Copy Speech Link` After: `Copy speech link`.
- **Em dashes** (also: the em dash tell). U+2014 in a string where a full stop, comma or colon fits. Fix: split the sentence. [Wikipedia, Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing).
  Before (illustrative): `Couldn't load the speeches` and `try again` joined by U+2014. After: `Couldn't load the speeches. Try again.`
- **Generic action labels** (also: Submit, OK). A button that names no action, or a label that fits any product. Fix: a verb plus the object it acts on. [Anthropic, frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md).
  Before (illustrative): `<Button>Submit</Button>` on the search form. After: `<Button>Search</Button>`, or `Copy citation` where the object needs naming.
- **Guessing the cause** (also: blaming the reader). An error that names a cause the app can't know. Fix: say what failed and the next step, and name a cause only when the code knows it. [Impeccable](https://github.com/pbakaus/impeccable).
  Before: `The report did not load. Check your connection and try again.` on a 5xx, where the reader's connection worked (`main.tsx` retries 5xx and network failures alike). After: `Couldn't load the report` as the heading, with `Try again in a moment.` below it.
- **Invented figures and claims** (also: fabricated stats, made-up features). A count, date, update cadence or capability that the data doesn't back. Fix: every figure comes from the API or a constant traced to the data, and every claim describes something the app does. [DeSlop](https://github.com/nate-zz/DeSlop).
  Before: `toast.info('Hansard updates after each sitting')` when speech text stops at 8 April 2025. After: a true statement, or nothing.
- **Broken plurals and unformatted counts.** "1 speeches", or "11308" on one page and "1,068,620" on the next. Fix: `formatCount(count, singular, plural)` from `@/lib/utils`, which formats the count with `NUMBER_LOCALE` and chooses the singular for 1. [anti-ai-slop](https://github.com/Vinayak-Shukla-03/anti-ai-slop).
  Before: `{report.speech_count} speeches`. After: `{formatCount(report.speech_count, 'speech', 'speeches')}`.
- **Template and specimen residue** (also: placeholder content). A shadcn or generator default left in place, or `/design` specimen copy about a feature the app doesn't have. Fix: write the string for this app, and give specimens real Hansard content. [Hallmark](https://github.com/Nutlope/hallmark).
  Before: `No Results.` in a table, and a `/design` card about "saved searches". After: `No reports match the search.`, and a specimen card for "Debate on President's Address" with a `Copy citation` action.

### Rules for this codebase

- **Shorten facts, don't delete them.** A fact cut from any reader page (a toast, a notice, a summary line, a row) moves to `/about/coverage`, written out in `app/src/routes/about.coverage.index.tsx`. A limit or gap goes to the gap lists in `docs/checks-and-gaps.md`, which Coverage links under What's missing or could be wrong, because Coverage keeps only a short summary of the error rates and the gaps (Royce's pick of 20 Dec 2026, inbox round 177, draft 1, shortened on 27 Dec 2026). A definition goes to Terms. Each term is defined once, in Terms. How Parliament works is the exception, because explaining Parliament's own terms (Bill, Act, NCMP and the rest) is its job. Terms stays the glossary of the archive's words. The point of use links to the term's own entry in Terms, such as `/about/coverage#questions-asked`, or opens the definition on a tap. A plain meaning of a few words may follow it in brackets instead. Every term in Terms carries an id on its `dt`: the term in kebab case, or the `ReportType` value for a report type, and `api/middleware/page_text.py` prints the same ids. A dotted-underlined term always opens its definition in a popover on tap, through `PopoverDefinition`, never in a tooltip on hover, so one underline promises one behaviour on a phone, a mouse and a keyboard. Notes beside a printed value are not terms and keep their tooltip (`TooltipColumnNote`, `TooltipRowDefinition`). Royce's pick of 2 Dec 2026 (round 85). The one term with a tooltip is the Absent label inside a row button, which a popover's button cannot nest in (`TooltipRowDefinition` in `ChartAttendance`, Royce's ruling of 5 Dec 2026, kept on 7 Dec 2026). See [Visibility against noise](#visibility-against-noise).
- **A confirmation toast is two to four words with no trailing full stop**, such as "Link copied". Info and warning toasts appear only as `/design` samples of the variants. The one error a toast may carry is the failure of the action that would have shown the confirmation, such as "Couldn't copy the link". Every other error uses the inline [Error Display](#error-display) or an [Error Notice](#error-notices).
- **Use the canonical terms**: Person, Membership, Speaker label, Presiding officer, Report, Sitting, Paragraph. A Paragraph is one stored row of a report, and a speech is one or more paragraphs by one person. Never write "Speaker" for a Membership, and never shorten Presiding officer to "Speaker".
- **Use the plain word for a term of Parliament's that has one.** A division is a "recorded vote" in every title, label, badge and link, and Parliament's word appears once, in a quiet line. The rule and its limits are in [the writing guide](WRITING.md#terms).
- **Accessibility text stays accurate.** An `aria-label` contains the visible label text, ideally at the start ([WCAG 2.5.3, Label in name](https://www.w3.org/WAI/WCAG22/Understanding/label-in-name.html)). Shortening one must not lose what the control does. Icon-only controls are named for their function ("Close", not "X"). On desktop an icon-only button may carry a short tooltip, as [Visibility against noise](#visibility-against-noise) says. "(opens in a new tab)" stays in the accessible name of every link that opens a new tab, as visible text or in `sr-only` text.
- **No person's name in a placeholder or hint.** A placeholder or hint says what the control takes, never whom to look for. The site picks no person to put forward, and any pair of names reads as a choice of who stands for each side. Names reach the page from the record by a rule, such as the order people spoke. Royce's ruling of 7 Dec 2026, after the People name box suggested "e.g. Tharman, Pritam" (`FormFilterPersons`).
- **Sentence case everywhere**, including headings, buttons and page titles. No trailing period on headings, buttons or labels.
- **No em dashes in interface text.** Page prose may use one, rarely, as [the writing guide](WRITING.md#commas-and-punctuation) says. Use the real ellipsis character (…), only for an in-progress label such as "Retrying…". Never three dots.
- **House choices where sources disagree:**
  - Contractions are fine ("Couldn't load the speeches"): they match the existing copy and Microsoft's guide, though GOV.UK avoids them.
  - No first person ("we", "I", "our") in interface strings or on record pages: state the fact, since the app is a record, not a speaker. Explanatory pages are the exception, under [Voice](WRITING.md#voice) in the writing guide.
  - No "please" and no "sorry" in interface text: neither helps the reader fix anything. A request from one person to another may use them ([the writing guide](WRITING.md#commas-and-punctuation)).
  - No exclamation marks: a records site has no routine milestone to celebrate.
  - A full date takes the one format, d MMMM yyyy (12 September 1957), through `formatSittingDate`. Don't introduce a second one.

### Explanatory pages

Which pages are explanatory pages, and the rules that differ on them, are in [`app/WRITING.md`](WRITING.md#explanatory-pages).

### Review checklist

Run on every diff that touches a string:

- `git diff | rg -n '\x{2014}'` returns nothing in added interface strings. One in page prose is there because every other mark read worse.
- `git diff | rg -n '\.\.\.'` returns nothing in added strings (spread syntax is code, not copy).
- `git diff | rg -ni 'please|sorry|oops|unfortunately|successfully|best-effort|re-parse|seamless'` returns nothing in added strings. "Please" and "sorry" may appear only where one person asks another for something.
- Every confirmation toast is two to four words, with no "may", no second sentence and no trailing full stop. Every error is inline or a notice, except a failed copy.
- Each caveat cut from a toast or notice is still stated on `/about/coverage` or in `docs/checks-and-gaps.md`.
- Every bracket, every label ending in a colon and every count in an added string is the point of that spot. A definition longer than a few words links to Terms instead.
- Each `aria-label` starts with its visible label text, or names the function of an icon-only control.
- Headings, buttons and labels are in sentence case with no trailing period.
- Terms match the canonical list: no "speaker" for a Membership, no "division" where "recorded vote" fits, no "re-parse" or other pipeline word.
- `git diff | rg -n '>(Submit|OK|Click here)<|Check your connection|No Results'` returns nothing in added lines.
- Every added count is formatted with `NUMBER_LOCALE` and has a singular form for 1.
- Every added figure or claim traces to the API, a constant from the data, or something the app does.
- Read page and section prose aloud. Split a sentence that is hard to say in one breath, and join a run of short ones that sounds choppy (Royce, 25 Dec 2026).
