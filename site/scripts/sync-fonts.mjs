// Copies the built fonts from ../fonts (the kandilo/ project) into the site. Run it after every font
// build: `npm run fonts`. The copies are committed, so Vercel builds from this folder alone.
//
//   app/fonts/Kandilo-Roman.woff2, Kandilo-Italic.woff2   the web fonts the site itself is set in
//   public/downloads/Kandilo-<version>.zip                 TTFs, the MK edition, WOFF2, OFL.txt, README.txt
//   public/downloads/OFL.txt                               the licence, to read online
//   content/release.json                                   version, zip size and author, for the page

import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const site = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const project = path.dirname(site);
const fonts = path.join(project, 'fonts');

const toml = fs.readFileSync(path.join(project, 'font.toml'), 'utf8');
const setting = (key) => {
  const m = toml.match(new RegExp(`^${key}\\s*=\\s*"([^"]+)"`, 'm'));
  if (!m) throw new Error(`font.toml has no ${key}`);
  return m[1];
};
const version = setting('version');
const ps = setting('ps_name');
const suffix = setting('edition_suffix');
const holder = setting('copyright_holder');
const author = setting('designer');
const authorUrl = setting('designer_url');

const ttf = [`${ps}[opsz,wght].ttf`, `${ps}-Italic[opsz,wght].ttf`, `${ps}${suffix}[opsz,wght].ttf`, `${ps}${suffix}-Italic[opsz,wght].ttf`];
const woff2 = [`${ps}[opsz,wght].woff2`, `${ps}-Italic[opsz,wght].woff2`];
for (const f of [...ttf.map((f) => `ttf/${f}`), ...woff2.map((f) => `webfonts/${f}`), 'OFL.txt']) {
  if (!fs.existsSync(path.join(fonts, f))) throw new Error(`missing ${f}: build the fonts first (scripts/build.py)`);
}

// The site's own web fonts, under plain names for next/font.
fs.mkdirSync(path.join(site, 'app', 'fonts'), { recursive: true });
fs.copyFileSync(path.join(fonts, 'webfonts', woff2[0]), path.join(site, 'app', 'fonts', 'Kandilo-Roman.woff2'));
fs.copyFileSync(path.join(fonts, 'webfonts', woff2[1]), path.join(site, 'app', 'fonts', 'Kandilo-Italic.woff2'));

// The download: one folder, zipped with fixed dates so the same fonts give the same zip.
const readme = `Kandilo ${version}

Kandilo / Кандило is a serif typeface with a true Macedonian italic, made from Adobe's
Source Serif 4. Weight 200-900 and optical size 8-60.

By ${author}: ${authorUrl}
Copyright 2026 ${holder} (Macedonian forms). Source Serif 4: copyright 2014 - 2023 Adobe.

ttf/${ttf[0]}, ttf/${ttf[1]}
  The family. The Macedonian italic forms appear when the text is tagged Macedonian:
  lang="mk" on the web, Macedonian as the text language in LibreOffice. Stylistic set 4
  ("Cyrillic: Macedonian alternates") turns them on anywhere.

ttf/${ttf[2]}, ttf/${ttf[3]}
  Kandilo MK, for InDesign, Figma and Word, which cannot tag text as Macedonian. The
  Macedonian forms are the default here.

webfonts/
  WOFF2 files for websites.

OFL.txt
  The licence: SIL Open Font License 1.1.

---

Кандило е серифен фонт со вистински македонски курзив. Во InDesign, Figma и Word
користете го Kandilo MK. На веб означете ја страницата со lang="mk".
Автор: Драган Шахпаски.
`;
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'kandilo-zip-'));
const root = path.join(tmp, `Kandilo-${version}`);
fs.mkdirSync(path.join(root, 'ttf'), { recursive: true });
fs.mkdirSync(path.join(root, 'webfonts'), { recursive: true });
ttf.forEach((f) => fs.copyFileSync(path.join(fonts, 'ttf', f), path.join(root, 'ttf', f)));
woff2.forEach((f) => fs.copyFileSync(path.join(fonts, 'webfonts', f), path.join(root, 'webfonts', f)));
fs.copyFileSync(path.join(fonts, 'OFL.txt'), path.join(root, 'OFL.txt'));
fs.writeFileSync(path.join(root, 'README.txt'), readme);
const fixed = new Date('2026-12-15T00:00:00Z');
const touch = (p) => {
  fs.utimesSync(p, fixed, fixed);
  if (fs.statSync(p).isDirectory()) fs.readdirSync(p).forEach((c) => touch(path.join(p, c)));
};
touch(root);

const downloads = path.join(site, 'public', 'downloads');
fs.rmSync(downloads, { recursive: true, force: true });
fs.mkdirSync(downloads, { recursive: true });
const zipName = `Kandilo-${version}.zip`;
execFileSync('zip', ['-X', '-r', '-q', '-9', path.join(downloads, zipName), `Kandilo-${version}`], {
  cwd: tmp,
  env: { ...process.env, TZ: 'UTC' },
});
fs.copyFileSync(path.join(fonts, 'OFL.txt'), path.join(downloads, 'OFL.txt'));
fs.rmSync(tmp, { recursive: true, force: true });

const release = {
  version,
  zip: `/downloads/${zipName}`,
  zipBytes: fs.statSync(path.join(downloads, zipName)).size,
  ofl: '/downloads/OFL.txt',
  author,
  authorUrl,
};
fs.writeFileSync(path.join(site, 'content', 'release.json'), JSON.stringify(release, null, 2) + '\n');
console.log(`Kandilo ${version}: ${zipName} ${(release.zipBytes / 1e6).toFixed(1)} MB, web fonts in app/fonts/`);
