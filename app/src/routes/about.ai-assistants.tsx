import { ButtonCopyPrompt } from '@/components/aiAssistants/ButtonCopyPrompt'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import {
  NUMBERED_LIST_CLASS_NAME,
  POLICIES_PRIVACY_SECTION_ID,
} from '@/constants/about/constants'
import {
  AI_ASSISTANTS_LAST_REVISED,
  CLAUDE_DIRECTORY_URL,
  MCP_PATH,
} from '@/constants/aiAssistants/constants'
import {
  API_DOCS_URL,
  FOLD_CHEVRON_CLASS_NAME,
  FOLD_SUMMARY_CLASS_NAME,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { buildPagePermalink } from '@/lib/citation'
import { formatSittingDate } from '@/lib/format'
import { cn, copyTextWithToast } from '@/lib/utils'
import { createFileRoute, Link } from '@tanstack/react-router'
import { ChevronDown, Copy } from 'lucide-react'
import type { ReactNode } from 'react'

const PAGE_TITLE = 'AI assistants'

const UI_LABEL_CLASS_NAME = 'font-semibold'

const EXAMPLE_PROMPTS = [
  "Using Open Hansard, trace the Personal Data Protection Act 2012. Summarise the Second Reading debate on the Bill that introduced it, with links to the relevant paragraphs and Parliament's Official Report.",
  'Using Open Hansard, search for debates mentioning hawker rent. List the five newest paragraphs with their speakers, dates, and links.',
  'Using Open Hansard, list the parliamentary questions Gan Kim Yong asked, newest first, with a link to each.',
] as const

export const Route = createFileRoute('/about/ai-assistants')({
  component: function PageAiAssistants() {
    useDocumentTitle(PAGE_TITLE)
    const mcpAddress = buildPagePermalink(MCP_PATH)

    function copyMcpAddress() {
      void copyTextWithToast(
        mcpAddress,
        'Address copied',
        "Couldn't copy the address"
      )
    }

    function renderAssistantSteps(assistantName: string, steps: ReactNode) {
      return (
        <details className="group border-separator border-t pt-3">
          <summary className={cn(FOLD_SUMMARY_CLASS_NAME, 'w-fit text-sm')}>
            {assistantName}
            <ChevronDown
              aria-hidden="true"
              className={FOLD_CHEVRON_CLASS_NAME}
            />
          </summary>
          <div className="mt-4 space-y-3">{steps}</div>
        </details>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title={PAGE_TITLE}
          titleAction={<ButtonCopyLink path="/about/ai-assistants" />}
          breadcrumb={
            <Breadcrumb>
              <BreadcrumbList>
                <BreadcrumbItem>
                  <BreadcrumbLink asChild>
                    <Link to="/">Home</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbLink asChild>
                    <Link to="/about">About</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbPage>{PAGE_TITLE}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />

        <p className="max-w-prose">
          You can connect Open Hansard to an AI assistant such as Claude or
          ChatGPT. The assistant can then search debates in Singapore&apos;s
          Legislative Assembly and Parliament since 22 April 1955 and read the
          full text for you. Every result Open Hansard returns includes a link
          back to openhansard.sg.
        </p>

        <section aria-labelledby="address" className="space-y-4">
          <HeadingSection
            id="address"
            name="Connection address"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <div className="flex max-w-prose gap-2">
            <Input
              readOnly
              value={mcpAddress}
              aria-label="Connection address"
              className="font-mono"
            />
            <Button type="button" onClick={copyMcpAddress}>
              <Copy aria-hidden="true" />
              Copy address
            </Button>
          </div>
          <p className="max-w-prose">
            This connection is free and only reads public records. You do not
            need an account or password.
          </p>
        </section>

        <section aria-labelledby="connect" className="space-y-4">
          <HeadingSection
            id="connect"
            name="Connect an assistant"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Choose one of the three assistants below for the steps.
          </p>

          <div className="max-w-prose space-y-3">
            {renderAssistantSteps(
              'Claude',
              <>
                <ol className={NUMBERED_LIST_CLASS_NAME}>
                  <li>
                    Open{' '}
                    <LinkExternal href={CLAUDE_DIRECTORY_URL}>
                      Open Hansard in Claude&apos;s connector directory
                    </LinkExternal>
                    .
                  </li>
                  <li>
                    Choose{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      Connect to Claude
                    </strong>{' '}
                    or <strong className={UI_LABEL_CLASS_NAME}>Add</strong>,
                    whichever appears.
                  </li>
                  <li>
                    In a chat, open{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>+</strong> and turn
                    on{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      Open Hansard
                    </strong>{' '}
                    under{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>Connectors</strong>{' '}
                    or <strong className={UI_LABEL_CLASS_NAME}>Plugins</strong>.
                  </li>
                </ol>
                <p className="text-muted-foreground max-w-prose">
                  On a Team or Enterprise plan, choose{' '}
                  <strong className={UI_LABEL_CLASS_NAME}>Request</strong> if
                  shown to ask an organization Owner to add Open Hansard. If
                  Claude instead tells you to contact an Owner, do that first.
                </p>
              </>
            )}
            {renderAssistantSteps(
              'ChatGPT',
              <>
                <ol className={NUMBERED_LIST_CLASS_NAME}>
                  <li>
                    Open ChatGPT in a web browser. In the sidebar, choose{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>Plugins</strong>,
                    then <strong className={UI_LABEL_CLASS_NAME}>+</strong>,
                    then{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      Add custom MCP server
                    </strong>
                    .
                  </li>
                  <li>
                    Enter Open Hansard as the name. Under{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>Connection</strong>,
                    paste the address into{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>Server URL</strong>.
                    Under{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      Authentication
                    </strong>
                    , choose{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      No authentication
                    </strong>
                    .
                  </li>
                  <li>
                    Read the warning, tick{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      I understand and want to continue
                    </strong>
                    , and choose{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      Create as a plugin
                    </strong>
                    .
                  </li>
                  <li>
                    Open{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      Open Hansard
                    </strong>{' '}
                    in your plugin directory and install it.
                  </li>
                  <li>
                    Start a new{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>Work</strong> chat,
                    type <code>@</code>, and choose{' '}
                    <strong className={UI_LABEL_CLASS_NAME}>
                      Open Hansard
                    </strong>{' '}
                    before asking your question.
                  </li>
                </ol>
                <p className="text-muted-foreground max-w-prose">
                  OpenAI confirms this setup for ChatGPT Business, Enterprise,
                  and Edu. If you use ChatGPT through work or a university, ask
                  a workspace admin or owner to add Open Hansard. If an admin
                  has already added it, start at step 4.
                </p>
              </>
            )}
            {renderAssistantSteps(
              'Harvey',
              <>
                <p className="max-w-prose">
                  Harvey, a legal AI platform, lets firms connect outside
                  sources through its{' '}
                  <strong className={UI_LABEL_CLASS_NAME}>
                    Bring-Your-Own-MCP
                  </strong>{' '}
                  setting.
                </p>
                <ol className={NUMBERED_LIST_CLASS_NAME}>
                  <li>
                    Ask your workspace admin to add the address and turn Open
                    Hansard on for the workspace.
                  </li>
                  <li>Turn Open Hansard on in your own Harvey account.</li>
                </ol>
                <p className="text-muted-foreground max-w-prose">
                  Harvey advises firms to run a security review before turning
                  on an outside connection.
                </p>
              </>
            )}
          </div>

          <p className="max-w-prose">
            Open Hansard sees only what your assistant asks it and does not log
            those requests. The rest of your conversation stays between you and
            your assistant. See{' '}
            <Link
              to="/about/policies"
              hash={POLICIES_PRIVACY_SECTION_ID}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              Policies
            </Link>{' '}
            for privacy details.
          </p>

          <p className="text-muted-foreground max-w-prose">
            Coding tools such as Claude Code and Cursor can connect to the same
            address using the Model Context Protocol (MCP). For direct
            programmatic access, see the{' '}
            <LinkExternal href={API_DOCS_URL}>API</LinkExternal>.
          </p>
        </section>

        <section aria-labelledby="what-it-does" className="space-y-4">
          <HeadingSection
            id="what-it-does"
            name="What the assistant can look up"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Once connected, the assistant can do four things with the archive.
          </p>
          <ul className="max-w-prose space-y-2">
            <li>
              <strong className={UI_LABEL_CLASS_NAME}>Search debates:</strong>{' '}
              find matching paragraphs, full reports, or report titles by topic,
              exact wording, date, or speaker.
            </li>
            <li>
              <strong className={UI_LABEL_CLASS_NAME}>Read reports:</strong>{' '}
              open the printed text of a debate, question and answer,
              ministerial statement, or Bill reading, with who spoke and a link
              to Parliament&apos;s Official Report.
            </li>
            <li>
              <strong className={UI_LABEL_CLASS_NAME}>Trace an Act:</strong>{' '}
              follow the Bills that created or amended a Singapore Act through
              their debates in Parliament, with links to any Select Committee
              reports.
            </li>
            <li>
              <strong className={UI_LABEL_CLASS_NAME}>
                Check a member&apos;s record:
              </strong>{' '}
              find a member&apos;s terms in the Legislative Assembly and
              Parliament, the reports they spoke in, and the parliamentary
              questions they asked.
            </li>
          </ul>
          <p className="max-w-prose">
            Open Hansard is not an official Parliament site. Before you cite a
            debate, check Parliament&apos;s Official Report.
          </p>
          <p className="max-w-prose">
            Open Hansard does not compare political parties, rank members, or
            judge how a member&apos;s views changed.
          </p>
        </section>

        <section aria-labelledby="prompts" className="space-y-4">
          <HeadingSection
            id="prompts"
            name="Example prompts"
            className={SECTION_HEADING_ROW_CLASS_NAME}
            headingClassName={SECTION_HEADING_CLASS_NAME}
          />
          <p className="max-w-prose">
            Paste any of these three prompts into your assistant once it is
            connected.
          </p>
          <ul className="max-w-prose space-y-3">
            {EXAMPLE_PROMPTS.map((prompt, index) => (
              <li
                key={prompt}
                className="bg-muted border-separator relative rounded-lg border"
              >
                <pre className="py-3 pr-12 pl-4 font-mono text-sm break-words whitespace-pre-wrap any-pointer-coarse:pr-16">
                  <code>{prompt}</code>
                </pre>
                <ButtonCopyPrompt
                  prompt={prompt}
                  label={`Copy prompt ${index + 1}`}
                />
              </li>
            ))}
          </ul>
        </section>

        <p className="text-muted-foreground border-separator border-t pt-4 text-sm">
          Last revised {formatSittingDate(AI_ASSISTANTS_LAST_REVISED)}.
        </p>
      </div>
    )
  },
})
