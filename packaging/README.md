# Kandilo for Linux distributions

Packages of Kandilo and Kandilo Sans for Debian, Arch and Fedora, prepared on 20 Dec 2026. Debian's is on mentors.debian.net and Fedora's is in a review request, both waiting for a sponsor; Arch's is not published yet.

| Folder | Package |
|---|---|
| `debian/` | **fonts-kandilo** for Debian, and from Debian for Ubuntu. It builds both families from the source release and installs them to `/usr/share/fonts/truetype/kandilo/`. |
| `aur/` | **ttf-kandilo** for the Arch User Repository. It installs the fonts from the font zip to `/usr/share/fonts/ttf-kandilo/`. |
| `fedora/` | **kandilo-fonts** for Fedora, split as Fedora's rules want: one package per family (`kandilo-fonts`, `kandilo-mk-fonts`, `kandilo-sans-fonts`, `kandilo-sans-mk-fonts`) and `kandilo-fonts-all` for all four. It builds both families from the source release and installs each to `/usr/share/fonts/<package>/`. |
| `drafts/` | The Debian ITP, the RFS and a note to the RFS bug about the second upload, whose changes were undone on 22 Dec (`rfs-update.txt`), the Fedora review request and the Fedora self-introduction, all sent. |

All three packages drop the axis tags from the file names (`Kandilo[opsz,wght].ttf` becomes `Kandilo.ttf`) and install the two rules from `../fontconfig/`:

- `56-kandilo.conf`, turned on: Kandilo as the serif for Macedonian text.
- `56-kandilo-sans.conf`, turned off: Kandilo Sans as the sans-serif. With a Macedonian locale it also changes the desktop's own font, so users turn it on themselves (see `debian/README.Debian`).

Fedora's package installs them as `55-kandilo-fonts.conf` and `55-kandilo-sans-fonts.conf`. Fedora's default serif and sans-serif rules are `56-google-noto-serif-vf.conf` and `56-google-noto-sans-vf.conf`, and a Macedonian preference that sorts after them never takes effect. It also gives each family Fedora's rule for its generic family, at 61, after Noto and the other common fonts. The MK editions only fall back to theirs and are not offered as a serif or sans-serif for text in general, because their italic forms are meant for Macedonian.

## The release files

`scripts/make_release.py` writes both to `dist/`, byte-identical on every run:

- `kandilo-1.100.tar.xz`: the sources, with Adobe's Source Serif 4 and Source Sans 3 at the pinned commits. Debian builds from it.
- `kandilo-fonts-1.100.zip`: the 8 fonts, 4 web fonts, both fontconfig rules, `OFL.txt` and a README. The AUR package installs from it, and `aur/PKGBUILD` holds its sha256.

Both packages expect them as files of the GitHub release `v1.100` of https://github.com/dragansah/kandilo-fonts. To host them elsewhere, change `debian/watch`, `debian/upstream/metadata`, `Source:` in `debian/copyright`, and `source` in `aur/PKGBUILD` and `aur/.SRCINFO`. After a new release, update the sha256 in both AUR files.

The release v1.100 also carries `kandilo-fonts-1.100-1.fc46.src.rpm`, the Fedora source package the review request points to. Debian's watch file still finds only the tarball there. Since 21 Dec 2026 the release also carries `kandilo-fonts-1.100.zip.asc` and `kandilo-1.100.tar.xz.asc`, signatures made with the key in `../signing-key.asc`. The watch file's plain search also matches the start of the tarball's `.asc` address, which gives the same URL, so it still sees one tarball (checked against GitHub's releases API, not with uscan). A later upload can make the watch file check the tarball's signature, with `pgpsigurlmangle` and `debian/upstream/signing-key.asc`; that clears mentors' experimental `debian-watch-does-not-check-openpgp-signature`.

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

