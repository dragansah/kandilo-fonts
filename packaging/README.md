# Kandilo for Linux distributions

Two packages of Kandilo and Kandilo Sans, prepared on 20 Dec 2026. Nothing is published or sent yet.

| Folder | Package |
|---|---|
| `debian/` | **fonts-kandilo** for Debian, and from Debian for Ubuntu. It builds both families from the source release and installs them to `/usr/share/fonts/truetype/kandilo/`. |
| `aur/` | **ttf-kandilo** for the Arch User Repository. It installs the fonts from the font zip to `/usr/share/fonts/ttf-kandilo/`. |
| `drafts/` | The Debian ITP and a message to the Debian Fonts Team. Not sent. |

Both packages drop the axis tags from the file names (`Kandilo[opsz,wght].ttf` becomes `Kandilo.ttf`) and install the two rules from `../fontconfig/`:

- `56-kandilo.conf`, turned on: Kandilo as the serif for Macedonian text.
- `56-kandilo-sans.conf`, turned off: Kandilo Sans as the sans-serif. With a Macedonian locale it also changes the desktop's own font, so users turn it on themselves (see `debian/README.Debian`).

## The release files

`scripts/make_release.py` writes both to `dist/`, byte-identical on every run:

- `kandilo-1.100.tar.xz`: the sources, with Adobe's Source Serif 4 and Source Sans 3 at the pinned commits. Debian builds from it.
- `kandilo-fonts-1.100.zip`: the 8 fonts, 4 web fonts, both fontconfig rules, `OFL.txt` and a README. The AUR package installs from it, and `aur/PKGBUILD` holds its sha256.

Both packages expect them as files of the GitHub release `v1.100` of https://github.com/dragansah/kandilo-fonts. To host them elsewhere, change `debian/watch`, `debian/upstream/metadata`, `Source:` in `debian/copyright`, and `source` in `aur/PKGBUILD` and `aur/.SRCINFO`. After a new release, update the sha256 in both AUR files.

## What was checked

On 20 Dec 2026, on macOS:

- From the extracted tarball, with the network blocked, `build.py` and `build_sans.py` give fonts byte-identical to `fonts/`, and the 178 tests pass.
- With Debian unstable's versions of the tools (fontmake 3.12.1, fontTools 4.65.0, ufo2ft 3.8.1, uharfbuzz 0.57.0), Debian's build date from `debian/changelog`, no home directory, the C locale and no network: the 178 tests pass.
- The two autopkgtests in `debian/tests/` pass against the built fonts, with Homebrew's fontconfig and HarfBuzz and a copy of Debian's DejaVu rules.
- The `package()` step of `aur/PKGBUILD` puts every file in place.

The same day, in a Debian unstable container (forky/sid, arm64, under Colima), with Debian's own packages (debhelper 14.5, Python 3.14.8, fontmake 3.12.1, fontTools 4.65.0, ufo2ft 3.8.1):

- `dpkg-buildpackage` builds the package as a normal user with no network, and the 178 tests pass inside the build. A second build first cleans up after the first, and a third gives a byte-identical `.deb`.
- lintian 2.144.0 reports no errors. What it still notes: the placeholder ITP number in `debian/changelog`; no `Vcs-*` fields, to add once the packaging lives on salsa.debian.org; unsigned releases; and long lines in Adobe's feature files.
- Both autopkgtests pass on the installed package.
- Debian's fonts are not byte-identical to the ones in `fonts/`. In about a dozen symbols (@, °, ℗, smiley faces, ☕, 🤖 and a few phonetic and math signs) the conversion to TrueType curves splits a curve at another point or rounds a point by 1 unit. Debian's tool versions on macOS show the same, so it comes from floating-point differences between the two systems. No letter of the Macedonian alphabet is affected, and every difference stays within the converter's 1-unit tolerance.

