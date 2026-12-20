#!/usr/bin/env python3
"""Build the family from the pinned Source Serif 4 sources.

    scripts/fetch_upstream.sh            # once: the pinned upstream sources
    .venv/bin/python scripts/build.py    # patch, compile, Macedonian edition, web fonts
    .venv/bin/python -m pytest tests     # shaping regression tests

Every change to Adobe's sources happens here, on a copy in build/src. Each text
replacement must match exactly as often as expected, so an upstream change stops
the build instead of silently skipping a fix.

What the patch does:
- names: the family name from font.toml (the OFL reserves "Source"); our
  copyright first, then Adobe's copyright and trademark notices, which must stay
  (OFL FAQ 3.1, 3.7); the designer and designer URL from font.toml, with credit
  to Frank Grießhammer; no Adobe manufacturer, URL or vendor ID;
- italic: a Macedonian locl lookup (г д п т ѓ, and б if chosen) instead of the
  shared Serbian one, a real ѓ glyph (gje.mkd), the same lookup as ss04
  "Cyrillic: Macedonian alternates", ss02 relabelled "Serbian";
- roman: Macedonian keeps the ordinary upright б (upstream gave it the Serbian б);
- both: 'MKD ' declared globally, so every feature also works under lang="mk".
"""

from __future__ import annotations

import argparse
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tomllib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.recordingPen import RecordingPointPen
from fontTools.ttLib import TTFont
from fontTools.ufoLib.glifLib import GlyphSet

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "upstream" / "source-serif"
BUILD = ROOT / "build"
SRC = BUILD / "src"
VF = BUILD / "vf"
OUT_TTF = ROOT / "fonts" / "ttf"
OUT_WEB = ROOT / "fonts" / "webfonts"

CFG = tomllib.loads((ROOT / "font.toml").read_text(encoding="utf-8"))
FAMILY = CFG["family"]["name"]
PS = CFG["family"]["ps_name"]
SUFFIX = CFG["family"]["edition_suffix"]
VERSION = CFG["family"]["version"]
HOLDER = CFG["family"]["copyright_holder"]
AUTHOR = CFG["family"]["designer"]
AUTHOR_URL = CFG["family"]["designer_url"]
VENDOR = CFG["family"]["vendor_id"]
GJE = CFG["macedonian"]["gje"]
ITALIC_BE = CFG["macedonian"]["italic_be"]

if "source" in (FAMILY + PS + SUFFIX).lower():
    sys.exit("font.toml: the OFL reserves the name 'Source' for Adobe")
assert re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", PS), "ps_name: letters and digits only"
assert re.fullmatch(r"[A-Za-z0-9]+", SUFFIX), "edition_suffix: letters and digits only"
assert re.fullmatch(r"\d+\.\d{3}", VERSION), "version: like 1.100"
assert re.fullmatch(r"[ -~]{4}", VENDOR), "vendor_id: four ASCII characters"
assert GJE in ("bar", "nobar"), "macedonian.gje: bar or nobar"
assert ITALIC_BE in ("6", "delta"), "macedonian.italic_be: 6 or delta"

SLOPES = ("Roman", "Italic")
OUT_NAMES = {  # main family, Macedonian edition
    "Roman": (f"{PS}[opsz,wght]", f"{PS}{SUFFIX}[opsz,wght]"),
    "Italic": (f"{PS}-Italic[opsz,wght]", f"{PS}{SUFFIX}-Italic[opsz,wght]"),
}

