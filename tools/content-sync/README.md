# content-sync

Copies a finished article from the Obsidian vault into the Astro site, converting
the Obsidian-only syntax that Astro cannot read.

The vault stays the single source of truth (see `AGENTS.md`). This script is the
manual copy step — run it when a draft is done. There is deliberately **no
symlink or live sync**: two systems watching one file causes more problems than
it solves.

## Usage

```bash
# one-off
python3 tools/content-sync/sync.py ~/vault/notes/aie101-001-foo.md --vault ~/vault

# set it once instead
export AIE101_VAULT=~/vault
python3 tools/content-sync/sync.py ~/vault/notes/aie101-001-foo.md --dry-run
```

Stdlib-only Python 3 — nothing to install.

| flag | meaning |
|---|---|
| `--vault PATH` | Vault root, or `$AIE101_VAULT`. Needed to resolve `[[embeds]]`, which Obsidian looks up across the whole vault by filename. |
| `--slug SLUG` | Output slug (single-note runs only). Defaults to the note filename; **required** when that filename is not URL-safe — e.g. a Chinese title. |
| `--dry-run` | Report what would happen, write nothing. Run this first. |
| `--force` | Overwrite an existing article directory. |

Always finish with a build — that is where image paths are actually validated:

```bash
cd site && npm run build
```

## Output layout

One directory per article, images alongside the markdown:

```
site/src/content/posts/aie101-001-foo/
├── index.md
├── diagram.png
└── cover.png
```

`posts/<slug>/index.md` and the older flat `posts/<slug>.md` both resolve to
`/posts/<slug>/`, so existing articles keep working. New ones use the directory
form so their images can sit next to them.

## What gets converted

| Obsidian | Astro |
|---|---|
| `![[diagram.png]]` | `![](./diagram.png)` + file copied |
| `![[diagram.png\|架构图]]` | `![架构图](./diagram.png)` + file copied |
| `![[diagram.png\|500]]` | `![](./diagram.png)` — width hints are dropped, not turned into alt text |
| `![](attachments/x.png)` | `![](./x.png)` + file copied |
| `[[另一篇文章]]` | `[另一篇文章](/posts/<slug>/)` when that article is published |
| `[[note#小节\|显示]]` | `[显示](/posts/<slug>/#小节)` |
| `cover: "[[cover.png]]"` | `cover: ./cover.png` + file copied |

Left alone on purpose: fenced code blocks, inline code spans, `http(s)://` and
`data:` image URLs.

## What it warns about instead of guessing

Warnings print as `!` lines and never stop the run — fix them in the vault and
re-run with `--force`.

- **`![[Some Note]]` note transclusion** — no Astro equivalent; left as-is for
  you to inline manually.
- **`[[link]]` with no published counterpart** — flattened to plain text, so a
  reader never meets a dead internal link.
- **Ambiguous embed** — several vault files share the basename; the first is
  used and the collision is reported.
- **Missing file** — reference left untouched so the build fails loudly rather
  than silently shipping a hole.
- **Non-image embed** (PDF etc.) — copied and turned into a plain link.

## Frontmatter

Frontmatter is passed through verbatim apart from `cover`. It must satisfy
`site/src/content.config.ts`, so the note needs at least `title`, `date` and
`summary`. Routing is by tag:

- `tags: [sprint]` → `/roadmap/`（Season 01「Build in Public」系列文章）
- `tags: [report]` → `/reports/`

A tag typo is not an error — the article simply appears in neither list.

`cover` is optional and feeds the social/OG card only; it is not rendered in the
article body. Without it, sharing falls back to `site/public/og-default.png`.
Aim for roughly 1200×630.

## Not handled

Obsidian callouts (`> [!note]`), Dataview blocks, and `%%comments%%` pass through
untouched and will render as literal text. Strip them before syncing.
