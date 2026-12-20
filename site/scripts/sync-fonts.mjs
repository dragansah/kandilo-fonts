// Copies the built fonts and the release zip from the kandilo/ project into the site. Run it after
// every font build and release (scripts/build.py, scripts/build_sans.py, then
// scripts/make_release.py): `npm run fonts`. The copies are committed, so Vercel builds from this
// folder alone.
//
//   app/fonts/Kandilo-Roman.woff2, Kandilo-Italic.woff2   the web fonts the site itself is set in
//   app/fonts/KandiloSans-Roman.woff2, -Italic.woff2       Kandilo Sans, for its section and the tester
//   public/downloads/kandilo-fonts-<version>.zip           the release zip from ../dist, byte for byte
//   public/downloads/OFL.txt                               the licence, to read online
//   content/release.json                                   version, zip size and author, for the page
//
// The download is the same file as the one on the GitHub release, so its README is written in
// ../scripts/make_release.py.

import fs from 'node:fs';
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
const author = setting('designer');
const authorUrl = setting('designer_url');

const woff2 = [`${ps}[opsz,wght].woff2`, `${ps}-Italic[opsz,wght].woff2`];
// The [sans] table runs to the next line that opens a table; its comments may name other tables.
const sansTable = toml.split(/^\[sans\]\s*$/m)[1]?.split(/^\[/m)[0] ?? '';
const sansPs = sansTable.match(/^ps_name\s*=\s*"([^"]+)"/m)?.[1];
if (!sansPs) throw new Error('font.toml has no ps_name in [sans]');
const sansWoff2 = [`${sansPs}[wght].woff2`, `${sansPs}-Italic[wght].woff2`];
for (const f of [...woff2, ...sansWoff2].map((f) => `webfonts/${f}`).concat('OFL.txt')) {
  if (!fs.existsSync(path.join(fonts, f))) throw new Error(`missing ${f}: build the fonts first (scripts/build.py, scripts/build_sans.py)`);
}

// A zip made before the last font build would ship the old fonts.
const zipName = `kandilo-fonts-${version}.zip`;
const zip = path.join(project, 'dist', zipName);
if (!fs.existsSync(zip)) throw new Error(`missing dist/${zipName}: run scripts/make_release.py first`);
const ttf = path.join(fonts, 'ttf');
const newest = Math.max(...fs.readdirSync(ttf).map((f) => fs.statSync(path.join(ttf, f)).mtimeMs));
if (newest > fs.statSync(zip).mtimeMs) throw new Error(`dist/${zipName} is older than the fonts: run scripts/make_release.py again`);

// The site's own web fonts, under plain names for next/font.
fs.mkdirSync(path.join(site, 'app', 'fonts'), { recursive: true });
fs.copyFileSync(path.join(fonts, 'webfonts', woff2[0]), path.join(site, 'app', 'fonts', 'Kandilo-Roman.woff2'));
fs.copyFileSync(path.join(fonts, 'webfonts', woff2[1]), path.join(site, 'app', 'fonts', 'Kandilo-Italic.woff2'));
fs.copyFileSync(path.join(fonts, 'webfonts', sansWoff2[0]), path.join(site, 'app', 'fonts', 'KandiloSans-Roman.woff2'));
fs.copyFileSync(path.join(fonts, 'webfonts', sansWoff2[1]), path.join(site, 'app', 'fonts', 'KandiloSans-Italic.woff2'));

const downloads = path.join(site, 'public', 'downloads');
fs.rmSync(downloads, { recursive: true, force: true });
fs.mkdirSync(downloads, { recursive: true });
fs.copyFileSync(zip, path.join(downloads, zipName));
fs.copyFileSync(path.join(fonts, 'OFL.txt'), path.join(downloads, 'OFL.txt'));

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