UPSTREAM_COPYRIGHT = "© 2014 - 2023 Adobe (http://www.adobe.com/), with Reserved Font Name ‘Source’."
# The author's line comes first, at his request (16 Dec 2026). Adobe's notice must stay in
# every copy (OFL condition 2): the glyph drawings are Adobe's.
COPYRIGHT = f"© 2026 {HOLDER} (Macedonian forms). {UPSTREAM_COPYRIGHT}"
# OFL FAQ 3.7: trademark notices must remain in derivative fonts.
TRADEMARK = "Source is a trademark of Adobe in the United States and/or other countries."
# The original design is Frank Grießhammer's; credit him by name only, since the OFL
# reserves "Source" (the description names Source Serif 4, which OFL FAQ 5.3 allows).
DESIGNER = f"{AUTHOR}, based on the design by Frank Grießhammer"
DESCRIPTION = (f"{FAMILY}: Source Serif 4 by Frank Grießhammer (Adobe) with complete Macedonian "
               "italic forms (г д п т ѓ) under the Macedonian language tag and stylistic set 4.")
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
LICENSE_URL = "https://openfontlicense.org"

# Italic letters that change under Macedonian, design glyph names. ghe.srb is ī,
# de.srb the g-form, pe.srb ū, te.srb ш̄: Adobe drew them for Serbian, and
# Macedonian schools teach the same shapes. gje.mkd is built below.
MKD_PAIRS = [("ghe", "ghe.srb"), ("de", "de.srb"), ("pe", "pe.srb"), ("te", "te.srb"), ("gje", "gje.mkd")]
if ITALIC_BE == "delta":
    MKD_PAIRS.insert(0, ("be", "be.srb"))

MIN_GAP = 30  # units between the bar of ѓ and its acute

WIN_LANG = {"ru": 0x0419, "bg": 0x0402, "sr": 0x0C1A, "mk": 0x042F}
SS_NAMES = {
    "ss02": {"en": "Cyrillic: Serbian alternates",
             "ru": "Кириллица: варианты для сербского",
             "bg": "Кирилица: варианти за сръбски",
             "sr": "Ћирилица: опције за српски",
             "mk": "Кирилица: опции за српски"},
    "ss04": {"en": "Cyrillic: Macedonian alternates",
             "ru": "Кириллица: варианты для македонского",
             "bg": "Кирилица: варианти за македонски",
             "sr": "Ћирилица: опције за македонски",
             "mk": "Кирилица: опции за македонски"},
}


# ---------------------------------------------------------------- helpers

def fea_string(s: str) -> str:
    """A feature-file string for Windows names: \\XXXX for anything outside printable ASCII."""
    return "".join(c if 32 <= ord(c) < 127 and c not in '"\\' else f"\\{ord(c):04X}" for c in s)


def edit(path: Path, *subs: tuple[str, str, int]) -> None:
    """Apply regex substitutions; each must match exactly the given number of times."""
    text = path.read_text(encoding="utf-8")
    for pattern, repl, count in subs:
        text, n = re.subn(pattern, lambda m, r=repl: r, text, flags=re.M | re.S)
        if n != count:
            sys.exit(f"patch failed in {path.relative_to(ROOT)}: {pattern!r} matched {n} times, expected {count}")
    path.write_text(text, encoding="utf-8")


def feature_names(names: dict[str, str]) -> str:
    lines = ["    featureNames {", f'        name "{fea_string(names["en"])}";']
    for lang, lang_id in WIN_LANG.items():
        lines.append(f"        # {names[lang]}")
        lines.append(f'        name 3 1 0x{lang_id:04X} "{fea_string(names[lang])}";')
    lines.append("    };")
    return "\n".join(lines)


def load_plist(path: Path) -> dict:
    with path.open("rb") as f:
        return plistlib.load(f)


def dump_plist(path: Path, data: dict) -> None:
    with path.open("wb") as f:
        plistlib.dump(data, f)


def masters(slope: str) -> list[Path]:
    ds = DesignSpaceDocument.fromfile(SRC / slope / f"SourceSerif4Variable-{slope}.designspace")
    return [Path(s.path) for s in ds.sources]


# ---------------------------------------------------------------- patch steps

