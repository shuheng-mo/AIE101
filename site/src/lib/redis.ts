import { Redis } from '@upstash/redis';

// Upstash Redis over its REST API — no persistent socket, so it survives the
// stateless cold-starts of Vercel serverless functions. Credentials come from
// the environment (Vercel env panel in prod, .env.local for local dev). We read
// them lazily so a missing var only fails the request that needs Redis, not the
// whole build.
let client: Redis | null = null;

// Read a runtime var from process.env first (that's where Vercel injects
// serverless secrets at request time) and fall back to import.meta.env (local
// `astro dev` loads .env.local there). Accept both the Upstash-native names and
// the Vercel-KV-style names, since the Vercel×Upstash integration may inject
// either depending on how the store is connected.
function env(...keys: string[]): string | undefined {
  for (const k of keys) {
    const v =
      (typeof process !== 'undefined' ? process.env?.[k] : undefined) ??
      import.meta.env[k];
    if (v) return v;
  }
  return undefined;
}

export function getRedis(): Redis {
  if (client) return client;
  const url = env('UPSTASH_REDIS_REST_URL', 'KV_REST_API_URL');
  const token = env('UPSTASH_REDIS_REST_TOKEN', 'KV_REST_API_TOKEN');
  if (!url || !token) {
    throw new Error('Upstash Redis REST url/token not set');
  }
  client = new Redis({ url, token });
  return client;
}

// Post slugs are Astro content ids (e.g. "aie101-000-manifesto"). Whitelisting
// the charset keeps arbitrary strings out of Redis key names — the slug is
// interpolated straight into `views:<slug>` / `likes:<slug>`.
const SLUG_RE = /^[a-z0-9-]+$/;

export function isValidSlug(slug: unknown): slug is string {
  return typeof slug === 'string' && slug.length > 0 && slug.length <= 128 && SLUG_RE.test(slug);
}

export const viewsKey = (slug: string) => `views:${slug}`;
export const likesKey = (slug: string) => `likes:${slug}`;
