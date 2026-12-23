import type { MetadataRoute } from 'next';
import { SITE_URL } from '@/lib/site';

// sitemap.xml: the two language versions of the page, with the same hreflang links the pages carry,
// x-default included. robots.txt points to it once LIVE is true.
export const dynamic = 'force-static';

export default function sitemap(): MetadataRoute.Sitemap {
  const languages = { mk: `${SITE_URL}/`, en: `${SITE_URL}/en/`, 'x-default': `${SITE_URL}/` };
  return [
    { url: `${SITE_URL}/`, alternates: { languages } },
    { url: `${SITE_URL}/en/`, alternates: { languages } },
  ];
}