Arch, checked on 20 Dec 2026 in a container from Arch's x86-64 image, under Colima's emulation (where pacman 7.1 needs `DisableSandbox`): `.SRCINFO` matches `makepkg --printsrcinfo`, makepkg builds the package, and namcap reports no errors or warnings, only notes such as the missing Contributor line. With `ttf-dejavu` installed, both `debian/tests` scripts pass on the installed package, with Arch's font path in `shaping`. Fontconfig's pacman hook links `56-kandilo.conf` into `/etc/fonts/conf.d`; `56-kandilo-sans.conf`, once linked by hand, gives Kandilo Sans for Macedonian sans-serif text; removing the package leaves no Kandilo file. Added when the sources moved to GitHub: `debian/upstream/metadata`, which passed lintian in the second Debian run, and the watch file's reading of the GitHub releases. uscan has not been run, but mentors' update check read the watch file and found 1.100 on GitHub.

## Steps

1. Done on 20 Dec 2026: the release [v1.100](https://github.com/dragansah/kandilo-fonts/releases/tag/v1.100) carries both files, which download byte-identical to `dist/`. For a new version, run `make_release.py`, tag the commit, and attach the two new files to a release of that tag.
2. After any change to the package, check it again in a Debian unstable container, from a folder holding the tarball and a copy of this repository's `packaging/debian`:

   ```bash
   cp kandilo-1.100.tar.xz fonts-kandilo_1.100.orig.tar.xz && tar -xf fonts-kandilo_1.100.orig.tar.xz && cp -r debian kandilo-1.100/
   ```

   ```bash
   cd kandilo-1.100 && apt-get build-dep -y ./ && dpkg-buildpackage -us -uc && lintian -I ../*.changes
   ```

   ```bash
   autopkgtest -B ../fonts-kandilo_1.100-1_all.deb . -- null
   ```

3. Done on 20 Dec 2026: the ITP is bug [#1158488](https://bugs.debian.org/1158488), and `debian/changelog` closes it.
4. Done on 20 Dec 2026: mentors.debian.net accepted 1.100-1 at 16:54 (https://mentors.debian.net/package/fonts-kandilo/), and its `.dsc` is the signed file byte for byte. Mentors' older lintian shows three warnings that unstable's tools don't: `debhelper-but-no-misc-depends` and the missing Priority (compat 14 and current policy handle both) and `missing-debian-watch-file-standard` (it doesn't know watch format 5, though its update check read the file). The RFS went out the same day as bug [#1158492](https://bugs.debian.org/1158492), in plain text, copied to debian-fonts. Next: wait for a sponsor; replies come to the uploader's inbox and the bug log. How the upload was made, for the next one: upload the source package to mentors.debian.net, then file the RFS. In the container, from the unpacked source: `dpkg-buildpackage -S -us -uc -d`. Sign the result on the Mac with `.venv/bin/python packaging/debsign.py dist/debian/fonts-kandilo_1.100-1_source.changes` (it does what debsign does; GnuPG asks for the passphrase once), upload with `dput mentors` from the container, then send `drafts/rfs.txt` from Gmail in plain text mode, with no signature. The RFS copies the Debian Fonts Team and asks them the two packaging questions.
5. Mind the dates. New packages wait in Debian's NEW queue, often for weeks. Ubuntu 27.04 takes the package from Debian unstable if it is there by 25 Feb 2027. Debian 14 needs it in testing before the soft freeze on 15 Apr 2027.
6. Arch: the package passed Arch's tools on 20 Dec 2026 (see above). The same day the AUR had paused new accounts (HTTP 503, after a wave of automated sign-ups, with no date given); Arch announces the reopening on aur-general and its news feed, and asks people not to script retries against the page. Until then, Arch users can build `aur/PKGBUILD` with makepkg. With an AUR account, clone `ssh://aur@aur.archlinux.org/ttf-kandilo.git`, copy in `aur/PKGBUILD` and `aur/.SRCINFO`, check them with `makepkg --printsrcinfo` and `namcap`, then commit and push.
7. Once Debian has the package, ask for it in `task-macedonian-desktop` (a bug against tasksel) and in Ubuntu's language-selector, so Macedonian installs get Kandilo by default.

## Choices still open

- The address in `Uploaders:`, `Upstream-Contact:`, the changelog and the AUR `Maintainer` line, now dragan.sahpaski@sorsix.com.
- Whether `56-kandilo-sans.conf` should be on by default.
