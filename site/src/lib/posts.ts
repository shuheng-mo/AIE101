import { getCollection } from 'astro:content';

// Tags drive routing: a post tagged "sprint" lands on /roadmap/, one tagged
// "report" on /reports/. Drop a Markdown file with the right tag into
// src/content/posts/ and it renders automatically — no code change needed.
// Newest issue first, falling back to date when `issue` is absent.
export async function taggedPosts(tag: string) {
  const posts = await getCollection('posts', ({ data }) => !data.draft && data.tags.includes(tag));
  return posts.sort((a, b) => {
    const ai = a.data.issue, bi = b.data.issue;
    if (ai !== undefined && bi !== undefined) return bi - ai;
    return b.data.date.getTime() - a.data.date.getTime();
  });
}
