import type { APIRoute } from 'astro';
import { getRedis, isValidSlug, viewsKey, likesKey } from '../../lib/redis';

// On-demand: reads live from Redis, so it must not be prerendered.
export const prerender = false;

const json = (data: unknown, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
  });

// GET /api/post-stats?slug=<id> → { views, likes }
export const GET: APIRoute = async ({ url }) => {
  const slug = url.searchParams.get('slug');
  if (!isValidSlug(slug)) return json({ error: 'invalid slug' }, 400);
  try {
    const [views, likes] = await getRedis().mget<[number | null, number | null]>(
      viewsKey(slug),
      likesKey(slug),
    );
    return json({ views: views ?? 0, likes: likes ?? 0 });
  } catch {
    return json({}, 500);
  }
};
