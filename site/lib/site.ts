import release from '@/content/release.json';

// The address the site is served from, for canonical links, the sitemap and share images.
// Since 16 Dec 2026 that is www.kandilo.mk: kandilo.mk redirects to it, and kandilo-delta.vercel.app
// no longer answers. NEXT_PUBLIC_SITE_URL overrides it.
export const SITE_URL =
  process.env.NEXT_PUBLIC_SITE_URL ?? (process.env.VERCEL ? 'https://www.kandilo.mk' : 'http://localhost:8141');

// false keeps search engines out: every page is noindex and robots.txt is closed. Set to true to open the site.
export const LIVE = false;

// The sources, the release files and the Linux packaging.
export const SOURCE_URL = 'https://github.com/dragansah/kandilo-fonts';

// Written by scripts/sync-fonts.mjs from font.toml and the release zip it copies. The author and
// the LinkedIn address come from designer and designer_url in font.toml. zipSha256 is the zip's
// SHA-256, the one GitHub also shows on the release; signature is there once the zip is signed.
export const RELEASE: {
  version: string;
  zip: string;
  zipBytes: number;
  zipSha256: string;
  signature?: { zip: string; key: string; fingerprint: string };
  ofl: string;
  author: string;
  authorUrl: string;
} = release;

// The GitHub release that carries the same zip.
export const RELEASE_URL = `${SOURCE_URL}/releases/tag/v${release.version}`;