def copy_sources() -> None:
    if not (UPSTREAM / "Italic").is_dir():
        sys.exit("no upstream sources: run scripts/fetch_upstream.sh first")
    shutil.rmtree(SRC, ignore_errors=True)
    SRC.parent.mkdir(parents=True, exist_ok=True)
    # APFS clone where possible: a 160 MB copy in about a second
    if subprocess.run(["cp", "-cR", str(UPSTREAM), str(SRC)], capture_output=True).returncode != 0:
        shutil.copytree(UPSTREAM, SRC, ignore=shutil.ignore_patterns(".git"))
    shutil.rmtree(SRC / ".git", ignore_errors=True)


def patch_family_fea() -> None:
    names = SRC / "familynameIDs.fea"
    ids = sorted(int(i) for i in re.findall(r"^nameid (\d+)", names.read_text(encoding="utf-8"), flags=re.M))
    if ids != [0, 7, 8, 9, 11, 13, 14]:
        sys.exit(f"familynameIDs.fea changed upstream (name IDs {ids}); review the naming patch")
    if f'nameid 7 "{TRADEMARK}";' not in names.read_text(encoding="utf-8"):
        sys.exit("familynameIDs.fea: Adobe's trademark notice changed upstream; copy the new wording")
    names.write_text(
        "# Rewritten by scripts/build.py. Adobe's copyright and trademark notices stay\n"
        "# (OFL FAQ 3.1, 3.7); its manufacturer and URL go.\n"
        f'nameid 0 "{fea_string(COPYRIGHT)}";\n'
        f'nameid 7 "{fea_string(TRADEMARK)}";\n'
        f'nameid 9 "{fea_string(DESIGNER)}";\n'
        f'nameid 12 "{AUTHOR_URL}";\n'
        f'nameid 13 "{fea_string(LICENSE)}";\n'
        f'nameid 14 "{LICENSE_URL}";\n',
        encoding="utf-8")
    edit(SRC / "familyVersion.fea", (r"^FontRevision \d+\.\d+;", f"FontRevision {VERSION};", 1))
    edit(SRC / "familyOS2.fea", (r'^Vendor "ADBO";', f'Vendor "{VENDOR}";', 1))
    edit(SRC / "Roman" / "nameIDs.fea", (r'^nameid 25 "SourceSerif4Roman";', f'nameid 25 "{PS}Roman";', 1))
    edit(SRC / "Italic" / "nameIDs.fea", (r'^nameid 25 "SourceSerif4Italic";', f'nameid 25 "{PS}Italic";', 1))


def patch_gsub() -> None:
    mkd_langsys = (r"^languagesystem cyrl SRB;[^\n]*$",
                   "languagesystem cyrl SRB; # Serbian\n"
                   "languagesystem cyrl MKD; # Macedonian, declared globally so every feature works under it",
                   1)
    ss02_names = (r"(?<=^feature ss02 \{\n)\s*featureNames \{.*?\n    \};", feature_names(SS_NAMES["ss02"]), 1)

    # Roman: Macedonian upright forms are the defaults. Upstream sent Macedonian
    # through the Serbian lookup, which swaps in the Serbian upright б.
    edit(SRC / "Roman" / "familyGSUB.fea",
         mkd_langsys,
         (r"language MKD include_dflt;\s*lookup SRB_MKD_CYRILLIC;",
          "language MKD include_dflt;\n"
          "            # Macedonian upright forms are the defaults: no Serbian б.\n", 1),
         ss02_names)

    src = " ".join(a for a, _ in MKD_PAIRS)
    dst = " ".join(b for _, b in MKD_PAIRS)
    edit(SRC / "Italic" / "familyGSUB.fea",
         mkd_langsys,
         (r"language MKD include_dflt;\s*lookup SRB_MKD_CYRILLIC;",
          "language MKD include_dflt;\n"
          "            lookup MKD_CYRILLIC { # Macedonian italic forms\n"
          f"                sub [ {src} ] by\n"
          f"                    [ {dst} ];\n"
          "            } MKD_CYRILLIC;\n", 1),
         (r"^    feature ss03;$", "    feature ss03;\n    feature ss04;", 1),  # in aalt
         ss02_names,
         (r"^\} ss03;$",
          "} ss03;\n\n\n"
          "#--------------------------------------\n"
          "feature ss04 { # the Macedonian forms in any language, for apps that cannot tag text\n"
          f"{feature_names(SS_NAMES['ss04'])}\n\n"
          "    lookup MKD_CYRILLIC;\n\n"
          "} ss04;", 1))


