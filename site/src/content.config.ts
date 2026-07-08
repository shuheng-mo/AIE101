import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

// Articles are the final, copied-in Markdown from the Obsidian vault
// (spec §6 — vault is the source of truth; this is the published copy).
const posts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posts' }),
  schema: z.object({
    title: z.string(),
    // engineering-flavoured metadata is part of the brand texture (spec/readme)
    series: z.string().optional(),   // e.g. "C++高性能101"
    issue: z.number().optional(),    // e.g. 6  → rendered as #6
    latin: z.string().optional(),    // Latin/number display line, e.g. "C++"
    date: z.coerce.date(),
    summary: z.string(),
    // tags drive routing/grouping: a post tagged "sprint" is a roadmap sprint
    // and auto-renders in the roadmap list (see pages/roadmap.astro).
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

export const collections = { posts };