The second upload, on 21 Dec 2026, carried `Priority: optional`, an explicit `${misc:Depends}` and a watch file in format 4 instead of 5, only so that the older lintian on mentors.debian.net would have nothing to warn about. That was a mistake. In the RFS bug Tobias Frost pointed out that mentors runs an outdated lintian, so the changes would introduce a regression, and that packaging has to be done and checked with lintian on a Debian unstable machine.

On 22 Dec I undid all three changes and corrected the weekday in the changelog's date, which lintian had caught. Then I built the package in a Debian unstable container (arm64, under Colima) with Debian's own tools: dpkg-dev 1.23.12, debhelper 14.5, lintian 2.144.0, autopkgtest 6.8 and devscripts 2.26.18. `dpkg-buildpackage` builds it, the 178 tests pass, and the `.deb` has no Depends field, since `${misc:Depends}` is empty for this package. lintian prints nothing at its default level. With `-I --pedantic` it notes only `co-maintained-package-with-no-vcs-fields`: `debian/control` names the Debian Fonts Task Force as Maintainer, and there are no `Vcs-*` fields until the packaging lives on salsa.debian.org. Both autopkgtests pass, fontconfig and shaping, with the null runner, and uscan reads the format 5 watch file and finds 1.100 on GitHub, up to date.

Arch, checked on 20 Dec 2026 in a container from Arch's x86-64 image, under Colima's emulation (where pacman 7.1 needs `DisableSandbox`): `.SRCINFO` matches `makepkg --printsrcinfo`, makepkg builds the package, and namcap reports no errors or warnings, only notes such as the missing Contributor line. With `ttf-dejavu` installed, both `debian/tests` scripts pass on the installed package, with Arch's font path in `shaping`. Fontconfig's pacman hook links `56-kandilo.conf` into `/etc/fonts/conf.d`; `56-kandilo-sans.conf`, once linked by hand, gives Kandilo Sans for Macedonian sans-serif text; removing the package leaves no Kandilo file. Added when the sources moved to GitHub: `debian/upstream/metadata`, which passed lintian in the second Debian run, and the watch file's reading of the GitHub releases. uscan 2.26.18 reads the watch file and finds 1.100 on GitHub (checked on 22 Dec, see above).

Fedora, checked on 20 Dec 2026 in a Fedora Rawhide container (Fedora 46, arm64, under Colima), with Fedora's own packages (rpm 6.1.1, fonts-rpm-macros 5.0.0, Python 3.15, fontmake 3.12.2, fontTools 4.69.1, ufo2ft 3.10.0):

