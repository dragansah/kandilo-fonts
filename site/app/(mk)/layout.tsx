import '../globals.css';
import type { Metadata } from 'next';
import { mk } from '@/content/mk';
import { metadataFor } from '@/lib/metadata';
import { kandilo, kandiloSans } from '../fonts';

export { viewport } from '@/lib/metadata';
export const metadata: Metadata = metadataFor(mk);

// Root layout for the Macedonian page; each language has its own so <html lang> is right.
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="mk" className={`${kandilo.variable} ${kandiloSans.variable}`} data-scroll-behavior="smooth">
      <body>{children}</body>
    </html>
  );
}
