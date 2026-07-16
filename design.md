# Design System — Relace-Inspired Project

> **Note on source:** This is reverse-engineered from the live structure, copy, imagery, and layout patterns on relace.ai (a Framer-built site). Exact pixel values (specific hex codes, font-weights, px measurements) aren't extractable without live devtools access, so the palette, type scale, and spacing below are a faithful, production-ready reconstruction of the site's visual language — dark, mountain-photography hero, minimal geometric sans, monospace technical accents. Treat hex values as a cohesive starting system; sample-and-adjust against the live site if pixel parity is required.

---

## 1. Design Philosophy

Relace's site reads as **"engineering calm"** — a dark, spacious, confidence-first aesthetic aimed at technical buyers (developers, infra leads). Key principles:

- **Restraint over decoration.** Long breathing room, thin dividers, no gradients-for-gradient's-sake.
- **Photography as atmosphere, not illustration.** Wide, muted mountain/landscape photography sits behind key sections to signal scale, permanence, and "infrastructure" without literal tech clip-art.
- **Monospace as a trust signal.** Model names (`relace-apply-3`, `relace-search`) and metrics (`10,000 tok/s`, `<2s`) are set in mono to read as verifiable, machine-native facts rather than marketing copy.
- **Numbered systems only where order is real.** Feature lists use `No. 1 / No. 2...` framing because they're literally enumerated building blocks — not decoration.
- **Bold inline emphasis inside otherwise quiet headlines** (e.g. "Models **built** for coding **agents**") — a single accent weight-shift per headline, never more.

---

## 2. Color Palette

| Token | Hex | Usage |
|---|---|---|
| `--bg-primary` | `#0A0B0D` | Base page background (near-black, not pure black) |
| `--bg-elevated` | `#131417` | Cards, nav bar surface, FAQ accordion rows |
| `--bg-image-overlay` | `rgba(10,11,13,0.55)` | Scrim over photography for text legibility |
| `--text-primary` | `#F5F5F3` | Headlines, primary copy |
| `--text-secondary` | `#9B9FA6` | Body copy, subtext, FAQ answers |
| `--text-tertiary` | `#5C6066` | Micro-labels, timestamps, footnotes |
| `--border-hairline` | `#232427` | 1px dividers, card outlines |
| `--accent-primary` | `#3DDC97` | Primary CTA, links, active states (signals "go/fast") |
| `--accent-dim` | `#2A8F68` | Hover/pressed state of accent |
| `--accent-warm** (secondary)` | `#E8A15C` | Used sparingly in imagery overlays, testimonial avatars ring |
| `--surface-inverse` | `#F5F5F3` | Light "Sign Up" button fill on dark bg |

**Usage rules:**
- Never place accent-on-accent. One accent color per viewport section.
- Photography always gets the dark scrim (`--bg-image-overlay`) — text must sit at ≥4.5:1 contrast.
- Cards use `--bg-elevated` with a 1px `--border-hairline`, never a drop shadow — depth comes from color-shift, not blur.

---

## 3. Typography

