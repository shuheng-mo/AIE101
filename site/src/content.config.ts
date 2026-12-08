import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// Articles are the final, copied-in Markdown from the Obsidian vault
// (spec §6 — vault is the source of truth; this is the published copy).
//
// Layout: one directory per article — `posts/<slug>/index.md` with its images
// alongside it, referenced relatively (`![](./diagram.png)`). Astro's image
// pipeline then optimises them and fails the build on a broken path. The flat
// `posts/<slug>.md` form still resolves to the same URL, so old files keep
// working; new articles should use the directory form. tools/content-sync
// produces this layout from the vault.
const posts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posts' }),
  // `image()` validates the path at build time and returns ImageMetadata
  // (src + width/height), which is what OG tags and <Image /> need.
  schema: ({ image }) => z.object({
    title: z.string(),
    // engineering-flavoured metadata is part of the brand texture (spec/readme)
    series: z.string().optional(),   // e.g. "C++高性能101"
    issue: z.number().optional(),    // e.g. 6  → rendered as #6
    latin: z.string().optional(),    // Latin/number display line, e.g. "C++"
    date: z.coerce.date(),
    summary: z.string(),
    // tags drive routing/grouping: "sprint" → the learning roadmap
    // (pages/roadmap.astro), "report" → the quarterly industry research
    // (pages/reports.astro). Both lists render automatically — see lib/posts.ts.
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
    // Social/OG card image, relative to the article's own directory
    // (`cover: ./cover.png`). Optional — without it, sharing falls back to the
    // site-wide default. Not rendered in the article body; see BaseLayout.
    cover: image().optional(),
    coverAlt: z.string().optional(),
    // Optional "相关工程资源" links rendered after the article body — repo /
    // source / experiment / release / sprint entries. Honesty rule (AGENTS.md):
    // only URLs that actually exist; if it cannot be linked, it cannot be claimed.
    resources: z.array(z.object({
      kind: z.enum(['repo', 'source', 'experiment', 'release', 'sprint', 'other']).default('other'),
      label: z.string(),
      url: z.string().url(),
    })).optional(),
  }),
});

export const collections = { posts };