def patch_kerning_classes(path: Path) -> None:
    """Kern ѓ like г: gje.mkd joins ghe.srb's left and right classes."""
    text = path.read_text(encoding="utf-8")
    text, n = re.subn(r"^(@MMK_[LR]_CYR_yi = \[yi ghe\.srb)\];$", r"\1 gje.mkd];", text, flags=re.M)
    if n != 2:
        sys.exit(f"patch failed in {path}: ghe.srb kerning classes matched {n} times, expected 2")
    path.write_text(text, encoding="utf-8")


def patch_designspaces() -> None:
    for slope in SLOPES:
        ds = SRC / slope / f"SourceSerif4Variable-{slope}.designspace"
        text = ds.read_text(encoding="utf-8")
        text, n = re.subn(r'postscriptfontname="SourceSerif4Variable-', f'postscriptfontname="{PS}-', text)
        if n < 30:
            sys.exit(f"{ds.name}: expected the named instances, renamed only {n}")
        text, n = re.subn(r'familyname="Source Serif 4 Variable"', f'familyname="{FAMILY}"', text)
        if n != 1:
            sys.exit(f"{ds.name}: familyname matched {n} times, expected 1")
        if re.search(r'\b(familyname|stylename|stylemapfamilyname|postscriptfontname)="[^"]*Source', text):
            sys.exit(f"{ds.name}: a name attribute still says Source")
        ds.write_text(text, encoding="utf-8")


def patch_fontinfo(ufo: Path, italic: bool) -> None:
    path = ufo / "fontinfo.plist"
    info = load_plist(path)
    style = "Italic" if italic else "Regular"
    major, minor = VERSION.split(".")
    info.update({
        "familyName": FAMILY,
        "styleName": style,
        "styleMapFamilyName": FAMILY,
        "styleMapStyleName": style.lower(),
        "postscriptFontName": f"{PS}-{style}",
        "postscriptFullName": f"{FAMILY} {style}",
        "copyright": COPYRIGHT,
        "trademark": TRADEMARK,
        "openTypeNameDesigner": DESIGNER,
        "openTypeNameDesignerURL": AUTHOR_URL,
        "openTypeNameDescription": DESCRIPTION,
        "openTypeNameLicense": LICENSE,
        "openTypeNameLicenseURL": LICENSE_URL,
        "openTypeOS2VendorID": VENDOR,
        "versionMajor": int(major),
        "versionMinor": int(minor),
    })
    for key in ("openTypeNameManufacturer", "openTypeNameManufacturerURL",
                "openTypeNamePreferredFamilyName", "openTypeNamePreferredSubfamilyName",
                "openTypeNameUniqueID", "openTypeNameVersion"):
        info.pop(key, None)
    dump_plist(path, info)


class _Glyph:
    """Just enough of a glyph object for glifLib.GlyphSet.writeGlyph."""
    def __init__(self, width: float):
        self.width = width
        self.unicodes: list[int] = []
        self.anchors: list[dict] = []
        self.lib = {"public.markColor": "1,0.6,0,0.4"}
        self.note = "Macedonian italic ѓ, built by scripts/build.py"


