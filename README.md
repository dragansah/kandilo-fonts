# Kandilo / Кандило

Kandilo is a serif typeface with a Macedonian italic, and Kandilo Sans is the sans-serif that goes with it. Both start from Adobe's open fonts, Source Serif 4 and Source Sans 3. When text is tagged as Macedonian, the italic г, д, п, т and ѓ take the shapes taught in Macedonian schools, while б and ш stay ordinary. Nothing in the upright is redrawn.

Кандило is the small oil lamp that burns in front of an icon. I made the serif first, for „Премин“, the Orthodox magazine of the Strumica diocese, and Kandilo Sans came later, for the headings and titles that sit next to it.

The website is [www.kandilo.mk](https://www.kandilo.mk), and the sources live here, at [github.com/dragansah/kandilo-fonts](https://github.com/dragansah/kandilo-fonts).

![Kandilo and Kandilo Sans in Macedonian: the upright, and the italic with the mk tag, with the stylistic set and in the MK edition](proofs/forms.png)

## What I changed in Adobe's fonts

The main change is in the italic. Under the `MKD` language system, г becomes ī, д takes the g-form, п becomes ū, т becomes ш̄, and ѓ becomes ī with an acute. The glyphs themselves are Adobe's drawings. What Kandilo changes is which of them Macedonian text gets.

The б goes the other way. Adobe's fonts gave Macedonian the δ-shaped б: the serif in both upright and italic, the sans only in the italic. Kandilo keeps the ordinary б everywhere, and in the italic that is one setting, described below.

Not every app can tag text by language, so there are two ways around that. A stylistic set, "Cyrillic: Macedonian alternates", applies the Macedonian italic forms to any text. It is `ss04` in Kandilo, and `ss11` in Kandilo Sans, because Source Sans 3 already uses sets 1 to 10. And the MK editions, "Kandilo MK" and "Kandilo Sans MK", have the Macedonian forms built in, with no tagging at all.

The names changed too. The family names come from `font.toml`. Adobe's copyright and trademark notices stay, as the OFL requires, while Adobe's manufacturer, URLs and vendor ID are gone. I hold the copyright for the changes and appear as the designer, "based on the design by Frank Grießhammer" in Kandilo and "based on the design by Paul D. Hunt" in Kandilo Sans. The designer URL is my LinkedIn profile, and my copyright line comes before Adobe's.

Kandilo has a few fixes of its own. Its ѓ is a real glyph, `gje.mkd`, with the production name `uni0453.mkd`, so text copied from a PDF comes out as ѓ and not as í. It is the Macedonian г with an acute at least 30 units above the bar, and it kerns like г. Source Serif 4's Macedonian language system also carried only `locl`, so under `lang="mk"` the oldstyle figures, ligatures, small caps, fractions and stylistic sets all switched off. In Kandilo every feature works under Macedonian. `ss02` got a clearer name, and Adobe's other stylistic sets are unchanged.

Kandilo Sans needed less. Its ѓ is Adobe's own `gje.c`, ī with an acute, which clears the bar by 46 units even at Black. I made Regular the default instance instead of Adobe's ExtraLight, because an app that ignores font variations would otherwise show ExtraLight for every weight. Moving the default changes no weight's shape by more than 2 units in 1000.

## Files

| File | What it is |
|---|---|
| `fonts/ttf/Kandilo[opsz,wght].ttf`, `Kandilo-Italic[opsz,wght].ttf` | Kandilo, variable in weight (200 to 900) and optical size (8 to 60). The Macedonian forms appear in text tagged as Macedonian. |
| `fonts/ttf/KandiloSans[wght].ttf`, `KandiloSans-Italic[wght].ttf` | Kandilo Sans, variable in weight (200 to 900). |
| `fonts/ttf/KandiloMK…`, `KandiloSansMK…` | The MK editions, "Kandilo MK" and "Kandilo Sans MK", with the Macedonian italic built in. Use them only for Macedonian text: any Cyrillic text set in them takes the Macedonian forms. |
| `fonts/webfonts/*.woff2` | Both families for websites. |
| `fonts/OFL.txt` | The licence, which has to travel with the fonts. |
| `fontconfig/` | Rules that make Kandilo the serif, and Kandilo Sans the sans-serif, for Macedonian text on Linux. |
| `packaging/` | The Debian package (fonts-kandilo), the Arch AUR package (ttf-kandilo) and the Fedora package (kandilo-fonts), with their own README. |
| `site/` | The specimen and download website, www.kandilo.mk (Next.js, on Vercel), with its own README. |
| `signing-key.asc` | My public key, which signs the release files. Its fingerprint is ED4D 6E71 0348 B043 1666 7297 3B14 BD9E DBE4 3760. |

## Using it

On the web, use the woff2 files and put `lang="mk"` on the page. Chrome, Firefox and Safari then switch to the Macedonian forms on their own.

```css
@font-face {
  font-family: "Kandilo";
  src: url("Kandilo%5Bopsz,wght%5D.woff2") format("woff2");
  font-weight: 200 900;
  font-style: normal;
}
@font-face {
  font-family: "Kandilo";
  src: url("Kandilo-Italic%5Bopsz,wght%5D.woff2") format("woff2");
  font-weight: 200 900;
  font-style: italic;
}
@font-face {
  font-family: "Kandilo Sans";
  src: url("KandiloSans%5Bwght%5D.woff2") format("woff2");
  font-weight: 200 900;
  font-style: normal;
}
@font-face {
  font-family: "Kandilo Sans";
  src: url("KandiloSans-Italic%5Bwght%5D.woff2") format("woff2");
  font-weight: 200 900;
  font-style: italic;
}
```

InDesign, Figma, Word and Affinity can't tag text as Macedonian, so there you have two options. Install the MK editions and set Macedonian text in "Kandilo MK" and "Kandilo Sans MK". Or stay with the main families and turn on "Cyrillic: Macedonian alternates" for italic text, which is stylistic set 4 in Kandilo and set 11 in Kandilo Sans.

LibreOffice can tag text, so the main families just work there: set the text language to Macedonian.

On Linux, apps ask fontconfig for "serif" or "sans-serif" in the language of the text. `fontconfig/56-kandilo.conf` answers with Kandilo when that language is Macedonian, and leaves requests for a named font alone. Copy it to `~/.config/fontconfig/conf.d/`. `56-kandilo-sans.conf` does the same with Kandilo Sans for "sans-serif", but with a Macedonian locale it would also change the desktop's own font, so the packages ship it turned off.

## Building

Everything runs from this folder, and the two builds take about 70 seconds together:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
scripts/fetch_upstream.sh
.venv/bin/python scripts/build.py
.venv/bin/python scripts/build_sans.py
.venv/bin/python -m pytest tests
.venv/bin/python scripts/proof.py
```

`fetch_upstream.sh` checks out Adobe's sources at pinned commits into `upstream/` (git-ignored): Source Serif 4 for `build.py` and Source Sans 3 for `build_sans.py`. Each build copies its sources to `build/`, applies the changes there, compiles with fontmake, and derives the MK edition and the web fonts. Every patch has to match Adobe's text exactly, so if something changes upstream the build stops instead of quietly skipping a fix. Rebuilding with the same tools on the same system gives byte-identical fonts. On another system a few symbols can differ by a unit in their curves. `proof.py` draws `proofs/forms.png` and `proofs/axes.png`, and needs `hb-view` from HarfBuzz.

The release files come from one more script:

```bash
.venv/bin/python scripts/make_release.py
```

It writes two files to `dist/` (git-ignored), byte-identical on every run. `kandilo-1.100.tar.xz` holds the sources, with Adobe's at the pinned commits, so they build with no network. `kandilo-fonts-1.100.zip` holds the fonts and the fontconfig rules. The Linux packages are built from these two files, and the download on the website is the same zip (`npm run fonts` in `site/` copies it).

### Signing a release

I sign both release files with the key in `signing-key.asc`. GnuPG asks for the passphrase:

```bash
export GPG_TTY=$(tty)
gpg --armor --detach-sign --local-user 3B14BD9EDBE43760 dist/kandilo-fonts-1.100.zip
gpg --armor --detach-sign --local-user 3B14BD9EDBE43760 dist/kandilo-1.100.tar.xz
```

The signatures, `dist/kandilo-fonts-1.100.zip.asc` and `dist/kandilo-1.100.tar.xz.asc`, go on the GitHub release next to the two files. Before the website shows the zip's signature, the key and its fingerprint, `npm run fonts` checks that signature against `signing-key.asc` with gpgv and refuses one that fails. Anyone can check a download the same way after importing the key: `gpg --verify kandilo-fonts-1.100.zip.asc kandilo-fonts-1.100.zip`. Version 1.100 is signed like this.

## Settings

`font.toml` holds the family names, the version, the copyright holder, the designer and the designer URL. It also holds two letterform choices that are still open, and both families follow them.

The first is ѓ. `gje = "bar"` gives ī with an acute, as in the 2022 school textbook. `"nobar"` gives ı with an acute and no bar, as in the 1945 decree and in Kepeski (1946). So far only Kandilo builds `"nobar"`; `build_sans.py` stops with a message.

The second is the italic б. `italic_be = "6"` keeps the ordinary б, and `"delta"` gives the δ-shaped б under Macedonian.

## Tests

The tests shape text with HarfBuzz and read the font tables: `tests/test_fonts.py` for Kandilo and `tests/test_sans.py` for Kandilo Sans.

Most of them are about the letters. They check the forms of б г д п т ѓ ш under mk, mk-MK and mkd, with the stylistic set and in the MK editions, and that text not tagged as Macedonian keeps Adobe's forms. They check that the upright keeps the ordinary б under mk, and that ѓ is its own glyph, clears its bar across the whole design space and kerns like г.

The rest guard the features and the names. Every Cyrillic language system has to carry the default features, so small caps, oldstyle figures, fractions, ligatures and the stylistic sets behave the same under mk as in other Cyrillic text. The MK editions may differ from the families only in their names and the swapped code points. No name may say "Source", Adobe's copyright and trademark notices must stay, and Adobe's manufacturer, URL and vendor ID must be gone. The copyright, designer and designer URL must match `font.toml`, with my copyright before Adobe's in the fonts and in `OFL.txt`. And Kandilo Sans must default to Regular.

Run against unpatched builds of Adobe's fonts, the tests fail: those give the δ-shaped б under mk, and Source Serif 4 also loses its ligatures and oldstyle figures there.

## Still open

A few things are not done yet. The fonts carry only the Latin family name. „Кандило“ could sit next to it in Cyrillic, but few apps would ever show it.

The г is built with the straight body, ī. Dzurovski's curved body would need new drawing in a font editor. For ѓ and the italic б, the defaults follow the safer choices from the research, and each can be changed with one setting.

The vendor ID stays `NONE` until I register one with Microsoft. The TTFs are unhinted, which is fine on macOS, iOS, Linux and the web, but softer on Windows at small sizes. And every proof so far has been on screen, so the Caption sizes and ѓ still need a printed proof.

## Licence

Kandilo and Kandilo Sans are under the SIL Open Font License 1.1, with the standard text unchanged in [OFL.txt](OFL.txt). The copyright is mine for the Macedonian forms, then Adobe's for Source Serif 4 and Source Sans 3, and my line comes first, in OFL.txt and in the fonts.

The OFL wasn't a choice. Adobe's fonts are under it, and anything made from them has to stay under it. Adobe also reserves the font name "Source", so no version of these families may use it.

I haven't reserved the name "Kandilo". That lets web font services subset the fonts, and would let Google Fonts list them. It also means anyone may publish a changed copy under the same name, as long as it keeps the copyright lines and the OFL and doesn't use my name to promote it. If I ever reserve the name, that will cover only the releases from then on.