- spectool fetches the tarball from the GitHub release, byte-identical to `dist/`. `rpmbuild -ba` builds the source package and the five packages; the 178 tests pass in `%check`, and Fedora's checks there accept every fontconfig rule (xmllint) and AppStream file (appstream-util).
- rpmlint 2.10.0 reports no errors. Its warnings: spelling, for the Cyrillic letters in the descriptions and the `.conf` of a file name, and no documentation in the metapackage, which is normal for one.
- AppStream's stricter `appstreamcli validate` accepts all four AppStream files. It had flagged an empty `<font>`, which Fedora's generator writes for any variable font; the spec now removes it.
- Installed with dnf next to Fedora's default Noto fonts, `fedora/check-installed.sh` passes all 19 checks: Kandilo is the serif for Macedonian text and nothing else changes, each family has its generic family, the MK editions are not offered for other text (the check fails once the rule Fedora's generator would write for them is added), and the italic forms are right in all six files. The sans rule, linked by hand, gives Kandilo Sans for Macedonian sans-serif text and nothing else. Removing the packages leaves no Kandilo file.
- fedora-review 0.12.0, run as a reviewer would, in a second Rawhide container started with `--privileged` for mock: `fedora-review -n kandilo-fonts -m fedora-rawhide-aarch64 -o "--no-cleanup-after --no-clean --plugin-option=tmpfs:keep_mounted=True --isolation=simple --no-bootstrap-image"` from a folder with the spec and the source RPM, as a user in the mock group. mock builds the package with no network from the declared BuildRequires alone, the 178 tests pass, the five packages install, and the tarball matches the GitHub release; the eight fonts are byte-identical to the first container's. Its two [!] items are its own font tools: the fc-query check looks for a package named fc-query, and fontpackages-tools is no longer in Fedora. Its rpmlint section covers only kandilo-fonts-all, because it gets no file list for packages whose `%files` has only `-f`, as `%fontfiles` writes them; rpmlint on mock's four font packages gives no errors.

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
4. Mentors.debian.net accepted 1.100-1 three times, at https://mentors.debian.net/package/fonts-kandilo/: on 20 Dec 2026 at 15:54 UTC, on 21 Dec at 21:09 UTC with the changes for its older lintian, and on 22 Dec at 14:09 UTC with those changes undone. For the third upload it serves the signed `.dsc` and `.debian.tar.xz` byte for byte. After the first upload the package page said "Needs a sponsor: No" until I set it to Yes on 21 Dec, and the public package list now shows the package as needing a sponsor. The signed files are in `dist/debian/`, the two earlier uploads in `dist/debian/upload-1-20dec/` and `dist/debian/upload-2-21dec/`.

   The mentors page shows three lintian warnings that unstable's tools don't give, and they need no change. Its lintian is older: it warns about `debhelper-but-no-misc-depends` and the missing Priority, which compat 14 and current policy handle, and it reports `missing-debian-watch-file-standard` because it doesn't know watch format 5, although mentors' own update check reads the file and finds 1.100. Its pedantic note that compat 14 is experimental is out of date in the same way. Lintian's sources, checked on 21 Dec, confirm it: bookworm's 2.116.3 and trixie's 2.122.0 give all four, while unstable's 2.144.0 recommends compat 14, skips the misc:Depends check from compat 14 on because debhelper adds it, no longer asks for Priority in the source stanza, and reads watch format 5. Mentors' own "No VCS field present" goes away once the packaging is on salsa.debian.org.

   The RFS went out on 20 Dec as bug [#1158492](https://bugs.debian.org/1158492), in plain text and copied to debian-fonts, with two packaging questions for the Debian Fonts Team. It was tagged moreinfo while Tobias Frost reviewed the package, and my answer to his messages of 20 and 22 Dec is in its log. He removed the tag on 24 Dec at 11:19 UTC, so the request is waiting for a sponsor again. I am subscribed to the bug, so every message on it reaches me, including those sent only to the bug address.

   For the next upload I build the source package in the container, from the unpacked source, with `dpkg-buildpackage -S --no-sign`. As the first revision of 1.100, it includes the source tarball. I sign it on the Mac with `.venv/bin/python packaging/debsign.py dist/debian/fonts-kandilo_1.100-1_source.changes`, which does what debsign does (GnuPG asks for the passphrase once), and upload the signed files from a writable folder in the container, because dput writes a log next to the `.changes`. Debian's own `[mentors]` entry in `/etc/dput.cf` uploads over FTP, while mentors' instructions give an HTTPS entry, which is what `~/.dput.cf` in the container holds:

   ```
   [mentors]
   fqdn = mentors.debian.net
   incoming = /upload
   method = https
   allow_unsigned_uploads = 0
   progress_indicator = 2
   allowed_distributions = .*
   ```

   dput checks the signatures against the public key imported into the container from `../signing-key.asc`. While that key is untrusted there, it prints `Error checking signature from …: SignatureVerifyError: 0` and uploads anyway. The upload itself is `dput mentors fonts-kandilo_1.100-1_source.changes`. Afterwards I tell the RFS bug what changed, from Gmail in plain text mode and with no signature.
5. Mind the dates. New packages wait in Debian's NEW queue, often for weeks. Ubuntu 27.04 takes the package from Debian unstable if it is there by 25 Feb 2027. Debian 14 needs it in testing before the soft freeze on 15 Apr 2027.
6. Arch: the package passed Arch's tools on 20 Dec 2026 (see above). The same day the AUR had paused new accounts (HTTP 503, after a wave of automated sign-ups, with no date given); Arch announces the reopening on aur-general and its news feed, and asks people not to script retries against the page. Until then, Arch users can build `aur/PKGBUILD` with makepkg. With an AUR account, clone `ssh://aur@aur.archlinux.org/ttf-kandilo.git`, copy in `aur/PKGBUILD` and `aur/.SRCINFO`, check them with `makepkg --printsrcinfo` and `namcap`, then commit and push.
7. Fedora: first the maintainer's accounts, a Red Hat Bugzilla account (bugzilla.redhat.com) and a Fedora account (accounts.fedoraproject.org) with the same email; on the Fedora account, agree to the Fedora Project Contributor Agreement (the Agreements tab) and add an SSH key. The source RPM `kandilo-fonts-1.100-1.fc46.src.rpm` is on the release v1.100 since 20 Dec 2026, where the review request's SRPM URL points, and downloads byte-identical to `dist/fedora/`; attach a new one after any change to the package. Then file `drafts/fedora-review-request.txt` in Bugzilla as a Package Review that blocks FE-NEEDSPONSOR, with the Fedora username in it; and send `drafts/fedora-devel-intro.txt` to the devel list with the bug's number. Done on 21 Dec 2026: the review request is bug [2604526](https://bugzilla.redhat.com/show_bug.cgi?id=2604526) (Fedora account dragansah), and it blocks FE-NEEDSPONSOR (bug 177841); in Red Hat Bugzilla the Blocks field is under "Show advanced fields". Nine minutes later the Fedora Review Service built it in Copr on Rawhide x86_64 ([build 11573080](https://copr.fedorainfracloud.org/coprs/build/11573080), succeeded) and posted fedora-review's report: the tarball matches upstream and the packages install; its [!] items are the two font tools and "test in mock", which it leaves to the reviewer because it checks the packages Copr built; and its rpmlint 2.8.0 scores the six Cyrillic letters in the description as spelling errors (E), where rpmlint 2.10.0 in our own run called them warnings (W). To build again there, comment with new Spec and SRPM URLs or `[fedora-review-service-build]`. The devel list subscription was made with the subscribe form on the list's page (its "Sign in with Fedora" failed after login) and confirmed by email. The self-introduction went to the devel list on 21 Dec at 21:08 UTC, from the subscribed Sorsix address in plain text: [thread](https://lists.fedoraproject.org/archives/list/devel@lists.fedoraproject.org/thread/L5D2OXV5OP5E7I53NHOOUA5H5YWULK74/). A reviewer checks the package with fedora-review, and a sponsor adds the maintainer to the packager group. If nobody answers, ask on the devel list or offer a review swap on Fedora Discussion. After approval: `fedpkg request-repo`, import the source RPM, `fedpkg build`. To check the package again after a change, in a Fedora Rawhide container: `rpmdev-setuptree`, copy `fedora/kandilo-fonts.spec` to `~/rpmbuild/SPECS` and the four `fedora/61-*` files to `~/rpmbuild/SOURCES`, then run `spectool -g -C SOURCES SPECS/kandilo-fonts.spec`, `dnf builddep -y SPECS/kandilo-fonts.spec`, `rpmbuild -ba SPECS/kandilo-fonts.spec` and `rpmlint SPECS/kandilo-fonts.spec SRPMS/*.src.rpm RPMS/noarch/*.rpm` from `~/rpmbuild`, install the packages with dnf together with `harfbuzz-devel`, and run `fedora/check-installed.sh`.
8. Once Debian has the package, ask for it in `task-macedonian-desktop` (a bug against tasksel) and in Ubuntu's language-selector, so Macedonian installs get Kandilo by default.

## Choices still open

- The address in `Uploaders:`, `Upstream-Contact:`, both changelogs and the AUR `Maintainer` line, now dragan.sahpaski@sorsix.com.
- Whether `56-kandilo-sans.conf` should be on by default.