def add_gje(ufo: Path) -> None:
    """gje.mkd: ѓ as the Macedonian г plus an acute, its own glyph, never Latin í."""
    glyphs = GlyphSet(str(ufo / "glyphs"))

    def read(name: str):
        glyph = _Glyph(0)
        pen = RecordingPointPen()
        glyphs.readGlyph(name, glyph, pen)
        components = [args for op, args, _ in pen.value if op == "addComponent"]
        has_contours = any(op == "beginPath" for op, _, _ in pen.value)
        return glyph, components, has_contours

    def offsets(name: str) -> list[tuple[str, float, float]]:
        """Leaf components of a composite, with their accumulated offsets."""
        out = []
        for base, (xx, xy, yx, yy, dx, dy) in read(name)[1]:
            assert (xx, xy, yx, yy) == (1, 0, 0, 1), f"{name}: scaled component"
            _, child_components, child_contours = read(base)
            if child_components and not child_contours:
                out += [(b, x + dx, y + dy) for b, x, y in offsets(base)]
            else:
                out.append((base, dx, dy))
        return out

    def anchor(name: str, anchor_name: str) -> tuple[float, float]:
        for a in read(name)[0].anchors:
            if a["name"] == anchor_name:
                return a["x"], a["y"]
        raise KeyError(f"{name} has no anchor {anchor_name}")

    def y_bounds(name: str) -> tuple[float, float]:
        """Lowest and highest on-curve or off-curve y of a glyph drawn with contours only."""
        pen = RecordingPointPen()
        glyphs.readGlyph(name, None, pen)
        ys = [args[0][1] for op, args, _ in pen.value if op == "addPoint"]
        assert ys and not any(op == "addComponent" for op, _, _ in pen.value), name
        return min(ys), max(ys)

    acute_x, acute_y = anchor("acutecmb", "_aboveLC")
    if GJE == "bar":
        leaves = offsets("ghe.srb")
        assert [b for b, _, _ in leaves] == ["dotlessi", "macroncmb"], f"ghe.srb is now {leaves}"
        _, mx, my = leaves[1]
        ax, ay = anchor("macroncmb", "aboveLC")      # where a mark stacks on the macron
        base, width = "ghe.srb", read("ghe.srb")[0].width
        dx, dy = mx + ax - acute_x, my + ay - acute_y
        # Adobe's stacking anchor leaves the acute 14 units above the bar in
        # Caption Black; keep at least MIN_GAP so the two never touch in print.
        gap = (y_bounds("acutecmb")[0] + dy) - (y_bounds("macroncmb")[1] + my)
        dy += max(0, MIN_GAP - gap)
    else:
        ax, ay = anchor("dotlessi", "aboveLC")
        base, width = "dotlessi", read("dotlessi")[0].width
        dx, dy = ax - acute_x, ay - acute_y

    def draw(pen):
        pen.addComponent(base, (1, 0, 0, 1, 0, 0))
        pen.addComponent("acutecmb", (1, 0, 0, 1, round(dx), round(dy)))

    glyphs.writeGlyph("gje.mkd", _Glyph(width), draw)
    glyphs.writeContents()

    lib_path = ufo / "lib.plist"
    lib = load_plist(lib_path)
    order = lib["public.glyphOrder"]
    if "gje.mkd" not in order:
        order.insert(order.index("te.srb") + 1, "gje.mkd")
    lib["public.postscriptNames"]["gje.mkd"] = "uni0453.mkd"
    dump_plist(lib_path, lib)


def patch_sources() -> None:
    patch_family_fea()
    patch_gsub()
    patch_designspaces()
    for slope in SLOPES:
        for ufo in masters(slope):
            patch_fontinfo(ufo, italic=slope == "Italic")
            if slope == "Italic":
                add_gje(ufo)
    for ufo in masters("Italic"):
        feature_text = (ufo / "features.fea").read_text(encoding="utf-8")
        (kern,) = re.findall(r"include \((\.\./\.\./\.\./Instances/[^)]+/kern\.fea)\);", feature_text)
        patch_kerning_classes((ufo.parent / kern).resolve())


# ---------------------------------------------------------------- compile

def compile_vf(slope: str) -> Path:
    VF.mkdir(parents=True, exist_ok=True)
    out = VF / f"{slope}.ttf"
    log = VF / f"{slope}.log"
    cmd = [sys.executable, "-m", "fontmake",
           "-m", str(SRC / slope / f"SourceSerif4Variable-{slope}.designspace"),
           "-o", "variable", "--production-names", "--feature-writer", "None",
           "--output-path", str(out)]
    with log.open("w") as f:
        if subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode != 0:
            sys.exit(f"fontmake failed for {slope}; see {log}")
    return out


