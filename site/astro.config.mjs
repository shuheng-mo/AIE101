// @ts-check
import { defineConfig } from 'astro/config';
import vercel from '@astrojs/vercel';

// AIE101 — content-driven static site. Zero-JS by default (spec §1.1);
// Islands (React/Vue) can be added later only where interaction is needed.
//
// output stays 'static': every page prerenders to HTML as before. The Vercel
// adapter only exists so the post-stats endpoints under src/pages/api/ — which
// set `export const prerender = false` — run on-demand as serverless functions.
export default defineConfig({
  site: 'https://aie101.shuheng-mo.com',
  output: 'static',
  adapter: vercel(),
});
