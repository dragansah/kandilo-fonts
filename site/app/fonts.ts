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

// Kandilo Sans, for its own section and the tester's family switch: variable weight 200-900.
// Not preloaded: nothing above the fold is set in it.
export const kandiloSans = localFont({
  src: [
    { path: './fonts/KandiloSans-Roman.woff2', weight: '200 900', style: 'normal' },
    { path: './fonts/KandiloSans-Italic.woff2', weight: '200 900', style: 'italic' },
  ],
  variable: '--font-kandilo-sans',
  display: 'swap',
  preload: false,
  fallback: ['Helvetica Neue', 'Arial', 'sans-serif'],
  adjustFontFallback: 'Arial',
});
