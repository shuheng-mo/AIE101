import type { APIRoute } from 'astro';

// On-demand: its whole point is to run as a function, invoked by Vercel Cron.
export const prerender = false;

// Weekly keep-alive for the Twikoo backend's MongoDB Atlas Free (M0) cluster.
// Atlas auto-pauses a Free cluster after 30 days with no connections, and a
// paused cluster rejects every Twikoo event at connect time — that is exactly
// how all comments went blank Dec 2025 → Jul 2026 while the Vercel function
// itself still reported READY. Twikoo's GET_CONFIG reads its config from the
// database, so one POST a week keeps the idle clock from ever reaching 30
// days. The endpoint is public (same one the article pages call), so this
// route needs no secret and no auth — worst case a stranger pings it and the
// database stays awake, which is the goal anyway.
//
// Schedule lives in site/vercel.json (`crons`). Hobby plan note: cron only
// fires on the production deployment.
const envId = import.meta.env.PUBLIC_TWIKOO_ENV_ID ?? 'https://twikoo.aie101.shuheng-mo.com/';

// GET /api/twikoo-keepalive → 200 "ok" when the backend answers, 502 otherwise
// (Vercel flags non-2xx cron runs as failed in the dashboard, which doubles as
// a dead-backend alarm).
export const GET: APIRoute = async () => {
  try {
    const r = await fetch(envId, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ event: 'GET_CONFIG' }),
    });
    const d = await r.json().catch(() => null);
    if (!r.ok || d?.code !== 0) {
      return new Response(`twikoo unhealthy: HTTP ${r.status}`, { status: 502 });
    }
    return new Response('ok');
  } catch {
    return new Response('twikoo unreachable', { status: 502 });
  }
};
