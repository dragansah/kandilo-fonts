// Copies the built fonts and the release zip from the kandilo/ project into the site. Run it after
// every font build and release (scripts/build.py, scripts/build_sans.py, then
// scripts/make_release.py): `npm run fonts`. The copies are committed, so Vercel builds from this
// folder alone.
//
//   app/fonts/Kandilo-Roman.woff2, Kandilo-Italic.woff2   the web fonts the site itself is set in
//   app/fonts/KandiloSans-Roman.woff2, -Italic.woff2       Kandilo Sans, for its section and the tester
//   public/downloads/kandilo-fonts-<version>.zip           the release zip from ../dist, byte for byte
//   public/downloads/OFL.txt                               the licence, to read online
//   public/downloads/kandilo-fonts-<version>.zip.asc       the zip's signature, once the release is signed
//   public/downloads/kandilo-signing-key.asc               the public key that signed it, ../signing-key.asc
//   content/release.json                                   version, zip size, SHA-256, signature and author
//
// The download is the same file as the one on the GitHub release, so its README is written in
// ../scripts/make_release.py.

import { execFileSync } from 'node:child_process';
import crypto from 'node:crypto';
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

const zipSha256 = crypto.createHash('sha256').update(fs.readFileSync(zip)).digest('hex');

// The signature, once the release is signed (../README.md, "Signing a release"). gpgv checks it
// against ../signing-key.asc before anything is copied, so the page never offers a signature that
// fails, and the fingerprint it shows comes from that same key file.
let signature;
const sig = `${zip}.asc`;
if (fs.existsSync(sig)) {
  const keyFile = path.join(project, 'signing-key.asc');
  if (!fs.existsSync(keyFile)) throw new Error(`dist/${zipName}.asc is there but signing-key.asc is missing`);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'kandilo-key-'));
  try {
    const keyring = path.join(tmp, 'key.gpg');
    execFileSync('gpg', ['--batch', '--yes', '--dearmor', '--output', keyring, keyFile]);
    try {
      execFileSync('gpgv', ['--keyring', keyring, sig, zip], { stdio: 'pipe' });
    } catch {
      throw new Error(`dist/${zipName}.asc does not verify against signing-key.asc: sign the zip again`);
    }
    const fpr = execFileSync('gpg', ['--batch', '--with-colons', '--show-keys', keyFile], { encoding: 'utf8' })
      .split('\n')
      .find((line) => line.startsWith('fpr:'))
      ?.split(':')[9];
    if (!fpr) throw new Error('signing-key.asc has no fingerprint');
    fs.copyFileSync(sig, path.join(downloads, `${zipName}.asc`));
    fs.copyFileSync(keyFile, path.join(downloads, 'kandilo-signing-key.asc'));
    signature = {
      zip: `/downloads/${zipName}.asc`,
      key: '/downloads/kandilo-signing-key.asc',
      fingerprint: fpr.match(/.{4}/g).join(' '),
    };
  } finally {
    fs.rmSync(tmp, { recursive: true, force: true });
  }
}

const release = {
  version,
  zip: `/downloads/${zipName}`,
  zipBytes: fs.statSync(path.join(downloads, zipName)).size,
  zipSha256,
  ...(signature ? { signature } : {}),
  ofl: '/downloads/OFL.txt',
  author,
  authorUrl,
};
fs.writeFileSync(path.join(site, 'content', 'release.json'), JSON.stringify(release, null, 2) + '\n');
console.log(
  `Kandilo ${version}: ${zipName} ${(release.zipBytes / 1e6).toFixed(1)} MB, sha256 ${zipSha256.slice(0, 12)}…, ` +
    `${signature ? 'signed' : 'not signed yet'}; web fonts in app/fonts/`,
);
