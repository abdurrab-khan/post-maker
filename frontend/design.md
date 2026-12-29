Design System & UI Architecture (design.md)

1. Product Vision & Design Philosophy

Product Overview

Post Maker is a developer-first web application that turns GitHub commits, pull requests, and code pushes into authentic "Learn in Public" social media posts (LinkedIn, X/Twitter, etc.). Developers push code as they normally do, and the platform analyzes the diff to draft engaging, technical, and human-sounding posts—eliminating the friction and imposter syndrome of writing from scratch.

Design Aesthetic: "Modern Shadcn Dark for Developers"

Built natively on the Shadcn UI Dark design language (Zinc/Neutral base with Tailwind v4 OKLCH tokens), the interface balances clean SaaS clarity with developer-grade precision:

Semantic Token-Driven: Every surface, border, and interactive state is driven by Shadcn CSS variables (--background, --card, --sidebar, --border), ensuring effortless consistency across dashboards, tables, and auth views.

Subtle Elevation & Hairline Borders: Depth is created using low-contrast surface steps (deep obsidian canvas #09090B -> elevated card surfaces) paired with translucent white borders (oklch(1 0 0 / 10%)), avoiding heavy drop shadows or visual clutter.

Restrained Color & Brand Accent: Monochrome dark neutrals dominate the UI so code diffs, metrics, and post drafts stand out. Brand Cobalt Blue (#2563EB / #3B82F6) is reserved for primary CTAs (e.g., Continue with GitHub, Generate Post), active rings, and key highlights, while semantic greens/ambers/reds communicate status badges (Done, In Process, Git diff lines).

Keyboard-First Polish: Subtle keyboard hints (e.g., Press Control+Enter or Command+Enter to sign in), clean focus rings, and instant micro-interactions keep the workflow fast.

2. Color Palette & Shadcn Dark Tokens (Tailwind v4 / OKLCH)

Shadcn UI uses OKLCH color variables in src/app/globals.css mapped to Tailwind utilities via @theme inline. Translucent white borders (oklch(1 0 0 / 10%)) naturally adapt to dark surfaces.

Surface & Border Hierarchy

Semantic Token

Dark Value (OKLCH)

Approx. Hex

Purpose

--background

oklch(0.145 0 0)

#09090B

Main app canvas and inset content area

--sidebar

oklch(0.13 0 0)

#0A0A0C

Left navigation sidebar shell

--card

oklch(0.175 0 0)

#111113

KPI metric cards, auth card, elevated panels

--popover

oklch(0.175 0 0)

#111113

Dropdown menus, selects, command palette

--muted / --secondary

oklch(0.24 0 0)

#1F1F23

Segmented tab list bg, subtle badges, hover states

--border

oklch(1 0 0 / 10%)

rgba(255,255,255,0.1)

Card outlines, table dividers, sidebar rules

--input

oklch(1 0 0 / 15%)

rgba(255,255,255,0.15)

Input fields, outline buttons (Columns, + Add)

Typography & Semantic Accents

Semantic Token

Value

Purpose

--foreground

oklch(0.985 0 0) (#FAFAFA)

Primary headings, KPI numbers, active nav items

--muted-foreground

oklch(0.708 0 0) (#A1A1AA)

Subtitles, table headers, secondary descriptions

--primary (Brand CTA)

oklch(0.623 0.214 259.815) (#2563EB)

Primary buttons (Continue with GitHub, Generate)

--primary-foreground

oklch(0.985 0 0) (#FFFFFF)

Text/icons on primary brand buttons

Status: Done / Added

#22C55E (text-emerald-500)

Published posts, Done status dot, Git + lines

Status: In Process

#A1A1AA / #EAB308

Drafts, generating states, In Process pill

Destructive / Removed

oklch(0.704 0.191 22.216) (#EF4444)

Delete actions, sync errors, Git - lines

src/app/globals.css (Drop-in Shadcn v4 Setup)

@import "tailwindcss";
@import "tw-animate-css";

@custom-variant dark (&:is(.dark *));

@theme inline {
--color-background: var(--background);
--color-foreground: var(--foreground);
--color-card: var(--card);
--color-card-foreground: var(--card-foreground);
--color-popover: var(--popover);
--color-popover-foreground: var(--popover-foreground);
--color-primary: var(--primary);
--color-primary-foreground: var(--primary-foreground);
--color-secondary: var(--secondary);
--color-secondary-foreground: var(--secondary-foreground);
--color-muted: var(--muted);
--color-muted-foreground: var(--muted-foreground);
--color-accent: var(--accent);
--color-accent-foreground: var(--accent-foreground);
--color-destructive: var(--destructive);
--color-border: var(--border);
--color-input: var(--input);
--color-ring: var(--ring);
--color-sidebar: var(--sidebar);
--color-sidebar-foreground: var(--sidebar-foreground);
--color-sidebar-primary: var(--sidebar-primary);
--color-sidebar-primary-foreground: var(--sidebar-primary-foreground);
--color-sidebar-accent: var(--sidebar-accent);
--color-sidebar-accent-foreground: var(--sidebar-accent-foreground);
--color-sidebar-border: var(--sidebar-border);
--color-sidebar-ring: var(--sidebar-ring);
--radius-sm: calc(var(--radius) - 4px);
--radius-md: calc(var(--radius) - 2px);
--radius-lg: var(--radius);
--radius-xl: calc(var(--radius) + 4px);
}

:root, .dark {
--radius: 0.625rem; /* 10px base radius (rounded-xl cards, rounded-md controls) _/
--background: oklch(0.145 0 0);
--foreground: oklch(0.985 0 0);
--card: oklch(0.175 0 0);
--card-foreground: oklch(0.985 0 0);
--popover: oklch(0.175 0 0);
--popover-foreground: oklch(0.985 0 0);
--primary: oklch(0.623 0.214 259.815); /_ Brand Cobalt Blue */
--primary-foreground: oklch(0.985 0 0);
--secondary: oklch(0.24 0 0);
--secondary-foreground: oklch(0.985 0 0);
--muted: oklch(0.24 0 0);
--muted-foreground: oklch(0.708 0 0);
--accent: oklch(0.24 0 0);
--accent-foreground: oklch(0.985 0 0);
--destructive: oklch(0.704 0.191 22.216);
--border: oklch(1 0 0 / 10%);
--input: oklch(1 0 0 / 15%);
--ring: oklch(0.623 0.214 259.815);

/* Shadcn Sidebar Tokens */
--sidebar: oklch(0.13 0 0);
--sidebar-foreground: oklch(0.985 0 0);
--sidebar-primary: oklch(0.623 0.214 259.815);
--sidebar-primary-foreground: oklch(0.985 0 0);
--sidebar-accent: oklch(0.22 0 0);
--sidebar-accent-foreground: oklch(0.985 0 0);
--sidebar-border: oklch(1 0 0 / 10%);
--sidebar-ring: oklch(0.623 0.214 259.815);
}

3. Typography & Spacing Rules

Font Stack

Primary UI & Content Font (font-sans): Geist or IBM Plex Sans (via next/font/google). Used for navigation, KPI cards, table rows, modals, and the post editor.

Code, Commits & Shortcuts (font-mono): Geist Mono or IBM Plex Mono. Used for commit hashes, branch names, version badges (v0.1), code diffs, and keyboard shortcut hints.

Type Scale (Shadcn Dashboard Standard)

KPI Metric Values: text-2xl or text-3xl, font-semibold, tracking-tight, tabular-nums

Page / Card Titles: text-sm to text-base, font-medium, tracking-tight

Sidebar & Table Items: text-sm (14px), font-normal / font-medium

Descriptions, Labels & Footers: text-xs (12px), text-muted-foreground

Badges & Pills: text-xs, font-medium

4. Layout Architecture (Shadcn Sidebar Shell)

The application uses Shadcn's official <SidebarProvider> + <Sidebar> + <SidebarInset> pattern, matching your dashboard screenshot.

+-------------------------------------------------------------------------+
| [Logo] Post Maker | [◧] | Dashboard / Posts | <- Top Header (h-12)
+--------------------+----------------------------------------------------+
| | +------------+ +------------+ +------------+ |
| LEFT SIDEBAR | | Commits | | Drafts | | Published | ... | <- KPI Metric Grid
| (w-64, | | 42 +12% | | 8 -2% | | 19 +18% | | (4 columns)
| collapsible) | +------------+ +------------+ +------------+ |
| | |
| [⊞] Dashboard | [All Posts | Drafts 3 | Published 12] [+ New] | <- Tabs + Actions
| [≡] Commits | +----------------------------------------------+ |
| [📊] Analytics | | [ ] Commit / Post Title | Repo | Status | ...| |
| [📁] Repositories | |----------------------------------------------| | <- Data Table
| [⚙] Settings | | [ ] feat: oauth login | web | ● Done | ...| | (TanStack)
| | | [ ] fix: diff parser | api | ◌ Draft| ...| |
| | +----------------------------------------------+ |
|--------------------| 0 of 24 row(s) selected. Rows [10 v] < 1/3 > | <- Pagination
| [Avatar] User Name | |
+--------------------+----------------------------------------------------+

1. Left Navigation Sidebar (Sidebar)

Width: 16rem (256px), collapsible to an icon rail (collapsible="icon") via the top-left [◧] <SidebarTrigger />.

Header: Brand logo mark (logo-mark.svg) + Post Maker title.

Navigation Groups: Clean SidebarMenu items with 16px Lucide icons (Dashboard, Commits / Lifecycle, Analytics, Repositories / Projects, Settings). Active item uses bg-sidebar-accent text-sidebar-accent-foreground rounded-md.

Footer: User profile row (Avatar + Name + GitHub handle + overflow MoreVertical menu for account/logout).

2. Main Inset Content Area (SidebarInset)

Top Header (h-12): border-b border-border px-4 flex items-center gap-2 containing <SidebarTrigger />, a vertical <Separator orientation="vertical" className="h-4" />, and the current page title/breadcrumb.

Content Padding: p-4 lg:p-6 space-y-6 with vertical scrolling.

5. Core Screen Blueprints

A. Dashboard & Post Queue (Matches Dashboard Reference)

KPI Summary Row: 4-column responsive grid (grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4). Each <Card> uses rounded-xl border border-border bg-card with a subtle top-to-bottom dark gradient (bg-gradient-to-t from-primary/5 to-card), a muted title, a small trend <Badge variant="outline"> (↗ +12.5%), large tabular-nums metric, and a 2-line footer insight.

Toolbar: Left side features Shadcn <Tabs> (rounded-lg bg-muted p-1) with count badges; right side features <Button variant="outline" size="sm"> for column visibility and + Generate Post.

Data Table (@tanstack/react-table): Bordered container (rounded-lg border border-border overflow-hidden) with sticky header (bg-muted/50), row selection checkboxes, platform/type <Badge variant="outline">, status pills (● Done / ◌ In Process), inline <Select> controls, and a clean pagination footer.

B. Authentication / Sign-In Page (Matches Sign-In Reference)

Canvas: Full-viewport #09090B background with a subtle dot-grid pattern and minimal decorative Git branch SVG paths on the left/right margins.

Top Utility Bar: Post Maker + v0.1 badge on the left; Docs ↗ and Changelog ↗ muted links on the right.

Centered Auth Card: Max-width max-w-sm w-full, rounded-xl border border-border bg-card p-6:

Obsidian icon badge (logo.svg) paired with Sign in to Post Maker heading and 2-line muted description.

<Separator className="my-5" />

Full-width primary brand button (bg-primary hover:bg-primary/90 text-primary-foreground h-10) with GitHub icon: Continue with GitHub.

Centered monospace keyboard hint below: Press Control+Enter or Command+Enter to sign in.

C. Post Studio (Commit-to-Post Editor)

Split Layout: Two-column grid (grid-cols-1 lg:grid-cols-12 gap-4):

Left (lg:col-span-5): Selected GitHub commit metadata, changed files list, and syntax-highlighted code diff inside a bordered Card.

Right (lg:col-span-7): Post Editor Card with platform tabs (LinkedIn, X Thread), tone/length <Select> controls, editable post <Textarea>, live character counter, and Copy / Regenerate action buttons.

6. Shadcn UI Component Standards

Use default Shadcn UI components without fighting their structure—rely on CSS variables for theming:

Cards (Card): rounded-xl border bg-card text-card-foreground shadow-none (flat, border-defined).

Buttons (Button):

default: Brand cobalt blue (bg-primary text-primary-foreground) for primary actions (Continue with GitHub, Generate Post).

outline: border-input bg-transparent hover:bg-accent for secondary toolbar actions (Columns, + Add Section).

ghost: Used for sidebar triggers, table row action menus (...), and icon buttons.

Badges (Badge): variant="outline" with rounded-full or rounded-md and px-2 py-0.5 text-xs for status pills (Done, In Process), trend percentages, and repo tags.

Toasts (Sonner): Bottom-right dark toast (bg-card border border-border text-foreground) with crisp check/alert icons (e.g., Logged out successfully., Post copied to clipboard.).

Dialogs & Command Palette (Dialog, Command): Cmd/Ctrl + K opens a Shadcn CommandDialog to quickly jump to repositories, recent commits, or drafts.

7. Micro-Interactions & Keyboard Shortcuts

Snappy Transitions: Keep hover and focus transitions crisp (transition-colors duration-150).

Core Shortcuts:

Cmd/Ctrl + B: Toggle the Left Sidebar (Shadcn Sidebar default).

Cmd/Ctrl + K: Open Command Palette.

Cmd/Ctrl + Enter: Trigger primary action (Sign in on auth page, Generate/Regenerate in Post Studio).
