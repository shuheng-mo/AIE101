import type { APIRoute } from 'astro';
import { getRedis, isValidSlug, viewsKey } from '../../lib/redis';

export const prerender = false;

const json = (data: unknown, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
  });

// POST /api/view { slug } → { views }  (client dedupes per-browser-per-day)
export const POST: APIRoute = async ({ request }) => {
  let slug: unknown;
  try {
    ({ slug } = await request.json());
  } catch {
    return json({ error: 'invalid body' }, 400);
  }
  if (!isValidSlug(slug)) return json({ error: 'invalid slug' }, 400);
  try {
    const views = await getRedis().incr(viewsKey(slug));
    return json({ views });
  } catch {
    return json({}, 500);
  }
};
