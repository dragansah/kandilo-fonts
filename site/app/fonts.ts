import localFont from 'next/font/local';

// Kandilo itself (copied in by scripts/sync-fonts.mjs): variable weight 200-900 and optical size 8-60.
// The browser picks the optical size from the font size by itself (font-optical-sizing: auto).
export const kandilo = localFont({
  src: [
    { path: './fonts/Kandilo-Roman.woff2', weight: '200 900', style: 'normal' },
    { path: './fonts/Kandilo-Italic.woff2', weight: '200 900', style: 'italic' },
  ],
  variable: '--font-kandilo',
  display: 'swap',
  fallback: ['Georgia', 'Times New Roman', 'serif'],
  adjustFontFallback: 'Times New Roman',
});
