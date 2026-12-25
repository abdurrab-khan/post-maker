Design System & UI Architecture (design.md)

1. Product Vision & Design Philosophy

Product Overview

Post Maker is a developer-first web application that turns GitHub commits, pull requests, and code pushes into authentic "Learn in Public" social media posts (LinkedIn, X/Twitter, etc.). Developers push code as they normally do, and the platform analyzes the diff to draft engaging, technical, and human-sounding posts—eliminating the friction and imposter syndrome of writing from scratch.

Design Aesthetic: "The IDE for Learning in Public"

Inspired directly by the Zed Editor, the interface rejects bloated SaaS marketing tropes (giant hero cards, excessive whitespace, heavy drop shadows, neon gradients) in favor of a high-density, razor-sharp, keyboard-first developer workspace.

Flat & Border-Driven: Depth is communicated through subtle surface elevation and crisp 1px hairline borders—never heavy box shadows.

Monospace-Forward: UI chrome, navigation, metadata, and settings lean heavily on crisp monospace typography to feel native to a developer's daily environment.

Calm OLED Dark Mode: Deep obsidian backgrounds keep focus entirely on the user's code diffs and generated post drafts, using color strictly for semantic signals (Git status, active toggles, platform badges).

2. Color Palette & Tailwind / Shadcn Tokens

Configure these tokens in globals.css to override default Shadcn UI variables and match the exact Zed dark theme from the reference UI.

Surface & Border Hierarchy

Token

Hex

Tailwind / CSS Usage

Purpose

Canvas (Void)

#09090B

