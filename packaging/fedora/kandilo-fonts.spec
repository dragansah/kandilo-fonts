# SPDX-License-Identifier: MIT
Version: 1.100
Release: 1%{?dist}
URL:     https://www.kandilo.mk

%global fontlicense       OFL-1.1
%global fontlicenses      OFL.txt
%global fontdocs          README.md
%global fontdocsex        %{fontlicenses}

%global common_description %{expand:
Kandilo is a serif font made from Adobe's Source Serif 4, and Kandilo Sans a
sans-serif font made from Adobe's Source Sans 3. In text tagged as Macedonian,
their italic г, д, п, т and ѓ take the shapes taught in Macedonian schools,
and б keeps its usual shape. Both families are variable fonts with weights
from 200 to 900; Kandilo also has optical sizes from 8 to 60.}

%global fontfamily0       Kandilo
%global fontsummary0      Serif font with a Macedonian italic
%global fonts0            packaged/Kandilo.ttf packaged/Kandilo-Italic.ttf
%global fontconfs0        55-kandilo-fonts.conf
%global fontconfngs0      %{SOURCE10}
%global fontdescription0  %{expand:
%{common_description}

This package provides Kandilo and makes it the preferred serif font for
Macedonian text.}

%global fontfamily1       Kandilo MK
%global fontsummary1      Kandilo with the Macedonian italic forms by default
%global fonts1            packaged/KandiloMK.ttf packaged/KandiloMK-Italic.ttf
%global fontconfs1        %{SOURCE11}
%global fontdescription1  %{expand:
%{common_description}

This package provides Kandilo MK, which uses the Macedonian italic forms with
no language tag, for applications that cannot tag text by language.}

%global fontfamily2       Kandilo Sans
%global fontsummary2      Sans-serif font with a Macedonian italic
%global fonts2            packaged/KandiloSans.ttf packaged/KandiloSans-Italic.ttf
%global fontconfngs2      %{SOURCE12}
%global fontdescription2  %{expand:
%{common_description}

This package provides Kandilo Sans. It also installs
%{_fontconfig_templatedir}/55-kandilo-sans-fonts.conf, which makes
Kandilo Sans the preferred sans-serif font for Macedonian text. The rule is
off by default, because with a Macedonian locale it can also change the
desktop's interface font. To use it, link it into
~/.config/fontconfig/conf.d or %{_fontconfig_confdir}.}

%global fontfamily3       Kandilo Sans MK
%global fontsummary3      Kandilo Sans with the Macedonian italic forms by default
%global fonts3            packaged/KandiloSansMK.ttf packaged/KandiloSansMK-Italic.ttf
%global fontconfs3        %{SOURCE13}
%global fontdescription3  %{expand:
%{common_description}

This package provides Kandilo Sans MK, which uses the Macedonian italic forms
with no language tag, for applications that cannot tag text by language.}

Source0:  https://github.com/dragansah/kandilo-fonts/releases/download/v%{version}/kandilo-%{version}.tar.xz
# The generic family of each family. gen-fontconf also offers a family as
# its generic family for all text; the MK editions only fall back to theirs,
# since their italic forms are meant for Macedonian, so their rules are
# written by hand.
Source10: 61-%{fontpkgname0}.xml
Source11: 61-%{fontpkgname1}.conf
Source12: 61-%{fontpkgname2}.xml
Source13: 61-%{fontpkgname3}.conf

# Both families are built from the Adobe sources that the release carries
# in upstream/.
BuildRequires: python3-devel
BuildRequires: python3dist(brotli)
BuildRequires: python3dist(fontmake)
BuildRequires: python3dist(fonttools)
BuildRequires: python3dist(pytest)
BuildRequires: python3dist(uharfbuzz)

%fontpkg -a

%fontmetapkg

%prep
%autosetup -n kandilo-%{version}

%build
# This only checks the bundled Adobe sources against their pinned commits;
# nothing is downloaded.
scripts/fetch_upstream.sh
%{python3} scripts/build.py
%{python3} scripts/build_sans.py
# Upstream builds variable fonts only, so there are no static instances to
# package. The file names lose their axis tags: Kandilo[opsz,wght].ttf
# becomes Kandilo.ttf. fonts/ttf stays as built, for the tests in %%check.
mkdir packaged
for f in fonts/ttf/*.ttf; do
  cp -p "$f" "packaged/$(basename "$f" | sed 's/\[[a-z,]*\]//')"
done
# Fedora's default serif and sans-serif rules are 56-google-noto-*.conf, so
# the Macedonian preferences must sort before them to take effect.
cp -p fontconfig/56-kandilo.conf 55-kandilo-fonts.conf
cp -p fontconfig/56-kandilo-sans.conf 55-kandilo-sans-fonts.conf
%fontbuild -a
# fc-scan reports each variable font as a whole with no full name, which
# leaves an empty <font> in the generated AppStream files.
sed -i '/^ *<font><\/font>$/d' %{fontorg}.*.metainfo.xml

%install
%fontinstall -a
# Off by default: installed for users to turn on, so it is not linked into
# %%{_fontconfig_confdir}.
install -m 0644 -p 55-kandilo-sans-fonts.conf %{buildroot}%{_fontconfig_templatedir}/
echo '"%{_fontconfig_templatedir}/55-kandilo-sans-fonts.conf"' >> '%{fontfilelist2}'

%check
%fontcheck -a
%{python3} -m pytest -q -p no:cacheprovider tests

%fontfiles -a

%changelog
* Sun Dec 20 2026 Dragan Shahpaski <dragan.sahpaski@sorsix.com> - 1.100-1
- Initial package
