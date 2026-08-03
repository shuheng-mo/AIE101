#!/usr/bin/env python3
"""Copy a finished article from the Obsidian vault into the Astro site.

The vault is the source of truth (AGENTS.md); this script performs the manual
copy step it describes, translating Obsidian-only syntax that Astro cannot read:

    ![[diagram.png]]            ->  ![](./diagram.png)          + file copied
    ![[diagram.png|结构图]]      ->  ![结构图](./diagram.png)     + file copied
    ![](attachments/x.png)      ->  ![](./x.png)                + file copied
    [[另一篇文章]]                ->  [另一篇文章](/posts/<slug>/) if published
                                     plain text otherwise (with a warning)

Output layout is one directory per article, which is what content.config.ts
documents:

    site/src/content/posts/<slug>/index.md
    site/src/content/posts/<slug>/diagram.png

Deliberately stdlib-only — no install step, no lockfile, nothing to keep in sync
with the site's npm tree.

Usage:
    python3 tools/content-sync/sync.py <note.md> [<note.md> ...] [options]

    --vault PATH   Vault root, or $AIE101_VAULT. Needed to resolve [[embeds]],
                   which Obsidian looks up across the whole vault by filename.
    --slug SLUG    Output slug (single-note runs only). Defaults to the note
                   filename; required when that filename is not URL-safe.
    --dry-run      Report what would happen; write nothing.
    --force        Overwrite an existing article directory.

Run with no arguments for this help.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
POSTS_DIR = REPO_ROOT / "site" / "src" / "content" / "posts"

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".avif", ".svg"}
# Obsidian hides these dirs; indexing them would shadow real attachments.
SKIP_DIRS = {".obsidian", ".trash", ".git", "node_modules"}

EMBED_RE = re.compile(r"!\[\[([^\[\]]+)\]\]")
LINK_RE = re.compile(r"(?<!!)\[\[([^\[\]]+)\]\]")
MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(\s+\"[^\"]*\")?\)")
FENCE_RE = re.compile(r"^(\s*)(```+|~~~+)")


class Warn:
    """Collects non-fatal problems so one run reports them all at the end."""

    def __init__(self) -> None:
        self.items: list[str] = []

    def __call__(self, msg: str) -> None:
        self.items.append(msg)


# --------------------------------------------------------------------------
# vault index
# --------------------------------------------------------------------------

def index_vault(vault: Path) -> dict[str, list[Path]]:
    """Map every vault file to its basename, the way Obsidian resolves embeds.

    Obsidian's default "shortest path when possible" means `![[a.png]]` matches
    any file named a.png anywhere in the vault. Collisions are real, so keep
    every candidate and let the caller warn.
    """
    index: dict[str, list[Path]] = {}
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            index.setdefault(name, []).append(Path(root) / name)
            stem = Path(name).stem
            if stem != name:
                index.setdefault(stem, []).append(Path(root) / name)
    return index


def resolve_asset(target: str, note: Path, vault: Path | None,
                  index: dict[str, list[Path]], warn: Warn) -> Path | None:
    """Find the file an embed/link refers to: note-relative first, then vault."""
    target = target.strip()
    # A path relative to the note itself always wins — it is unambiguous.
    direct = (note.parent / target).resolve()
    if direct.is_file():
        return direct
    if vault is not None:
        rel = (vault / target).resolve()
        if rel.is_file():
            return rel
    hits = index.get(Path(target).name) or index.get(target) or []
    if not hits:
        return None
    if len(hits) > 1:
        shown = ", ".join(str(h.relative_to(vault)) for h in hits[:3]) if vault else ""
        warn(f"'{target}' matches {len(hits)} vault files ({shown}…); used the first")
    return hits[0]


# --------------------------------------------------------------------------
# published-slug lookup (for [[note]] -> /posts/<slug>/)
# --------------------------------------------------------------------------

def published_slugs() -> dict[str, str]:
    """Map both slug and article title to slug, for resolving internal links."""
    out: dict[str, str] = {}
    if not POSTS_DIR.is_dir():
        return out
    for md in list(POSTS_DIR.glob("*.md")) + list(POSTS_DIR.glob("*/index.md")):
        slug = md.parent.name if md.name == "index.md" else md.stem
        out[slug] = slug
        title = read_frontmatter_value(md.read_text(encoding="utf-8"), "title")
        if title:
            out[title] = slug
    return out


def read_frontmatter_value(text: str, key: str) -> str | None:
    fm = split_frontmatter(text)[0]
    if fm is None:
        return None
    for line in fm.splitlines():
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip().strip("\"'") or None
    return None


def split_frontmatter(text: str) -> tuple[str | None, str]:
    """Return (frontmatter_without_fences, body). Frontmatter is left as text —
    parsing YAML would mean a dependency, and we only need to touch `cover`."""
    if not text.startswith("---"):
        return None, text
    end = text.find("\n---", 3)
    if end == -1:
        return None, text
    fm = text[text.find("\n") + 1:end]
    rest = text[end + len("\n---"):]
    return fm, rest.lstrip("\n") if rest.startswith("\n") else rest


# --------------------------------------------------------------------------
# body transforms
# --------------------------------------------------------------------------

def split_code_segments(body: str) -> list[tuple[bool, str]]:
    """Split into (is_code, chunk) so transforms never rewrite fenced blocks.

    A `![[...]]` inside a ``` block is sample text, not an embed.
    """
    segments: list[tuple[bool, str]] = []
    buf: list[str] = []
    fence: str | None = None
    for line in body.splitlines(keepends=True):
        m = FENCE_RE.match(line)
        if fence is None and m:
            if buf:
                segments.append((False, "".join(buf)))
                buf = []
            fence = m.group(2)[0] * 3
            buf.append(line)
        elif fence is not None and m and m.group(2).startswith(fence):
            buf.append(line)
            segments.append((True, "".join(buf)))
            buf = []
            fence = None
        else:
            buf.append(line)
    if buf:
        segments.append((fence is not None, "".join(buf)))
    return segments


def protect_inline_code(chunk: str) -> tuple[str, list[str]]:
    """Stash `inline code` spans behind placeholders during transformation."""
    stash: list[str] = []

    def hide(m: re.Match[str]) -> str:
        stash.append(m.group(0))
        return f"\x00CODE{len(stash) - 1}\x00"

    return re.sub(r"`[^`\n]+`", hide, chunk), stash


def restore_inline_code(chunk: str, stash: list[str]) -> str:
    for i, original in enumerate(stash):
        chunk = chunk.replace(f"\x00CODE{i}\x00", original)
    return chunk


class Transformer:
    def __init__(self, note: Path, vault: Path | None, index: dict[str, list[Path]],
                 slugs: dict[str, str], warn: Warn) -> None:
        self.note, self.vault, self.index, self.slugs, self.warn = note, vault, index, slugs, warn
        self.assets: dict[str, Path] = {}   # output filename -> source path

    def claim_asset(self, src: Path) -> str:
        """Reserve an output filename for `src`, de-duplicating collisions."""
        for name, existing in self.assets.items():
            if existing == src:
                return name
        name = src.name
        if name in self.assets:
            stem, ext = Path(name).stem, Path(name).suffix
            n = 2
            while f"{stem}-{n}{ext}" in self.assets:
                n += 1
            name = f"{stem}-{n}{ext}"
        self.assets[name] = src
        return name

    def _embed(self, m: re.Match[str]) -> str:
        raw = m.group(1)
        parts = [p.strip() for p in raw.split("|")]
        target = parts[0]
        # Obsidian uses |200 as a width hint; markdown has no equivalent, and an
        # alt of "200" would be worse than none.
        extras = [p for p in parts[1:] if not p.isdigit()]
        alt = extras[0] if extras else ""
        target_noanchor = target.split("#")[0].strip()

        if not Path(target_noanchor).suffix:
            self.warn(f"note transclusion ![[{raw}]] cannot be converted — inline it manually")
            return m.group(0)

        src = resolve_asset(target_noanchor, self.note, self.vault, self.index, self.warn)
        if src is None:
            self.warn(f"embed ![[{raw}]] — file not found in vault; left as-is")
            return m.group(0)

        name = self.claim_asset(src)
        if src.suffix.lower() in IMAGE_EXTS:
            return f"![{alt}](./{name})"
        self.warn(f"![[{raw}]] is not an image; copied and linked instead of embedded")
        return f"[{alt or name}](./{name})"

    def _link(self, m: re.Match[str]) -> str:
        raw = m.group(1)
        parts = [p.strip() for p in raw.split("|")]
        target, display = parts[0], (parts[1] if len(parts) > 1 else None)
        target_base, _, anchor = target.partition("#")
        target_base = target_base.strip()
        label = display or (target if not anchor else target_base)

        slug = self.slugs.get(target_base) or self.slugs.get(Path(target_base).stem)
        if slug:
            frag = f"#{anchor.strip().replace(' ', '-').lower()}" if anchor else ""
            return f"[{label}](/posts/{slug}/{frag})"
        self.warn(f"[[{raw}]] has no published counterpart — flattened to plain text")
        return label

    def _md_image(self, m: re.Match[str]) -> str:
        alt, path, title = m.group(1), m.group(2), m.group(3) or ""
        if re.match(r"^(https?:)?//", path) or path.startswith("data:"):
            return m.group(0)
        src = resolve_asset(path, self.note, self.vault, self.index, self.warn)
        if src is None:
            self.warn(f"image ![]({path}) — file not found; left as-is")
            return m.group(0)
        return f"![{alt}](./{self.claim_asset(src)}{title})"

    def run(self, body: str) -> str:
        out: list[str] = []
        for is_code, chunk in split_code_segments(body):
            if is_code:
                out.append(chunk)
                continue
            chunk, stash = protect_inline_code(chunk)
            chunk = EMBED_RE.sub(self._embed, chunk)
            chunk = MD_IMAGE_RE.sub(self._md_image, chunk)
            chunk = LINK_RE.sub(self._link, chunk)
            out.append(restore_inline_code(chunk, stash))
        return "".join(out)

    def rewrite_cover(self, fm: str) -> str:
        """`cover: [[x.png]]` / `cover: x.png` -> `cover: ./x.png` (+ copy)."""
        def repl(m: re.Match[str]) -> str:
            value = m.group(2).strip().strip("\"'")
            value = value.removeprefix("[[").removesuffix("]]").split("|")[0].strip()
            if not value or value.startswith("./"):
                return m.group(0)
            src = resolve_asset(value, self.note, self.vault, self.index, self.warn)
            if src is None:
                self.warn(f"cover '{value}' not found in vault; left as-is")
                return m.group(0)
            return f"{m.group(1)}./{self.claim_asset(src)}"

        return re.sub(r"^(\s*cover:\s*)(.+)$", repl, fm, flags=re.MULTILINE)


# --------------------------------------------------------------------------
# driver
# --------------------------------------------------------------------------

def derive_slug(note: Path) -> str:
    slug = note.stem.strip().lower().replace(" ", "-")
    return re.sub(r"[^a-z0-9._-]", "", slug)


def sync_note(note: Path, slug: str, vault: Path | None, index, slugs,
              dry_run: bool, force: bool) -> bool:
    warn = Warn()
    text = note.read_text(encoding="utf-8")
    fm, body = split_frontmatter(text)
    if fm is None:
        print(f"  ✗ {note.name}: no YAML frontmatter — the collection schema requires it")
        return False

    tf = Transformer(note, vault, index, slugs, warn)
    new_body = tf.run(body)
    new_fm = tf.rewrite_cover(fm)
    out_dir = POSTS_DIR / slug

    if out_dir.exists() and not force and not dry_run:
        print(f"  ✗ {slug}/ already exists — pass --force to overwrite")
        return False

    print(f"  → {slug}/index.md" + ("  [dry-run]" if dry_run else ""))
    for name, src in tf.assets.items():
        rel = src.relative_to(vault) if vault and vault in src.parents else src
        print(f"     + {name}  ←  {rel}")
    for w in warn.items:
        print(f"     ! {w}")

    if dry_run:
        return True

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.md").write_text(f"---\n{new_fm}\n---\n\n{new_body.lstrip()}", encoding="utf-8")
    for name, src in tf.assets.items():
        shutil.copy2(src, out_dir / name)
    return True


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Copy an article from the Obsidian vault into site/src/content/posts/.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Set $AIE101_VAULT to avoid passing --vault every time.",
    )
    ap.add_argument("notes", nargs="*", type=Path, help="markdown note(s) in the vault")
    ap.add_argument("--vault", type=Path, default=os.environ.get("AIE101_VAULT"))
    ap.add_argument("--slug", help="output slug (single note only)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="overwrite an existing article dir")
    args = ap.parse_args()

    if not args.notes:
        ap.print_help()
        return 0
    if args.slug and len(args.notes) > 1:
        print("--slug applies to a single note only", file=sys.stderr)
        return 2

    vault = args.vault.expanduser().resolve() if args.vault else None
    if vault and not vault.is_dir():
        print(f"vault not found: {vault}", file=sys.stderr)
        return 2
    if vault is None:
        print("! no --vault/$AIE101_VAULT — [[embeds]] resolve note-relative only")

    index = index_vault(vault) if vault else {}
    slugs = published_slugs()
    ok = True
    for note in args.notes:
        note = note.expanduser().resolve()
        if not note.is_file():
            print(f"  ✗ {note}: not found")
            ok = False
            continue
        slug = args.slug or derive_slug(note)
        if not slug or not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", slug):
            print(f"  ✗ {note.name}: cannot derive a URL-safe slug — pass --slug")
            ok = False
            continue
        print(f"{note.name}")
        ok &= sync_note(note, slug, vault, index, slugs, args.dry_run, args.force)

    print("\nNext: cd site && npm run build   # image paths are validated there")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
