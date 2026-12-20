import type { Metadata, Viewport } from 'next';
import type { Dict } from '@/content/types';
import { LIVE, RELEASE, SITE_URL } from './site';

export const viewport: Viewport = { themeColor: '#17120d' };

// Title, description, language alternates and share card for one language version of the page.
export function metadataFor(t: Dict): Metadata {
  const path = t.lang === 'mk' ? '/' : '/en/';
  const image = `/share-${t.lang}.png`;
  return {
    metadataBase: new URL(SITE_URL),
    title: t.meta.title,
    description: t.meta.description,
    authors: [{ name: t.author.name, url: RELEASE.authorUrl }],
    alternates: { canonical: path, languages: { mk: '/', en: '/en/', 'x-default': '/' } },
    // Search engines stay out until LIVE is true in lib/site.ts.
    robots: LIVE ? undefined : { index: false, follow: false },
    icons: { icon: [{ url: '/icon.svg', type: 'image/svg+xml' }], apple: '/apple-touch-icon.png' },
    openGraph: {
      type: 'website',
      siteName: t.brand,
      locale: t.lang === 'mk' ? 'mk_MK' : 'en_GB',
      url: path,
      title: t.meta.title,
      description: t.meta.description,
      images: [{ url: image, width: 1200, height: 630, alt: t.meta.ogAlt }],
    },
    twitter: { card: 'summary_large_image', title: t.meta.title, description: t.meta.description, images: [image] },
  };
}
