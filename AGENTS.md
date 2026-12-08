# AGENTS.md

Guidance for **any** coding agent (Claude Code, OpenAI Codex, Cursor, Aider, Gemini CLI, GitHub Copilot, Amp, Zed, Cline, Windsurf, …) working in this repository.

> **This file is the single source of truth for agent guidance.** Tool-specific files
> (`CLAUDE.md`, and any `GEMINI.md` / `.github/copilot-instructions.md` added later) should
> just point or `@import` here — **edit THIS file**, not the pointers, so nothing drifts.

## What this is

AIE101 is an independent Chinese-language deep-tech content column (for experienced AI **application** engineers, not ML researchers), separate from the owner's personal site. **This repo is website + articles only**: the Astro site, the brand design system, and the content pipeline. The engineering-practice backbone of the column's content is the flagship project **BlackDog.ai** (`github.com/shuheng-mo/blackdog.ai`, a separate repo) — see the hard rules below. **The repo is public** (the private→public switch was made after working through `docs/pre-public-checklist.md`); never change visibility or push on the user's behalf without an explicit ask.

Two internal planning docs — `AIE101_Repo_Setup_Spec.md` and `IMPLEMENTATION_PLAN.md` — live in the repo root but are **gitignored** (local-only). They predate the 2026-12 strategic realignment and are **historical**: where they conflict with this file, this file wins.

## Strategic boundary (2026-12 realignment) — hard rules

