import type { APIRoute } from 'astro';
import { getRedis, isValidSlug, likesKey } from '../../lib/redis';

export const prerender = false;

const json = (data: unknown, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
  });

// POST /api/like { slug, liked } → { likes }
//   liked === true  → INCR
//   liked === false → DECR, clamped to a floor of 0
export const POST: APIRoute = async ({ request }) => {
  let slug: unknown;
  let liked: unknown;
  try {
    ({ slug, liked } = await request.json());
  } catch {
    return json({ error: 'invalid body' }, 400);
  }
  if (!isValidSlug(slug)) return json({ error: 'invalid slug' }, 400);
  if (typeof liked !== 'boolean') return json({ error: 'invalid liked' }, 400);
  try {
    const redis = getRedis();
    const key = likesKey(slug);
    if (liked) {
      const likes = await redis.incr(key);
      return json({ likes });
    }
    let likes = await redis.decr(key);
    if (likes < 0) {
      await redis.set(key, 0);
      likes = 0;
    }
    return json({ likes });
  } catch {
    return json({}, 500);
  }
};