bg-[#09090b] / --background

Main editor/workspace background

Pane / Sidebar

#0D0D10

bg-[#0d0d10] / --card

Left navbar, right inspector, top/bottom bars

Elevated Control

#18181B

bg-[#18181b] / --muted

Active nav item pill, search inputs, hover states

Interactive Surface

#252830

bg-[#252830] / --secondary

Dropdown triggers (Relative ↕), secondary buttons

Hairline Border

#1E1E24

border-[#1e1e24] / --border

Pane dividers, section rules, subtle outlines

Active Border

#323642

border-[#323642] / --input

Focused inputs, outlined buttons (Edit in settings.json)

Typography & Accents

Token

Hex

Purpose

Primary Text

#E4E4E7

Headings, active labels, post draft content

Secondary Text

#A1A1AA

Navigation items, descriptions, metadata

Muted / Hint Text

#63636E

Placeholders, timestamps, keyboard shortcut hints

Zed Accent Blue

#3B82F6 / #5B9CF6

Active tab text (User), active toggles, focus rings, links

Git Added / Success

#22C55E

Code additions (+), published status, connected repo

Git Modified / Warn

#EAB308

Drafts, uncommitted changes, token warnings

Git Removed / Error

#EF4444

Code deletions (-), failed syncs, destructive actions

globals.css (Shadcn CSS Variables)

@layer base {
:root, .dark {
--background: 240 10% 3.9%; /* #09090B _/
--foreground: 240 5% 90%; /_ #E4E4E7 _/
--card: 240 10% 5.5%; /_ #0D0D10 _/
--card-foreground: 240 5% 90%;
--popover: 240 10% 6%;
--popover-foreground: 240 5% 90%;
--primary: 217 91% 60%; /_ #3B82F6 (Zed Blue) _/
--primary-foreground: 0 0% 100%;
--secondary: 223 13% 17%; /_ #252830 _/
--secondary-foreground: 240 5% 90%;
--muted: 240 6% 10%; /_ #18181B _/
--muted-foreground: 240 5% 65%; /_ #A1A1AA _/
--accent: 240 6% 13%;
--accent-foreground: 240 5% 95%;
--destructive: 0 72% 51%;
--destructive-foreground: 0 0% 98%;
--border: 240 9% 13%; /_ #1E1E24 _/
--input: 225 14% 23%; /_ #323642 _/
--ring: 217 91% 60%;
--radius: 0.375rem; /_ 6px - Crisp, tight corners */
}
}

3. Typography & Spacing Rules

Font Stack

Primary UI & Code Font: JetBrains Mono or Geist Mono (font-mono). Used for the left navbar, breadcrumbs, settings labels, buttons, badges, diffs, and status bars.

Post Preview / Long-form Reading Font: Inter or Geist Sans (font-sans). Used only inside the LinkedIn/X post preview card so the user sees how their post will actually look on social platforms.

Type Scale (Compact IDE Density)

Pane Headers / Breadcrumbs: text-xs (12px), font-medium, tracking-tight

Navigation Items: text-[13px], leading-tight, font-normal

Setting Titles: text-[13px], font-medium, text-foreground

Setting Descriptions: text-xs (12px), text-muted-foreground, leading-relaxed

Status Bar & Shortcut Badges (ctrl-shift-e): text-[11px], font-mono

4. Layout Architecture (The Zed Shell)

The application uses a fixed h-screen w-screen overflow-hidden flex flex-col viewport shell—no full-page browser scrolling. Scrolling happens independently inside each pane.

+-------------------------------------------------------------------------+
| [≡] post-maker / repo-name • branch: main [Sync] [User/SignIn]| <- Top Bar (36px)
+------------------+-----------------------------------+------------------+
| | | Changes | History|
| LEFT NAVBAR | MAIN WORKSPACE |------------------|
| (240px fixed | | AI Configuration |
| or collapsible)| [Code Diff / Commit Context] | - Platform |
| | + | - Tone / Style |
| > Repositories | [Generated Post Editor] | - Model Select |
| - frontend | | |
| - api-server | |------------------|
| > Drafts |-----------------------------------| Prompt / Refine |
| > Published | [>_ Commit Logs / AI Output] | [Enter custom |
| > Settings | (Collapsible bottom drawer) | instructions..] |
| | | [GPT-4.1] [Gen ↵]|
+------------------+-----------------------------------+------------------+
| [◧] [🔍] main • Connected to GitHub Chars: 412/3000 [? Keys] | <- Status Bar (26px)
+-------------------------------------------------------------------------+

1. Left Navigation Sidebar (Required)

Width: w-[240px] (collapsible to icon rail or hidden via ctrl-shift-e).

Styling: bg-[#0d0d10] border-r border-[#1e1e24] flex flex-col justify-between.

Structure:

Top Search Filter: Compact search input (h-7 text-xs bg-[#09090b] border-[#1e1e24]) to filter repositories, commits, or settings.

Tree-Style Navigation: Collapsible sections with subtle chevron icons (ChevronDown / ChevronRight) and 14px Lucide icons:

Workspaces / Repos (Lists connected GitHub repos like a file tree)

Recent Pushes (Quick access to latest commits)

Post Queue (Drafts, Scheduled, Published)

Settings (GitHub Integration, AI Persona, LinkedIn/X Auth)

Active State: Rounded pill bg-[#18181b] text-foreground with crisp px-2 py-1.5 padding.

Footer Hint: Displays a subtle keyboard shortcut badge at the bottom (e.g., ctrl-shift-e Focus Navbar), matching the Zed settings sidebar.

2. Top Context Bar (h-9)

Displays the active repository and branch breadcrumb on the left (e.g., github / post-maker / feature/frontend).

Right side contains minimal utility controls: Sync GitHub button, Theme/Account menu.

3. Main Center Workspace

Default View (Post Studio): Split into two clean zones (or toggleable tabs: Split, Code Diff, Post Preview):

Source Context: Shows the selected GitHub commit(s), changed files, and key code diff snippets being used as context.

Post Editor: Clean markdown/plain-text editor where the generated LinkedIn/X post lives, with a toggle to view a realistic platform preview.

Optional Bottom Drawer: Collapsible panel (like Zed's terminal bar) showing raw commit messages, AI generation logs, or hook variations.

4. Right Inspector Pane (w-[300px], collapsible)

Modeled directly on Zed's right-hand Git/AI panel:

Top Tabs: Generate | History (with 1px bottom border indicator).

Controls: Platform selector (LinkedIn, X Thread, Dev.to), Tone (Builder / Raw, Storytelling, Technical Deep-Dive), and toggles (Include code snippet, Add hashtags).

Bottom Prompt Box: Pinned to the bottom of the right pane—an input box (Enter refinement instructions...) with a model selector pill (GPT-4.1 / Claude 3.7 / Gemini) and a primary Generate/Regenerate trigger.

5. Bottom Status Bar (h-[26px])

Ultra-slim border-t border-[#1e1e24] bg-[#0d0d10] px-3 flex items-center justify-between text-[11px] text-muted-foreground.

Left: Pane toggle icons, GitHub webhook/sync status dot.

Right: Character counter, estimated reading time, keyboard shortcut legend.

5. Shadcn UI Component Overrides

To achieve the Zed aesthetic, customize Shadcn components with tighter spacing, smaller radii, and flat borders:

Buttons (Button):

Reduce default height: h-7 (28px) for toolbar/inline buttons, h-8 (32px) for primary actions.

outline variant: bg-transparent border border-[#323642] hover:bg-[#18181b] text-xs font-mono (matches the Edit in settings.json button).

secondary variant: bg-[#252830] hover:bg-[#2f333d] text-foreground border border-[#323642]/60.

Select Dropdowns (Select):

Compact slate pill style (bg-[#252830] border-[#323642] h-7 text-xs px-2.5) with an up/down chevron (ChevronsUpDown icon) just like Zed's Relative ↕ / Staged Hollow ↕ controls.

Switches (Switch):

Compact pill (h-5 w-9). Unchecked: bg-[#252830] border border-[#323642]. Checked: bg-[#2563EB] with a crisp white thumb.

Tabs (Tabs):

Remove the bulky default Shadcn TabsList gray box. Use flat full-width or inline tabs with a 1px bottom border (border-b border-[#1e1e24]) and an active underline or crisp white text highlight.

Cards (Card):

Avoid floating cards with shadow-md and p-6. Use flat containers divided by 1px borders (border-[#1e1e24]) with p-3 or p-4 padding.

Inputs & Textareas (Input, Textarea):

bg-[#09090b] border-[#1e1e24] focus-visible:ring-1 focus-visible:ring-[#3b82f6] focus-visible:border-[#3b82f6] text-xs font-mono.

6. Key Screen Blueprint: Settings View

Model the /settings page directly on the Zed Settings modal/view:

Two-Column Layout: Left category sidebar (with search input at top) + Right scrollable settings list.

Header: Breadcrumb (User in #5B9CF6 + Workspace in #E4E4E7) on the left; an outlined utility button (Export Config or Edit Prompt JSON) on the right.

Setting Rows:

Grouped under subtle section headers (GitHub Integration, AI Persona, LinkedIn Formatting) with a 1px horizontal divider (border-b border-[#1e1e24] pb-2 mb-4).

Each row uses flex items-center justify-between py-3 border-b border-[#1e1e24]/50:

Left: Setting Title (text-[13px] font-medium) + 1-2 line description (text-xs text-muted-foreground).

Right: Compact Switch, Select, or Input.

7. Micro-Interactions & Keyboard-First UX

Zero Bouncy Animations: Keep transitions instant and snappy (duration-100 or duration-150, ease-out).

Keyboard Shortcuts:

Cmd/Ctrl + K: Open Command Palette (jump to any repo, commit, or generate a post).

Ctrl + Shift + E: Focus/toggle the Left Navbar.

Cmd/Ctrl + Enter: Generate or regenerate post from the active commit.

Cmd/Ctrl + Shift + C: Copy generated post to clipboard with a subtle bottom-right toast.

Focus States: Clear 1px blue focus rings (ring-1 ring-[#3b82f6]) so keyboard navigation feels effortless and intentional.