def production_names() -> dict[str, str]:
    lib = load_plist(masters("Italic")[0] / "lib.plist")
    return lib["public.postscriptNames"]


def rename_edition(font: TTFont, family: str = FAMILY, ps: str = PS) -> None:
    """Family "X" becomes "X MK", PostScript "X" becomes "XMK", instances included."""
    new_family, new_ps = f"{family} {SUFFIX}", f"{ps}{SUFFIX}"
    ps_ids = {3, 6, 25} | {i.postscriptNameID for i in font["fvar"].instances
                           if i.postscriptNameID not in (None, 0xFFFF)}
    family_ids = {1, 4, 16, 18, 21}
    for rec in font["name"].names:
        text = rec.toUnicode()
        if rec.nameID in ps_ids:
            assert ps in text, (rec.nameID, text)
            rec.string = text.replace(ps, new_ps, 1)
        elif rec.nameID in family_ids:
            assert text.startswith(family), (rec.nameID, text)
            rec.string = new_family + text[len(family):]


def finish(built: dict[str, Path]) -> None:
    OUT_TTF.mkdir(parents=True, exist_ok=True)
    OUT_WEB.mkdir(parents=True, exist_ok=True)
    sans = CFG["sans"]["ps_name"]  # scripts/build_sans.py owns those files
    for stale in [*OUT_TTF.glob("*.ttf"), *OUT_WEB.glob("*.woff2")]:  # e.g. files under an old name
        if not stale.name.startswith(sans):
            stale.unlink()
    licence = (ROOT / "OFL.txt").read_text(encoding="utf-8")
    if not licence.startswith(f"Copyright 2026 {HOLDER} (Macedonian forms).\nCopyright 2014 - 2023 Adobe"):
        sys.exit("OFL.txt: start it with our copyright line (copyright_holder in font.toml), then Adobe's")
    shutil.copyfile(ROOT / "OFL.txt", OUT_TTF.parent / "OFL.txt")  # the licence travels with the fonts
    prod = production_names()
    swap = {0x0433: "ghe.srb", 0x0434: "de.srb", 0x043F: "pe.srb", 0x0442: "te.srb", 0x0453: "gje.mkd"}
    if ITALIC_BE == "delta":
        swap[0x0431] = "be.srb"

    for slope, path in built.items():
        main_name, edition_name = OUT_NAMES[slope]
        shutil.copyfile(path, OUT_TTF / f"{main_name}.ttf")

        web = TTFont(path)
        web.flavor = "woff2"
        web.save(OUT_WEB / f"{main_name}.woff2")

        # The Macedonian edition: the same font with Macedonian forms as the
        # defaults, for InDesign, Figma and Word, which cannot tag Macedonian.
        edition = TTFont(path)
        if slope == "Italic":
            glyph_order = set(edition.getGlyphOrder())
            for table in edition["cmap"].tables:
                if table.isUnicode():
                    for cp, design in swap.items():
                        if cp in table.cmap:
                            assert prod[design] in glyph_order, prod[design]
                            table.cmap[cp] = prod[design]
        rename_edition(edition)
        edition.save(OUT_TTF / f"{edition_name}.ttf")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skip-compile", action="store_true", help="patch build/src only")
    args = parser.parse_args()

    # Fixed font timestamps (15 Dec 2026), so an unchanged rebuild gives identical files.
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1797292800")
    copy_sources()
    patch_sources()
    print(f"patched sources in {SRC.relative_to(ROOT)}")
    if args.skip_compile:
        return
    with ThreadPoolExecutor(max_workers=2) as pool:
        built = dict(zip(SLOPES, pool.map(compile_vf, SLOPES)))
    finish(built)
    for path in sorted(OUT_TTF.glob("*.ttf")) + sorted(OUT_WEB.glob("*.woff2")):
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