1. **This repo is website + articles only.** No BlackDog.ai product development here; no new standalone teaching/experiment engineering projects; engineering source, experiments, benchmarks and repro commands belong in the BlackDog.ai repo (no submodules, no cross-repo runtime deps, no competing engineering spec here).
2. **Never copy BlackDog.ai source into this repo.** Articles about BlackDog.ai must link real, existing URLs (repo / source path / commit SHA / release tag). If it cannot be linked, it cannot be claimed; link Roadmap entries for anything not yet built — never invent source paths.
3. **planned ≠ published.** `site/src/data/seasons.ts` is the single source for Season/Sprint data; candidate article titles and `Planned` statuses flip only when a real post ships (`postSlug` set). No fabricated experiment data, demos, or unshipped features on any page.
4. **Article canon**: Problem → Research → Hypothesis → Implementation → Experiment → Results → Trade-offs → Release. Section headings may flex; the discipline does not — problems before tech, facts separated from inference, plans separated from shipped work.
5. **Published articles are immutable.** Never change a published article's URL, body, or data; corrections and strategy updates go in as dated appended editor's notes only (see the manifesto's 2026-12-08 note for the form).
6. **The design-system rules below apply absolutely** to every new block, page, or component.
7. **Old `code/` lives only at tag `archive/pre-blackdog-2026-12`** (Q3 notebook + sprint scaffold; the owner pushes the tag). Never resurrect it into the worktree; link it only via the tag-pinned GitHub URLs in the README's 历史归档 section.

## Repository layout

- `site/` — the Astro site (all site work happens here). `site/src/data/seasons.ts` holds the Season/Sprint roadmap consumed by the homepage flagship block and `/roadmap/`.
- `tools/content-sync/` — the Obsidian-vault → site copy script (see Content pipeline).
- `docs/` — design-system spec and the pre-public checklist. `docs/phase-f-distribution-spec.md` and `docs/superpowers/` are gitignored (local-only internal planning).
- `design-system/` — authoritative brand source, **gitignored (local-only)**; the tracked copy is `site/public/design-system/` (see below).

## Commands

The site lives in `site/`. Run everything from there:

```bash
cd site
npm install
npm run dev       # local dev server
npm run build     # astro build → site/dist/client/ (Vercel adapter), pagefind index → dist/pagefind/
npm run preview   # serve the built output
```

There is no test suite yet — `npm run build` is the verification gate (it type-checks frontmatter schemas and fails on broken image paths). Astro 5, static output, zero-JS by default.

**Site search is Pagefind**: the index only exists in the built output (`dist/pagefind/`, indexing pages under `dist/client/`), so search in `astro dev` degrades to a one-line notice by design. `SearchDialog.astro` lazy-loads the Pagefind UI on first open and re-skins it with Grape tokens via `--pagefind-ui-*` custom properties.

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

A fourth case exists for third-party widgets that inject DOM at runtime, where Astro's scoped
`<style>` cannot reach: `site/src/styles/twikoo-grape.css`, a plain global sheet imported by the
component that owns the widget, with every selector anchored under the widget's root id.

### Comments (Twikoo) — the data lives outside this repo

Article comments are Twikoo, and **both halves are self-hosted**:

- **Frontend**: `site/public/vendor/twikoo-1.7.15.all.min.js`, committed (~1MB). Version in the
  filename — upgrading means dropping in a new file and bumping the reference in
  `Comments.astro`, which also busts caches for free. Self-hosted for the same reason as the
  fonts: no runtime third-party domain, and mainland CDN reachability is not left to chance.
  It is ~267KB gzipped, so `Comments.astro` only fetches it once an `IntersectionObserver` says
  the reader is near the comment area — do not turn this into an eager `<script src>`.
- **Backend**: a *separate* Vercel project, `my-twikoo` (`prj_XnGGi2h4sFs4DVb1BY7hB9pghiNV`),
  built from the private repo `shuheng-mo/my-twikoo`, backed by its **own MongoDB Atlas cluster**
  via that project's `MONGODB_URI`. **Comment data is not in this repo and not in the site's
  Upstash store** — the admin entry point is the gear icon Twikoo renders in its own footer.
  If comments ever go blank, check that backend first: a free Atlas cluster has already been
  reclaimed once for inactivity (Dec 2025 → Jul 2026), which kills every event at connect time
  while the Vercel function itself still reports READY. Atlas auto-pauses a Free cluster after
  **30 days with no connections**; to keep that clock from ever expiring,
  `site/src/pages/api/twikoo-keepalive.ts` is invoked weekly by a Vercel Cron
  (`site/vercel.json`) — one `GET_CONFIG` call is enough DB activity to reset it, and a
  non-2xx run doubles as a dead-backend alarm in the Vercel dashboard.
- **The endpoint the site talks to is `https://twikoo.aie101.shuheng-mo.com/`, not the raw
  `*.vercel.app` URL** — vercel.app is blocked/degraded in mainland China, and since
  `Comments.astro` health-probes the backend before init, mainland visitors without a proxy
  got the 「评论服务暂时不可用」 fallback (Aug 2026 incident). The subdomain is a Cloudflare
  CNAME → the project-specific value Vercel's Domains panel assigns
  (`<hash>.vercel-dns-017.com` — Vercel's newer per-project DNS; the legacy
  `cname.vercel-dns.com` still works but the panel won't verify without its exact value),
  **DNS only / grey cloud**, same rules as the main domain; the domain is attached to the
  `my-twikoo` Vercel project.

`PUBLIC_TWIKOO_ENV_ID` (in `.env.example`) overrides the endpoint for preview builds; it is a
public URL inlined into static HTML, **not** a secret. Empty falls back to the hardcoded
production endpoint in `Comments.astro`. Every failure path — script 404, init throw, rejected
promise — degrades to a one-line notice, never a blocked article.

### Content pipeline

- Articles are Astro content-collection entries: `site/src/content/posts/**/*.md`, schema in `site/src/content.config.ts` (Astro 5 `glob()` loader). Frontmatter carries engineering-flavored metadata (`series`, `issue`, `latin`) that the templates render as brand texture (e.g. gold `#6`). Optional `resources: [{kind, label, url}]` renders the 相关工程资源 block after the body — BlackDog.ai coverage uses it to link real repo/source/release entries (rule 2 above). `draft: true` is respected by `getStaticPaths` — drafts never emit a page.
- **Routing is by tag, not by directory**: `tags: [sprint]` → `/roadmap/` (Season articles of the 01 Build in Public line — BlackDog.ai coverage; the Season plan itself renders from `seasons.ts`, published posts append below), `tags: [report]` → `/reports/` (quarterly JD analysis + industry research). Both lists build themselves via `taggedPosts()` in `site/src/lib/posts.ts` — adding an article needs no code change. A tag typo is *not* an error; the article just appears in neither list.
- **One directory per article — `posts/<slug>/index.md` with its images alongside**, referenced relatively (`![](./diagram.png)`). Astro then optimizes them (webp, hashed, width/height injected) and **fails the build on a broken path**. The older flat `posts/<slug>.md` resolves to the same URL and still works, but new articles use the directory form. Do not put article images in `public/` — that skips optimization and turns a typo into a silent 404.
- `cover` (optional, `image()`-validated) feeds the **social/OG card only** — it is not rendered in the article body. Without it, sharing falls back to `site/public/og-default.png`. OG/Twitter meta live in `BaseLayout.astro`; `Astro.site` must stay set or the absolute URLs they emit break.
- **Obsidian vault is the single source of truth for article content.** Final drafts are copied in by **`tools/content-sync/sync.py`** (stdlib-only Python; see its README), which converts `![[embeds]]`, `[[links]]` and `cover:` wikilinks, and copies attachments. Run it with `--dry-run` first, then `npm run build`. Do NOT set up a symlink or live-sync between the vault and this repo (avoids two systems watching one file).

### Runtime bits: view/like counters

`output: 'static'` in `astro.config.mjs`; the Vercel adapter (`@astrojs/vercel`) exists only so
`site/src/pages/api/{view,like,post-stats}.ts` (`export const prerender = false`) run on-demand as
serverless functions. They hit **Upstash Redis over REST** (`site/src/lib/redis.ts`) — no persistent
socket, so cold starts are fine. Credentials accept both naming schemes: the Vercel×Upstash
integration's `KV_REST_API_URL` / `KV_REST_API_TOKEN` and Upstash-native `UPSTASH_REDIS_REST_URL` /
`UPSTASH_REDIS_REST_TOKEN`. Slugs are validated against `^[a-z0-9-]+$` (≤128 chars) before being
interpolated into Redis keys. If the env vars are unset, the API returns 5xx and the UI
(`PostStats.astro`) degrades to a `—` placeholder — reading is never blocked.

## Brand design system — non-negotiable rules

Any UI work must obey these (from the "AIE101 Design System" brief, `docs/design-system-spec.md`). Violating them is a real regression, not a style nit:

- **Single-family "Grape" violet only** (hue ~258–268°). Layer by lightness/saturation, never jump to blue or pink. **Two themes share this one family**: dark "nightfall" (default) and light "snowfield" (`:root[data-theme="light"]` in `tokens/colors.css` — only semantic aliases are overridden, the ramp is untouched; mirrored in `colors.json`'s `light-theme` block). Theme is set pre-paint by an inline script in `BaseLayout.astro` (localStorage key `aie101-theme` → OS preference → dark) and flipped by the header toggle in `SiteHeader.astro`. Bright accents only for titles/marks: gold `#e7b64b` (dark) / `#c8952b` (light), paper `#f4f1fb`, same-family violet `#c4a8ff`. The atmospheric scenery: **a rolling mountain range along the bottom with one tall irregular faceted snow peak rising in front of it (both themes)**; the dark theme adds the night sky — glowing crescent moon + polaris (4-point sparkle) anchored in the hero's right half + a 12-point star field + aurora breath. All zero-JS layers in `site.css` under `.scene`.
- **Restraint over decoration**: 1px hairlines, **right angles (`--radius: 0`)**, aligned grid. Gradients set mood; type carries information.
- **No** cartoon illustrations, hand-drawn labels, rounded+shadow "candy" UI, or **emoji**. Icons = minimal line art / abstract tech diagrams only.
- Fonts: Space Grotesk (Latin/numbers, self-hosted variable), Noto Sans SC (Chinese, 900 for titles), JetBrains Mono (code/labels). All self-hosted under the served `design-system/fonts/`.
- **Logotype is a faceted geometric SVG wordmark, NOT a font** (`logotype/aie101-wordmark-final.svg`; `aie101-icon-a1.svg` is the ≤32px derivative). **The "A1 = AI" reading is the brand's core idea, not a deprecated one**: the site header (`SiteHeader.astro`) inlines the wordmark so that at rest only the two gold letters show — A·1, which reads as "AI" (identical to `aie101-icon-a1.svg`, whose tail 1 carries the same `translate(-806,0)` rest position) — and on hover/focus it unfolds into the full AIE101. Pure CSS, zero JS; `prefers-reduced-motion` shows the full wordmark. Keep both states driven by this same artwork.

## Token discipline

- `design-system/tokens/*.css` are the human-facing tokens; `colors.json` / `typography.json` are the machine-readable mirror.
- **HSL annotations must be computed from hex, never hand-written** (this project has a documented history of comment hue drifting from the actual value). When adding/changing a color, compute HSL programmatically (Python `colorsys`) and write the computed value into both the CSS comment and `colors.json`. `colors.json`'s HSL is authoritative-by-computation.

## Fonts: self-hosted WOFF2

All fonts are served as **WOFF2** (`design-system/fonts/*.woff2`) — roughly half the TTF size, universally supported. `NotoSansSC-Variable.woff2` (~2MB) is a **GB2312 subset** of the full 17.7MB variable font, covering essentially all modern Chinese prose with the weight axis (100–900) preserved. If a future article needs a glyph outside GB2312, re-subset with an expanded charset (fonttools `pyftsubset --text-file=...`, drop hinting, keep `fvar`), then recompress to WOFF2 (`python -m fontTools.ttLib.woff2 compress`, needs the `brotli` package). The hero-critical variable fonts are preloaded in `BaseLayout.astro`. **Do not commit a single file over 5MB** — pause and ask (`.gitignore` § 4.3 rationale).

## Security / git hygiene

- Secrets never enter git history — not even "commit then delete" (history keeps it). The site's **only runtime secrets** are the Upstash Redis REST credentials (either the `KV_REST_API_*` or `UPSTASH_REDIS_REST_*` naming, see above). They are registered by name in `.env.example`; real values go in `.env.local` (gitignored) or Vercel's env panel — never in git.
- A **local gitleaks pre-commit hook** (`.git/hooks/pre-commit`) blocks staged secrets (config: `.gitleaks.toml`). It is NOT in the repo — after a fresh clone, reinstall: `brew install gitleaks` and re-add the hook. It substitutes for GitHub Push Protection, which is unavailable on the free private repo (enable it once the repo goes Public).
- `.gitignore` is intentionally detailed (large design intermediates, `*standalone*.html`, `.vercel/`, local-only planning docs, `/design-system/`, etc.) — extend it rather than replacing with a generic template.
- Deployment target is Vercel + custom domain `aie101.shuheng-mo.com` via Cloudflare CNAME (**DNS only / grey cloud**; never Cloudflare Tunnel; if ever Proxied, SSL/TLS must be Full/Full-strict).
- Before any Private → Public switch, work through `docs/pre-public-checklist.md`.
