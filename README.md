# Kandilo / Кандило

Two typefaces with a Macedonian italic: **Kandilo**, from Adobe's Source Serif 4, and **Kandilo Sans**, from its companion Source Sans 3. Under a Macedonian language tag the italic г д п т ѓ take the shapes Macedonian schools teach. б and ш stay ordinary, and the upright is unchanged.

Кандило is the small oil lamp that burns before an icon. The serif was made first for „Премин“, the Orthodox magazine of the Strumica diocese. Kandilo Sans followed, for headings and titles next to it.

Website: [www.kandilo.mk](https://www.kandilo.mk). Sources: [github.com/dragansah/kandilo-fonts](https://github.com/dragansah/kandilo-fonts).

![Kandilo and Kandilo Sans in Macedonian: the upright, and the italic with the mk tag, with the stylistic set and in the MK edition](proofs/forms.png)

## What changed from Adobe's fonts

In both families:

- **The Macedonian italic.** Under `MKD` the italic takes г as ī, д as the g-form, п as ū, т as ш̄ and ѓ as ī with an acute. Adobe drew these glyphs, and Macedonian schools teach the same shapes.
- **б stays ordinary.** Adobe's fonts gave Macedonian the δ-form б: the serif in the upright and the italic, the sans in the italic.
- **A stylistic set for apps that cannot tag text.** "Cyrillic: Macedonian alternates" applies the Macedonian italic forms to any text: `ss04` in Kandilo, `ss11` in Kandilo Sans, where Adobe uses sets 1 to 10.
- **An MK edition.** "Kandilo MK" and "Kandilo Sans MK" have the Macedonian italic forms with no tagging at all.
- **Names.** Family names from `font.toml`. Adobe's copyright and trademark notices are kept, as the OFL requires. Adobe's manufacturer, URLs and vendor ID are removed.
- **Author.** Dragan Shahpaski holds the copyright for the changes and is named as designer, "based on the design by Frank Grießhammer" in Kandilo and "based on the design by Paul D. Hunt" in Kandilo Sans. The designer URL is his LinkedIn profile. His copyright line comes first, before Adobe's.

In Kandilo:

- **A real ѓ.** `gje.mkd` (production name `uni0453.mkd`) is the Macedonian г plus an acute, at least 30 units above the bar. Copying text from a PDF gives ѓ, not í.
- **Every feature works under Macedonian.** Source Serif 4's Macedonian language system carried `locl` only, so under `lang="mk"` oldstyle figures, ligatures, small caps, fractions and the stylistic sets switched off.
- **Kerning.** ѓ kerns like г.
- `ss02` has a clearer name. Adobe's other stylistic sets are unchanged.

In Kandilo Sans:

- **ѓ is Adobe's own** `gje.c`, ī with an acute, which clears the bar by 46 units even at Black.
- **The default instance is Regular.** Adobe's default is ExtraLight, which an app that ignores font variations would show for every weight. No weight changes shape by more than 2 units in 1000.

## Files

| File | Use |
|---|---|
| `fonts/ttf/Kandilo[opsz,wght].ttf`, `Kandilo-Italic[opsz,wght].ttf` | Kandilo. Variable weight 200-900 and optical size 8-60. Macedonian forms appear when the text is tagged Macedonian. |
| `fonts/ttf/KandiloSans[wght].ttf`, `KandiloSans-Italic[wght].ttf` | Kandilo Sans. Variable weight 200-900. |
| `fonts/ttf/KandiloMK…`, `KandiloSansMK…` | The MK editions, families "Kandilo MK" and "Kandilo Sans MK". Macedonian italic forms with no tagging. For Macedonian text only: any Cyrillic text set in them takes the Macedonian forms. |
| `fonts/webfonts/*.woff2` | Both families for websites. |
| `fonts/OFL.txt` | The licence. It must travel with the fonts. |
| `fontconfig/` | Rules that make Kandilo the serif, and Kandilo Sans the sans-serif, for Macedonian text on Linux. |
| `packaging/` | The Debian package (fonts-kandilo) and the Arch AUR package (ttf-kandilo). See its README. |
| `site/` | The specimen and download website (Next.js, for Vercel). See its README. |
| `signing-key.asc` | The public key that signs the release files: Dragan Shahpaski, fingerprint ED4D 6E71 0348 B043 1666 7297 3B14 BD9E DBE4 3760. |

## Using it

**Web.** Use the woff2 files and put `lang="mk"` on the page. Chrome, Firefox and Safari then switch the forms by themselves.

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

**InDesign, Figma, Word, Affinity.** These apps cannot tag text as Macedonian. Either install the MK editions and set Macedonian text in "Kandilo MK" and "Kandilo Sans MK", or use the main families and turn on "Cyrillic: Macedonian alternates" for italic text: stylistic set 4 in Kandilo, set 11 in Kandilo Sans.

**LibreOffice.** The main families work: set the text language to Macedonian.

**Linux.** Apps there ask fontconfig for "serif" or "sans-serif" in the text's language. `fontconfig/56-kandilo.conf` answers Kandilo when that language is Macedonian, and leaves a request for a named font alone. Copy it to `~/.config/fontconfig/conf.d/`. `56-kandilo-sans.conf` does the same with Kandilo Sans for "sans-serif". With a Macedonian locale that also changes the desktop's own font, so the packages ship it turned off.

## Building

Run from this folder. The two builds take about 70 seconds together.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

```bash
scripts/fetch_upstream.sh
```

```bash
.venv/bin/python scripts/build.py
```

```bash
.venv/bin/python scripts/build_sans.py
```

```bash
.venv/bin/python -m pytest tests
```

```bash
.venv/bin/python scripts/proof.py
```

`fetch_upstream.sh` checks out Adobe's sources at pinned commits into `upstream/` (git-ignored): Source Serif 4 for `build.py`, Source Sans 3 for `build_sans.py`. Each build copies its sources to `build/`, applies every change there, compiles with fontmake and derives the MK edition and web fonts. Each patch must match the upstream text exactly as expected, so an upstream change stops the build rather than silently skipping a fix. A rebuild with the same tools on the same system gives byte-identical fonts; on another system a few symbols can differ by a unit in their curves. `proof.py` writes `proofs/forms.png` and `proofs/axes.png` (needs `hb-view` from HarfBuzz).

```bash
.venv/bin/python scripts/make_release.py
```

`make_release.py` writes the two release files to `dist/` (git-ignored): `kandilo-1.100.tar.xz`, the sources with Adobe's at the pinned commits, which build with no network, and `kandilo-fonts-1.100.zip`, the fonts with the fontconfig rules. Both are byte-identical on every run. The Linux packages are built from them, and the website's download is the same zip (`npm run fonts` in `site/`).

### Signing a release

The author then signs both files with the key in `signing-key.asc`. GnuPG asks for the passphrase:

```bash
export GPG_TTY=$(tty)
gpg --armor --detach-sign --local-user 3B14BD9EDBE43760 dist/kandilo-fonts-1.100.zip
gpg --armor --detach-sign --local-user 3B14BD9EDBE43760 dist/kandilo-1.100.tar.xz
```

The signatures, `dist/kandilo-fonts-1.100.zip.asc` and `dist/kandilo-1.100.tar.xz.asc`, go on the GitHub release next to the two files. `npm run fonts` in `site/` checks the zip's signature against `signing-key.asc` with gpgv, and refuses one that fails, before it puts the signature, the key and the fingerprint on the website. Anyone can check a file with `gpg --verify kandilo-fonts-1.100.zip.asc kandilo-fonts-1.100.zip` after importing the key.

Release v1.100 was signed on 21 Dec 2026: both signatures are on the GitHub release, and www.kandilo.mk shows the zip's signature, the key and its fingerprint.

## Settings

`font.toml` holds the family names, version, copyright holder, designer and designer URL, and the two open letterform choices, which both families follow:

- `gje = "bar"` gives ѓ as ī with an acute (the 2022 school textbook). `"nobar"` gives ı with an acute and no bar (the 1945 decree, Kepeski 1946). Only Kandilo builds `"nobar"` so far; `build_sans.py` stops with a message.
- `italic_be = "6"` keeps the ordinary б. `"delta"` gives the δ-form б under Macedonian.

## Tests

`tests/test_fonts.py` (Kandilo) and `tests/test_sans.py` (Kandilo Sans) shape text with HarfBuzz and read the font tables. They check:

- the forms of б г д п т ѓ ш under mk, mk-MK and mkd, with the stylistic set and in the MK editions, and that text not tagged Macedonian keeps Adobe's forms;
- that the upright keeps the ordinary б under mk;
- that every Cyrillic language system carries the default features, and that small caps, oldstyle figures, fractions, ligatures and the stylistic sets act the same under mk as in other Cyrillic text;
- that ѓ is its own glyph, clears its bar across the design space, and kerns like г;
- that the MK editions differ from the families only in names and the swapped code points;
- that no name says "Source", that Adobe's copyright and trademark notices are kept, and that Adobe's manufacturer, URL and vendor ID are gone;
- that the copyright, designer and designer URL match `font.toml`, with his copyright before Adobe's in the fonts and in `OFL.txt`;
- that Kandilo Sans defaults to Regular.

Against unpatched builds of Adobe's fonts they fail: those give the δ-form б under mk, and Source Serif 4 also loses ligatures and oldstyle figures there.

## Still open

- **A Cyrillic family name.** "Кандило" can be stored in the fonts beside the Latin name. Few apps show it.
- **г.** The straight body (ī) is built. Dzurovski's curved body needs new drawing in a font editor.
- **ѓ and italic б.** The defaults follow the research's safer choices. Both are one setting.
- **Vendor ID.** `NONE` until one is registered with Microsoft.
- **Hinting.** The TTFs are unhinted: fine on macOS, iOS, Linux and the web, softer on Windows at small sizes.
- **Print.** Proofs so far are on screen. Check Caption sizes and ѓ in a printed proof.

## Licence

SIL Open Font License 1.1, the standard text unchanged, in [OFL.txt](OFL.txt). Copyright: Dragan Shahpaski for the Macedonian forms, then Adobe for Source Serif 4 and Source Sans 3. His line comes first, in OFL.txt and in the fonts.

The OFL is not a choice here: Adobe's fonts are under it, and anything derived from them must stay under it. Adobe reserves the font name "Source", so no version of these families may use it.

The name "Kandilo" is not reserved (Dragan, 20 Dec 2026). Web font services may subset the fonts, and Google Fonts could list them. Anyone may also publish a changed copy under the same name, as long as it keeps the copyright lines and the OFL and doesn't use his name to promote it. Reserving the name later would cover only the releases from then on.
