import type { MetadataRoute } from 'next';
import { LIVE, SITE_URL } from '@/lib/site';

// Written to out/robots.txt at build time. Closed to crawlers until LIVE in lib/site.ts is true.
export const dynamic = 'force-static';

export default function robots(): MetadataRoute.Robots {
  return LIVE
    ? { rules: { userAgent: '*', allow: '/' }, sitemap: `${SITE_URL}/sitemap.xml` }
    : { rules: { userAgent: '*', disallow: '/' } };
}
