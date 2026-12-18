---
name: "StageTrack"
description: "Warm editorial light-mode design system with deep obsidian hero anchors, crisp white surface cards, and clear verification accents for StageTrack's internship and PFE platform."
---

## Overview

StageTrack is an academic and professional internship, summer placement, and final-year project (PFE) platform connecting students, companies, and universities in Algeria and worldwide. Its visual identity balances **editorial clarity** with **institutional trust**: warm alabaster backgrounds (`#FAF9F6`) keep long reading and filtering sessions comfortable, crisp white cards (`#FFFFFF`) with hairline borders frame opportunities and company profiles, and deep obsidian sections (`#181715`) anchor the hero and conversion moments.

The interface avoids generic dashboard clutter. Generous whitespace, tabular figures for deadlines and placement statistics, and restrained semantic badges (`Verified` in deep teal, `Partner` in warm amber) let students assess eligibility at a glance.

## Colors

The palette preserves StageTrack's warm neutral ground and high-contrast obsidian primary, paired with deep teal for verified status and warm amber for university-partnered highlights.

- **Primary & Dark Anchor:** Deep obsidian (`#181715`) for primary buttons, active navigation pills, and dark hero/CTA bands.
- **Secondary (Verified):** Deep teal (`#006A63`) for verified company/institution badges, eligibility match indicators, and institutional trust signals.
- **Tertiary (Partner):** Warm amber (`#9B4500`) for university partner badges, PFE highlights, and featured callouts.
- **Surfaces:** Warm alabaster (`#FAF9F6`) page ground, pure white (`#FFFFFF`) elevated cards, and warm sand (`#F3F0EB`) for subtle input wells and secondary pills.

```yaml
colors:
  hero-bg: "#181715"
  on-hero: "#FFFFFF"
  on-hero-muted: "#AEABA7"
  hero-surface: "#262421"
  hero-border: "#383531"
  partner-bg: "#FFEDE5"
  partner-text: "#763300"
  verified-bg: "#E6F4F2"
  verified-text: "#00504A"
  light:
    primary: "#181715"
    on-primary: "#FFFFFF"
    primary-container: "#2E2C29"
    on-primary-container: "#F5F0EC"
    secondary: "#006A63"
    on-secondary: "#FFFFFF"
    secondary-container: "#99EFE5"
    on-secondary-container: "#00504A"
    tertiary: "#9B4500"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#FFDBCA"
    on-tertiary-container: "#532200"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#FAF9F6"
    on-background: "#1F1B17"
    surface: "#FFFFFF"
    surface-dim: "#E6E2DE"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#FAF9F6"
    surface-container: "#F3F0EB"
    surface-container-high: "#EAE6DF"
    surface-container-highest: "#E2DDD5"
    on-surface: "#1F1B17"
    surface-variant: "#E7E2D8"
    on-surface-variant: "#5C5852"
    outline: "#7A776F"
    outline-variant: "#E2DDD5"
    inverse-surface: "#181715"
    inverse-on-surface: "#FAF9F6"
    inverse-primary: "#CAC6C2"
```

## Typography

StageTrack pairs **Red Hat Text** for geometric, confident headlines with **Instrument Sans** for crisp, legible UI labels, filter controls, and body copy, and **Spline Sans Mono** for tabular deadlines, API/dataset references, and verification codes.

- **Headlines:** Tight letter-spacing (`-0.02em` to `-0.03em`) with balanced line-wrapping (`text-balance`).
- **Tabular Figures:** Apply `tabular-nums` to all opportunity counts, days remaining, dates, and placement statistics.
- **Bilingual Readiness (EN/FR):** French copy is typically 15–20% longer than English; keep button labels concise and allow filter chips and navigation items to wrap or flex cleanly without clipping.

```yaml
typography:
  display-lg:
    fontFamily: "Red Hat Text"
    fontSize: 52px
    fontWeight: 700
    lineHeight: 58px
    letterSpacing: -1.2px
  display-lg-mobile:
    fontFamily: "Red Hat Text"
    fontSize: 32px
    fontWeight: 700
    lineHeight: 38px
    letterSpacing: -0.6px
  headline-lg:
    fontFamily: "Red Hat Text"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 42px
    letterSpacing: -0.7px
  headline-lg-mobile:
    fontFamily: "Red Hat Text"
    fontSize: 26px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.4px
  headline-md:
    fontFamily: "Red Hat Text"
    fontSize: 24px
    fontWeight: 600
    lineHeight: 30px
    letterSpacing: -0.3px
  headline-sm:
    fontFamily: "Red Hat Text"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: -0.2px
  title-md:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 25px
    letterSpacing: 0px
  body-md:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 21px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Instrument Sans"
    fontSize: 13px
    fontWeight: 400
    lineHeight: 19px
    letterSpacing: 0px
  label-lg:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0px
  label-md:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.3px
  label-sm:
    fontFamily: "Instrument Sans"
    fontSize: 11px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.6px
  mono-sm:
    fontFamily: "Spline Sans Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

The layout uses a **12-column responsive grid** inside a centered `max-w-7xl` (`1280px`) container with `24px` horizontal page padding on desktop (`16px` on mobile). When the user is authenticated, a **collapsible role-based sidebar** (`256px` expanded, `72px` collapsed on desktop; slide-over drawer on mobile/tablet) sits beside the main content area; for unauthenticated visitors, the sidebar is hidden so the full viewport focuses on discovery.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 64px
  page-margin: 24px
```

## Elevation & Depth

StageTrack uses **low-contrast hairline borders** (`1px solid outline-variant`) combined with subtle surface stepping (`background` `#FAF9F6` → `surface` `#FFFFFF`) and minimal ambient shadow (`0 1px 2px rgba(24, 23, 21, 0.04)`) on interactive cards. Hovering a card gently deepens its border and adds a soft lift without heavy drop shadows.

## Shapes

Corners are crisp and approachable: `8px` (`DEFAULT`) for buttons and form inputs, `12px` (`md`) for opportunity and company cards, `16px` (`lg`) for feature panels and dark CTA banners, and `9999px` (`full`) for filter pills, navigation active states, and verification badges.

```yaml
rounded:
  sm: 6px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

Transitions are crisp, purposeful, and never animate layout geometry unnecessarily. Sidebar collapse/expand, dropdown menus, and language/role switches use smooth opacity and transform transitions.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone:** Direct, encouraging, and transparent. Avoid hype or generic buzzwords. State eligibility, deadlines, and verification status plainly.
- **Capitalisation:** Sentence case for headings, card titles, and buttons (`View details`, `Explore opportunities`, `Join StageTrack as a student`). Uppercase tracking only for micro-eyebrow labels (`FEATURED OPPORTUNITIES`, `CONNECT WITH INSTITUTIONS`).
- **Bilingual Parity (EN/FR):** Every label, filter, badge, form validation, empty state, and sidebar item has an accurate, idiomatic French equivalent (`Opportunités`, `Entreprises`, `À propos`, `Connexion`, `Inscription`, `Rejoindre StageTrack en tant qu'étudiant`).
- **Privacy & Consent:** Aggregated placement statistics and anonymized student placement stories never expose personal student emails, phone numbers, or unconsented records.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Input Field** → `@components/input-field.html` — `input-field-text`, `input-field-icon`