| Role | Typeface | Weight | Size (desktop) | Tracking |
|---|---|---|---|---|
| Display / H1 | **Inter Display** (or Suisse Int'l as premium alt) | 500–600, mixed-weight per word | 56–72px | -0.02em |
| Section H2 | Inter Display | 500 | 36–44px | -0.01em |
| H3 / Card titles | Inter | 500 | 20–24px | normal |
| Body | Inter | 400 | 16–18px, 1.6 line-height | normal |
| Micro-label / eyebrow | Inter | 500, uppercase | 12–13px | 0.08em |
| Metrics / model names / code | **JetBrains Mono** or **IBM Plex Mono** | 400–500 | 14–16px | normal |

**Rules:**
- Headlines mix weights **within a single line** — bold on the 1–2 "hero" words (`built`, `autonomous`, `agents`), regular everywhere else. This is the signature typographic device across the entire site.
- Never use more than 2 font families (Inter for humans, mono for machines/data).
- Body copy max line length: 60–70ch for readability against the wide dark canvas.

---

## 4. Layout & Grid

- **Max content width:** 1200–1280px, centered, generous horizontal gutters (80–120px desktop, 24px mobile).
- **Grid:** 12-column, 24px gutter on desktop; collapses to single column under 768px.
- **Section rhythm:** Each major section = full-bleed background (photography or solid) with an inner constrained-width content block. Alternates: solid dark → photography → solid dark → photography.
- **Dividers:** Thin decorative SVG line-dividers (dotted/dashed horizontal rules) separate sections instead of hard color blocks — reinforces the "schematic/blueprint" feel.
- **Feature grid:** 3-column card grid for feature triads (Repos / Code Retrieval / Fast Apply), collapsing to 1-column stacked on mobile.

### ASCII wireframe (home hero)
```
┌─────────────────────────────────────────────┐
│  logo     docs  blog  pricing  about   [app] │  <- sticky nav, blurred bg
├─────────────────────────────────────────────┤
│         Models built for coding agents        │  <- mixed-weight H1
│      Source control + fast SLMs + agents      │  <- subtext, centered
│        [ Get a Demo ]  [ Sign Up Free ]       │
│                                                │
│     [ wide muted mountain-range photo ]       │  <- full-bleed image
└─────────────────────────────────────────────┘
```

---

## 5. Components

### Navigation
- Sticky top bar, translucent dark background with backdrop-blur, hairline bottom border.
- Logo + text links (docs, blog, pricing, about) left/center, ghost "app" link + solid "Get a Demo" button right.
- Announcement ribbon above nav (e.g. "Jacq now on macOS") — dismissible, accent-tinted text on dark strip.

### Buttons
- **Primary (filled):** `--surface-inverse` background, dark text, fully rounded (pill, 999px radius), 44px height.
- **Secondary (outline):** 1px `--border-hairline`, transparent fill, `--text-primary` label, same pill radius.
- **Hover:** subtle brightness lift (+8%) + 150ms ease-out, no scale/transform tricks.

### Cards (feature/testimonial)
- `--bg-elevated` fill, 1px hairline border, 12–16px corner radius, 32px internal padding.
- Testimonial cards: small circular avatar (40px), name + role in two lines, quote in `--text-secondary`, company logo top-right corner.

### Numbered Feature List ("Building blocks")
- Each item: large `No. 1` label in `--text-tertiary` + mono, paired with bold short label ("specialized models"). Laid out as a horizontal rail on desktop, stacked list on mobile.

### FAQ Accordion
- Single-column list, each row: hairline top border, question in `--text-primary` medium weight + chevron icon, answer slides open in `--text-secondary`.
- One item open at a time; 200ms height/opacity transition.

### Footer / CTA Band
- Full-bleed muted mountain photograph, dark scrim, centered "Get started in minutes" H2 + two CTAs, then a plain dark footer below with column-free link row (social, legal, status) and copyright line.

---

## 6. Imagery & Photography Style

- **Subject:** wide-angle, muted-tone mountain ranges, ridgelines, and cloud layers — desaturated, slightly warm-cool split tone (never vivid/saturated).
- **Treatment:** always scrimmed with `--bg-image-overlay`; occasionally layered with a thin geometric line-overlay (schematic annotation feel) to tie photography back to the "engineering" brand.
- **Placement:** used only as full-bleed section backgrounds — never inline/decorative thumbnails. Reinforces scale and infrastructure metaphor (mountains = bedrock/foundation).
- **Logos:** partner/customer logos rendered as flat monochrome SVGs, low-opacity until hover.

---

## 7. Iconography & Micro-graphics

- Line-style SVG diagrams (abstract node/graph shapes) illustrate product concepts (`fig 001`, `fig 003`) rather than literal icons — abstract, schematic, single-stroke weight.
- Divider graphics: thin dashed/dotted horizontal SVG rules between sections.
- No filled/solid icon set; everything stays outline-weight to match the hairline border language.

---

## 8. Motion & Animation

- **Page load:** hero text and CTA fade-up (12–16px translate + opacity, 400–600ms, staggered ~80ms per element).
- **Scroll reveals:** feature cards and testimonials fade-up on entering viewport (once, not repeating), 300–400ms ease-out.
- **Hover states:** buttons and links use color/brightness shifts only (no scale/skew) — 150ms ease.
- **Accordion (FAQ):** height + opacity transition, 200ms ease-in-out.
- **Marquee/logo strip:** optional slow (40–60s loop) horizontal auto-scroll for "Trusted by" logos.
- Respect `prefers-reduced-motion`: disable translate/stagger, keep only opacity crossfades.

---

## 9. Page-by-Page Breakdown

### Home (`/`)
Hero (mixed-weight H1 + dual CTA) → logo trust strip → 3-card feature grid over photography → "Models" narrative section (photography bg) → "Infra" narrative section (photography bg) → numbered "Building blocks" rail → testimonial cards (2-up) → FAQ accordion → closing CTA band over photography → footer.

### Pricing (`/pricing`)
Same nav/header pattern → H1 ("Get the better AI models and infrastructure") → tabbed/segmented pricing table (Models / Repos / Jacq) with per-model token-rate rows in mono type → logo trust strip → shared FAQ accordion → closing CTA band → footer. Pricing rows use the same hairline-divided list pattern as FAQ for consistency.

### Blog (`/blog`)
Card-grid of article previews (image thumbnail + title + date), same `--bg-elevated` card treatment as feature cards, 3-column desktop / 1-column mobile.

### About Us (`/about-us`)
Narrative long-form page: large mixed-weight statement headline, team/mission copy in constrained-width column, likely a single supporting photograph section — reuses body typography and section-divider rhythm from home.

### Docs (`docs.relace.ai`, external)
Separate documentation subdomain — out of scope for this visual system beyond ensuring nav link styling matches (ghost link, not button).

### Legal (`/legal/terms-of-use`, `/legal/privacy-policy`)
Plain long-form text pages: constrained 65–70ch column, `--text-secondary` body, `--text-primary` headings, no imagery — minimal chrome, same footer.

---

## 10. Responsive Breakpoints

| Breakpoint | Width | Behavior |
|---|---|---|
| Desktop | ≥1200px | Full 12-col grid, 3-col feature/testimonial grids |
| Laptop | 992–1199px | Grid gutters compress, content max-width scales down |
| Tablet | 768–991px | Feature grid → 2-col, nav links may collapse into menu |
| Mobile | ≤767px | Single column throughout, nav → hamburger, hero CTAs stack vertically, numbered feature rail stacks |

---

## 11. Accessibility Baseline

- Maintain ≥4.5:1 text contrast over all photography (enforced via scrim opacity).
- All interactive elements get a visible focus ring (`2px solid var(--accent-primary)`, 2px offset) — never suppressed.
- Accordion and nav menu are keyboard-operable (Enter/Space to toggle, Esc to close).
- Motion respects `prefers-reduced-motion: reduce`.

---

## 12. Design Tokens (CSS custom properties)

```css
:root {
  /* Color */
  --bg-primary: #0A0B0D;
  --bg-elevated: #131417;
  --bg-image-overlay: rgba(10, 11, 13, 0.55);
  --text-primary: #F5F5F3;
  --text-secondary: #9B9FA6;
  --text-tertiary: #5C6066;
  --border-hairline: #232427;
  --accent-primary: #3DDC97;
  --accent-dim: #2A8F68;
  --accent-warm: #E8A15C;
  --surface-inverse: #F5F5F3;

  /* Type */
  --font-display: 'Inter Display', 'Inter', sans-serif;
  --font-body: 'Inter', sans-serif;
  --font-mono: 'JetBrains Mono', 'IBM Plex Mono', monospace;

  /* Radius */
  --radius-pill: 999px;
  --radius-card: 14px;

  /* Motion */
  --ease-standard: cubic-bezier(0.16, 1, 0.3, 1);
  --duration-fast: 150ms;
  --duration-base: 300ms;
  --duration-slow: 500ms;
}
```
