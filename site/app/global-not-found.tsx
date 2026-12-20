import './globals.css';
import type { Metadata } from 'next';
import { kandilo } from './fonts';

export { viewport } from '@/lib/metadata';

// The site has one root layout per language, so the 404 page is a full document of its own (both languages).
export const metadata: Metadata = {
  title: 'Страницата не постои · Page not found',
  robots: { index: false, follow: false },
  icons: { icon: [{ url: '/icon.svg', type: 'image/svg+xml' }] },
};

export default function GlobalNotFound() {
  return (
    <html lang="mk" className={kandilo.variable}>
      <body>
        <main className="notfound">
          <img src="/mark.svg" alt="" width={40} height={50} />
          <h1>Страницата не постои</h1>
          <p lang="en">This page does not exist.</p>
          <p className="notfound__links">
            <a className="btn btn--flame" href="/">
              Кандило
            </a>
            <a className="btn btn--ghost" href="/en/" lang="en">
              Kandilo in English
            </a>
          </p>
        </main>
      </body>
    </html>
  );
}
