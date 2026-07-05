# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

AIE101 is an independent Chinese-language deep-tech content column (for experienced AI **application** engineers, not ML researchers), separate from the owner's personal site. This repo holds the Astro site, the brand design system, and the content pipeline. **Visibility strategy: Private now → Public later. The switch is the user's call — never flip it, and never assume the repo is already public.** A full pre-public security checklist is required before that switch (see `docs/pre-public-checklist.md` once created).

Two internal planning docs — `AIE101_Repo_Setup_Spec.md` (the authoritative requirements spec) and `IMPLEMENTATION_PLAN.md` (task breakdown) — live in the repo root but are **gitignored** (local-only). Read them for full context on decisions and constraints; they are the source of truth over this summary.

## Commands

The site lives in `site/`. Run everything from there:

```bash
cd site
npm install
npm run dev       # local dev server
npm run build     # static build → site/dist/
npm run preview   # serve the built output
```

There is no test suite yet. Astro 5, static output, zero-JS by default.

## Architecture

### Design system: the in-repo copy is `site/public/design-system/`

Astro serves the design system from **`site/public/design-system/`** (token CSS, `colors.json`/`typography.json`, self-hosted fonts, logotype SVGs). **This is the only copy in git** — on a fresh clone, it *is* the design system.

A top-level `design-system/` also exists on the owner's machine as the authoritative source, but it is **gitignored (local-only)** — deliberately kept off the remote. Therefore:

- **From a clone (no local source):** edit `site/public/design-system/` directly — that's the tracked version.
- **On the owner's machine (source present):** `design-system/` is the source of truth; edit there, then copy into `site/public/design-system/`, which is what git tracks:
  ```bash
  cp design-system/styles.css site/public/design-system/
  cp -R design-system/tokens design-system/fonts design-system/logotype site/public/design-system/
  ```

The `@font-face` `url("../fonts/...")` paths in `tokens/fonts.css` resolve relative to the served CSS, so the tree must stay intact under `public/`.

### CSS layering (two mechanisms, deliberately)

1. `/design-system/styles.css` — linked in `<head>` (`BaseLayout.astro`). Served statically from `public/`. Defines `@font-face` and all CSS custom properties (colors, type, spacing). Served (not bundled) so the relative font URLs resolve.
2. `site/src/styles/site.css` — `import`ed in `BaseLayout.astro` so Astro bundles/hashes it. Turns the tokens into real element styling.
3. Component-scoped `<style>` blocks in `.astro` files — Astro handles these.

Custom-property resolution is order-independent, so (1) served + (2) bundled coexist fine.

### Content pipeline

- Articles are Astro content-collection entries: `site/src/content/posts/*.md`, schema in `site/src/content.config.ts` (Astro 5 `glob()` loader). Frontmatter carries engineering-flavored metadata (`series`, `issue`, `latin`) that the templates render as brand texture (e.g. gold `#6`).
- **Obsidian vault is the single source of truth for article content.** Final drafts are *manually copied* into `site/src/content/posts/`. Do NOT set up a symlink or live-sync between the vault and this repo (avoids two systems watching one file). A future `tools/content-sync/` script may automate the copy + Obsidian `[[link]]` conversion.

## Brand design system — non-negotiable rules

Any UI work must obey these (from the "AIE101 Design System" brief). Violating them is a real regression, not a style nit:

- **Single-family "Grape" violet only** (hue ~258–268°). Deep nightfall base; layer by lightness/saturation, never jump to blue or pink. Bright accents only for titles/marks: gold `#e7b64b`, paper `#f4f1fb`, same-family violet `#c4a8ff`.
- **Restraint over decoration**: 1px hairlines, **right angles (`--radius: 0`)**, aligned grid. Gradients set mood; type carries information.
- **No** cartoon illustrations, hand-drawn labels, rounded+shadow "candy" UI, or **emoji**. Icons = minimal line art / abstract tech diagrams only.
- Fonts: Space Grotesk (Latin/numbers, self-hosted variable), Noto Sans SC (Chinese, 900 for titles), JetBrains Mono (code/labels). All self-hosted under `design-system/fonts/`.
- **Logotype is a faceted geometric SVG wordmark, NOT a font** (`design-system/logotype/aie101-wordmark-final.svg`; `aie101-icon-a1.svg` is the ≤32px derivative). The old "A1 monogram + I-bar that reads 'AI'" idea is **deprecated/removed** — do not reintroduce it.

## Token discipline

- `design-system/tokens/*.css` are the human-facing tokens; `colors.json` / `typography.json` are the machine-readable mirror.
- **HSL annotations must be computed from hex, never hand-written** (this project has a documented history of comment hue drifting from the actual value). When adding/changing a color, compute HSL programmatically (Python `colorsys`) and write the computed value into both the CSS comment and `colors.json`. `colors.json`'s HSL is authoritative-by-computation.

## Fonts: the Noto subset

`design-system/fonts/NotoSansSC-Variable.ttf` is a **GB2312 subset (~4.1MB)** of the full 17.7MB variable font — kept under the 5MB commit threshold while covering essentially all modern Chinese prose, with the weight axis (100–900) preserved. If a future article needs a glyph outside GB2312, re-subset with an expanded charset (fonttools `pyftsubset --text-file=...`, drop hinting, keep `fvar`). **Do not commit a single file over 5MB** — pause and ask (`.gitignore` § 4.3 rationale).

## Security / git hygiene

- Secrets never enter git history — not even "commit then delete" (history keeps it). The site currently needs **no runtime secrets**; `.env.example` is an empty template. Real values go in `.env.local` (gitignored) or Vercel's env panel.
- `.gitignore` is intentionally detailed (large design intermediates, `*standalone*.html`, `.vercel/`, etc.) — extend it rather than replacing with a generic template.
- Deployment target is Vercel + custom domain `aie101.shuheng-mo.com` via Cloudflare CNAME (**DNS only / grey cloud**; never Cloudflare Tunnel; if ever Proxied, SSL/TLS must be Full/Full-strict).
