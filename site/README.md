# Kandilo site

The specimen and download page for Kandilo, in Macedonian at `/` and English at `/en/`. Next.js 16, exported as static files, for Vercel.

Macedonian only (Dragan, 18 Dec 2026): the page names and shows no other language, and the italic is compared only with the Macedonian roman. The same goes for the README in the download zip, written in `../scripts/make_release.py`.

## Run it

```bash
npm install
npm run dev      # http://localhost:8141, or "kandilo-site" in .claude/launch.json
npm run build    # the static site, in out/
```

"kandilo-site-export" in `.claude/launch.json` serves `out/` on port 8142: the same files Vercel serves.

## After a font rebuild

Rebuild the fonts in `kandilo/` first (`scripts/build.py`, `scripts/build_sans.py`), then the release files (`scripts/make_release.py`), then here:

```bash
npm run fonts    # web fonts into app/fonts, the release zip into public/downloads, content/release.json
npm run images   # share cards and the touch icon (needs hb-view and rsvg-convert)
```

The version number, file names, zip, author and LinkedIn address all come from `../font.toml`, so a new version updates the page without editing it. Only the Cyrillic spelling of the author's name, Драган Шахпаски, is written in `content/mk.ts` and in the zip's README text.

Since 20 Dec 2026 the download is the release zip from `../dist`, byte for byte the file on the GitHub release: both families, the MK editions, the web fonts and the fontconfig rules. `npm run fonts` stops if that zip is missing or older than the fonts. The old address, `/downloads/Kandilo-1.100.zip`, redirects to it. The page links the sources at https://github.com/dragansah/kandilo-fonts (`SOURCE_URL` in `lib/site.ts`), in the download section and the footer.

Under the download button the page says the zip holds only fonts and text files, no programs. A block under the two columns, "Провери ја zip архивата", shows the zip's SHA-256, the same one GitHub shows on the release, links that release, and folds away the commands that check it. Once the release is signed (`../README.md`, "Signing a release"), the same block shows the signature, the public key and its fingerprint, with the `gpg --verify` command. `npm run fonts` computes the SHA-256 into `content/release.json`; it checks the signature against `../signing-key.asc` with gpgv before copying the signature and the key to `public/downloads/`, and stops if the signature fails (21 Dec 2026). The 1.100 zip is signed, so the live page shows its signature, the key and the fingerprint; Vercel serves both `.asc` files as `application/pgp-signature`.

Kandilo Sans has its own section on the page (`#sans`, in the menu): the same Macedonian italic in the sans-serif, its seven named weights, and a heading in Kandilo Sans over text in Kandilo. The tester switches between the two families; the optical size control rests while Kandilo Sans is chosen, since it has no optical size. `npm run fonts` copies its web fonts to `app/fonts/KandiloSans-Roman.woff2` and `KandiloSans-Italic.woff2`. They load only where the page uses them and are not preloaded, so the top of the page loads as before (20 Dec 2026).

## Deploy to Vercel

From this folder:

```bash
vercel deploy          # a preview address
vercel deploy --prod   # production
```

This folder is linked to the Vercel project `kandilo` (team "dragansahpaski-4950's projects"). The production address is https://www.kandilo.mk (kandilo.mk redirects there), and anyone can open it. The domain was added on 16 Dec 2026; since then the first address, kandilo-delta.vercel.app, answers 404. A preview needs a Vercel sign-in. The repo's GitLab is internal, so Vercel can't build from Git; deploy with the CLI.

The first deploy, on 15 Dec 2026, went to production although it was sent as a preview (`--target preview`). Vercel does that with every new project's first deploy.

Vercel uploads only this folder. That's why the fonts, the zip and the images are copies kept and committed here, not links to `../fonts`.

## Going public

The site started hidden from search engines: `LIVE = false` in `lib/site.ts` put `noindex` on every page and closed `robots.txt`. On 23 Dec 2026 `LIVE` became `true`. Since then `robots.txt` lets every crawler in and points to https://www.kandilo.mk/sitemap.xml, and the pages carry no `noindex`. The sitemap lists both language versions with the same hreflang links the pages carry, x-default included. Setting `LIVE` back to `false` and deploying with `--prod` hides the site again.

Canonical links, the sitemap and the share cards use https://www.kandilo.mk, set in `lib/site.ts`.

## Files

- `content/mk.ts`, `content/en.ts`: all the text. `_word_` sets a word in the Macedonian italic.
- `components/Site.tsx`: the page. `components/TypeTester.tsx`: the tester.
- `app/globals.css`: all the styles.
- `vercel.json`: security headers, which a static export can't send itself, and the redirect from the old zip address.
- `scripts/sync-fonts.mjs` and `scripts/share_images.py`: the two generators above.

## Fonts

The site uses only Kandilo, which is under the OFL. Every specimen has a `lang` attribute, because the Macedonian forms depend on it.

Don't add the repo's other fonts. Neither Skola nor Garamond Premier Pro comes with a licence for web use.
