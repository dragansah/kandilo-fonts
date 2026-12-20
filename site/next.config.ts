import path from 'node:path';
import type { NextConfig } from 'next';

// Static export: `npm run build` writes a plain HTML site to out/. Vercel serves it as it is, and it
// would go on any other static host too. Security headers are in vercel.json, since a static export
// cannot send headers itself.
const nextConfig: NextConfig = {
  output: 'export',
  trailingSlash: true,
  poweredByHeader: false,
  images: { unoptimized: true },
  // There is an unrelated package-lock.json higher up in the workspace; build from this folder.
  turbopack: { root: path.join(__dirname) },
  // One root layout per language (so <html lang> is right), so the 404 page is app/global-not-found.tsx.
  experimental: { globalNotFound: true },
  // Don't let `next dev` write an AGENTS.md here; the bundled docs are in node_modules/next/dist/docs.
  agentRules: false,
};

export default nextConfig;
