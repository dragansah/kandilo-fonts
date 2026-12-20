#!/usr/bin/env python3
"""Build Kandilo Sans from the pinned Source Sans 3 sources.

    scripts/fetch_upstream.sh                 # once: the pinned upstream sources
    .venv/bin/python scripts/build_sans.py    # patch, compile, Macedonian edition, web fonts
    .venv/bin/python -m pytest tests          # shaping regression tests

Kandilo Sans is the serif's companion: Adobe drew Source Serif to go with
Source Sans. The patch follows scripts/build.py and reuses its settings and
helpers; it works on a copy in build/sans/src and never touches the serif.

What the patch does:
- names: the family name from font.toml [sans] (the OFL reserves "Source"); our
  copyright first, then Adobe's copyright and trademark notices, which must stay;
  the designer and designer URL from font.toml, with credit to Paul D. Hunt; no
  Adobe manufacturer, URL or vendor ID;
- italic: under the Macedonian language tag, the italic г д п т ѓ Adobe drew
  (ghe.c de.c pe.c te.c gje.c) and the ordinary б, unless font.toml chooses the
  δ-form (upstream switched б there too); the same forms as stylistic set 11
  "Cyrillic: Macedonian alternates", since sets 1 to 10 are taken;
- upright: no change, its Macedonian forms are the defaults upstream too;
- both: the default instance moves from ExtraLight to Regular, as in the serif,
  so an app that ignores font variations shows Regular.
"""

from __future__ import annotations

import argparse
import importlib.util
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import uharfbuzz as hb
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("kandilo_serif_build", HERE / "build.py")
serif = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(serif)  # settings and helpers; its main() does not run

ROOT = serif.ROOT
UPSTREAM = ROOT / "upstream" / "source-sans"
SRC = ROOT / "build" / "sans" / "src"
VF = ROOT / "build" / "sans" / "vf"
OUT_TTF, OUT_WEB = serif.OUT_TTF, serif.OUT_WEB

FAMILY = serif.CFG["sans"]["name"]
PS = serif.CFG["sans"]["ps_name"]
SUFFIX, VERSION, VENDOR = serif.SUFFIX, serif.VERSION, serif.VENDOR

if "source" in (FAMILY + PS).lower():
    sys.exit("font.toml: the OFL reserves the name 'Source' for Adobe")
assert re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", PS), "sans.ps_name: letters and digits only"
if serif.GJE != "bar":
    sys.exit("font.toml: gje = nobar is not built for Kandilo Sans yet; its ѓ is Adobe's ī with an acute")

SLOPES = ("Upright", "Italic")
OUT_NAMES = {  # main family, Macedonian edition
    "Upright": (f"{PS}[wght]", f"{PS}{SUFFIX}[wght]"),
    "Italic": (f"{PS}-Italic[wght]", f"{PS}{SUFFIX}-Italic[wght]"),
}
DEFAULT_WGHT = 400  # Regular; upstream's default is ExtraLight (200)

UPSTREAM_COPYRIGHT = "© 2023 Adobe (http://www.adobe.com/), with Reserved Font Name ‘Source’"
COPYRIGHT = f"© 2026 {serif.HOLDER} (Macedonian forms). {UPSTREAM_COPYRIGHT}"
# Adobe's line in Source Sans 3's LICENSE.md, which OFL.txt must carry too
LICENCE_LINE = "Copyright 2010-2024 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'."
DESIGNER = f"{serif.AUTHOR}, based on the design by Paul D. Hunt"
DESCRIPTION = (f"{FAMILY}: Source Sans 3 by Paul D. Hunt (Adobe) with complete Macedonian "
               "italic forms (г д п т ѓ) under the Macedonian language tag and stylistic set 11.")

# Italic letters that change under Macedonian, design glyph names: Adobe's
# cursive forms, ghe.c ī, de.c the g-form, pe.c ū, te.c ш̄, gje.c ī with an acute.
MKD_PAIRS = [("ghe", "ghe.c"), ("de", "de.c"), ("pe", "pe.c"), ("te", "te.c"), ("gje", "gje.c")]
if serif.ITALIC_BE == "delta":
    MKD_PAIRS.insert(0, ("be", "be.c"))

# Text shaped to check that moving the default instance changed no positions
CHECK_TEXT = ("АБВГДЃЕЖЗЅИЈКЛЉМНЊОПРСТЌУФХЦЧЏШ абвгдѓежзѕијклљмнњопрстќуфхцчџш "
              "ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789 "
              "„Ѓаво“, ТАВА, Тоа, гоа, ѓо, Ѓ., Г.: VAT, To, Ty, “A” fi fl ffi 1/2")


def edit(path: Path, *subs: tuple[str, str, int]) -> None:
    serif.edit(path, *subs)


def masters(slope: str) -> list[Path]:
    ds = DesignSpaceDocument.fromfile(SRC / slope / f"SourceSans3VF-{slope}.designspace")
    return [Path(s.path) for s in ds.sources]


# ---------------------------------------------------------------- patch steps

def copy_sources() -> None:
    if not (UPSTREAM / "Italic").is_dir():
        sys.exit("no upstream sources: run scripts/fetch_upstream.sh first")
    shutil.rmtree(SRC, ignore_errors=True)
    SRC.parent.mkdir(parents=True, exist_ok=True)
    if subprocess.run(["cp", "-cR", str(UPSTREAM), str(SRC)], capture_output=True).returncode != 0:
        shutil.copytree(UPSTREAM, SRC, ignore=shutil.ignore_patterns(".git"))
    shutil.rmtree(SRC / ".git", ignore_errors=True)


def patch_names() -> None:
    names = SRC / "familynameIDs.fea"
    text = names.read_text(encoding="utf-8")
    ids = sorted(int(i) for i in re.findall(r"^nameid (\d+)", text, flags=re.M))
    if ids != [0, 7, 8, 9, 11, 13, 14]:
        sys.exit(f"familynameIDs.fea changed upstream (name IDs {ids}); review the naming patch")
    if f'nameid 0 "{UPSTREAM_COPYRIGHT}";' not in text:
        sys.exit("familynameIDs.fea: Adobe's copyright notice changed upstream; copy the new wording")
    if f'nameid 7 "{serif.TRADEMARK}";' not in text:
        sys.exit("familynameIDs.fea: Adobe's trademark notice changed upstream; copy the new wording")
    fea = serif.fea_string
    names.write_text(
        "# Rewritten by scripts/build_sans.py. Adobe's copyright and trademark notices stay\n"
        "# (OFL FAQ 3.1, 3.7); its manufacturer and URL go.\n"
        f'nameid 0 "{fea(COPYRIGHT)}";\n'
        f'nameid 7 "{fea(serif.TRADEMARK)}";\n'
        f'nameid 9 "{fea(DESIGNER)}";\n'
        f'nameid 12 "{serif.AUTHOR_URL}";\n'
        f'nameid 13 "{fea(serif.LICENSE)}";\n'
        f'nameid 14 "{serif.LICENSE_URL}";\n',
        encoding="utf-8")
    edit(SRC / "familyTables.fea", (r"FontRevision \d+\.\d+;", f"FontRevision {VERSION};", 1))
    edit(SRC / "familyOS2.fea", (r'^Vendor "ADBO";', f'Vendor "{VENDOR}";', 1))
    for slope in SLOPES:
        edit(SRC / slope / "Poles" / "nameIDs.fea",
             (rf'^nameid 25 "SourceSans3{slope}";', f'nameid 25 "{PS}{slope}";', 1))


def patch_gsub() -> None:
    # Upright: Macedonian already takes the default forms; stop if that changes.
    upright = (SRC / "Upright" / "locl_cyrl.fea").read_text(encoding="utf-8")
    if not re.search(r"^language MKD include_dflt;[^\n]*\s*\Z", upright, flags=re.M):
        sys.exit("Upright/locl_cyrl.fea: upstream now gives Macedonian upright lookups; review them")

    keep_be = serif.ITALIC_BE == "delta"
    mkd = "\tlookup CYRILLIC_BE_LC_CURSIVE;\n" if keep_be else ""
    edit(SRC / "Italic" / "locl_cyrl.fea",
         (r"^language MKD include_dflt;[^\n]*\n\s*lookup CYRILLIC_BE_LC_CURSIVE;\s*lookup SRB_CURSIVE;[^\n]*$",
          "language MKD include_dflt; # Macedonian\n"
          + ("" if keep_be else "\t# Kandilo Sans: Macedonian keeps the ordinary б (font.toml italic_be).\n")
          + mkd + "\tlookup SRB_CURSIVE; # г д п т ѓ\n", 1))

    # ss11, defined ahead of Adobe's Cyrillic alternates (cv12 onwards), so that it
    # also wins over Bulgarian locl; Adobe's composition of ѓ (ccmp) runs before it.
    (SRC / "Italic" / "kandilo.fea").write_text(
        "# Added by scripts/build_sans.py: the Macedonian italic forms in any language,\n"
        "# for apps that cannot tag text. Stylistic sets 1 to 10 are Adobe's.\n"
        "feature ss11 {\n"
        f"{serif.feature_names(serif.SS_NAMES['ss04'])}\n\n"
        "    lookup MKD_ALTERNATES {\n"
        f"        sub [ {' '.join(a for a, _ in MKD_PAIRS)} ] by [ {' '.join(b for _, b in MKD_PAIRS)} ];\n"
        "    } MKD_ALTERNATES;\n"
        "} ss11;\n",
        encoding="utf-8")
    (SRC / "Upright" / "kandilo.fea").write_text(
        "# Added by scripts/build_sans.py. The upright needs nothing: its Macedonian\n"
        "# forms are the defaults.\n", encoding="utf-8")
    edit(SRC / "familyGSUB.fea",
         (r"^feature cv12 \{",
          "include (../../kandilo.fea); # Kandilo: ss11 in the italic, nothing in the upright\n\n"
          "#--------------------------------------\n"
          "feature cv12 {", 1))


def patch_designspaces() -> None:
    for slope in SLOPES:
        ds = SRC / slope / f"SourceSans3VF-{slope}.designspace"
        text = ds.read_text(encoding="utf-8")
        text, n = re.subn(r'postscriptfontname="SourceSans3VF-', f'postscriptfontname="{PS}-', text)
        if n != 7:
            sys.exit(f"{ds.name}: expected the 7 named instances, renamed {n}")
        text, n = re.subn(r'familyname="Source Sans 3 VF"', f'familyname="{FAMILY}"', text)
        if n != 1:
            sys.exit(f"{ds.name}: familyname matched {n} times, expected 1")
        if re.search(r'\b(familyname|stylename|stylemapfamilyname|postscriptfontname)="[^"]*Source', text):
            sys.exit(f"{ds.name}: a name attribute still says Source")
        ds.write_text(text, encoding="utf-8")


def patch_fontinfo(ufo: Path, italic: bool) -> None:
    path = ufo / "fontinfo.plist"
    info = serif.load_plist(path)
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
        "trademark": serif.TRADEMARK,
        "openTypeNameDesigner": DESIGNER,
        "openTypeNameDesignerURL": serif.AUTHOR_URL,
        "openTypeNameDescription": DESCRIPTION,
        "openTypeNameLicense": serif.LICENSE,
        "openTypeNameLicenseURL": serif.LICENSE_URL,
        "openTypeOS2VendorID": VENDOR,
        "versionMajor": int(major),
        "versionMinor": int(minor),
    })
    for key in ("openTypeNameManufacturer", "openTypeNameManufacturerURL",
                "openTypeNamePreferredFamilyName", "openTypeNamePreferredSubfamilyName",
                "openTypeNameUniqueID", "openTypeNameVersion", "macintoshFONDName"):
        info.pop(key, None)
    left = [k for k, v in info.items() if isinstance(v, str) and "Source" in v and k not in ("copyright", "trademark", "openTypeNameDescription")]
    if left:
        sys.exit(f"{ufo.name}: fontinfo still says Source in {left}")
    serif.dump_plist(path, info)


def patch_sources() -> None:
    patch_names()
    patch_gsub()
    patch_designspaces()
    for slope in SLOPES:
        for ufo in masters(slope):
            patch_fontinfo(ufo, italic=slope == "Italic")


# ---------------------------------------------------------------- compile

def compile_vf(slope: str) -> Path:
    VF.mkdir(parents=True, exist_ok=True)
    raw, out, log = VF / f"{slope}-upstream-default.ttf", VF / f"{slope}.ttf", VF / f"{slope}.log"
    cmd = [sys.executable, "-m", "fontmake",
           "-m", str(SRC / slope / f"SourceSans3VF-{slope}.designspace"),
           "-o", "variable", "--production-names", "--feature-writer", "None",
           # as in Adobe's buildVFs.py: the masters' anchors differ, but marks are
           # placed by Adobe's feature files, not by anchors
           "--no-check-compatibility",
           "--output-path", str(raw)]
    with log.open("w") as f:
        if subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT).returncode != 0:
            sys.exit(f"fontmake failed for {slope}; see {log}")
    move_default(raw, out)
    return out


def move_default(raw: Path, out: Path) -> None:
    """Make Regular the default instance, then check that no weight changed shape or spacing."""
    font = instantiateVariableFont(TTFont(raw), {"wght": (200, DEFAULT_WGHT, 900)})
    (axis,) = font["fvar"].axes
    assert (axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue) == ("wght", 200, DEFAULT_WGHT, 900)
    font["OS/2"].usWeightClass = DEFAULT_WGHT
    font["OS/2"].recalcAvgCharWidth(font)
    font.save(out)

    before, after = TTFont(raw), TTFont(out)
    worst = 0.0
    for wght in range(200, 901, 50):
        a, b = before.getGlyphSet(location={"wght": wght}), after.getGlyphSet(location={"wght": wght})
        for name in before.getGlyphOrder():
            pa, pb = DecomposingRecordingPen(a), DecomposingRecordingPen(b)
            a[name].draw(pa)
            b[name].draw(pb)
            ops_a, ops_b = [op for op, _ in pa.value], [op for op, _ in pb.value]
            if ops_a != ops_b:
                sys.exit(f"{out.name}: {name} changed its outline at wght {wght}")
            points = [(p, q) for (_, xa), (_, xb) in zip(pa.value, pb.value) for p, q in zip(xa, xb)]
            worst = max(worst, abs(a[name].width - b[name].width),
                        *(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p, q in points))
    positions = {}
    for label, path in (("before", raw), ("after", out)):
        hb_font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
        positions[label] = []
        for wght in range(200, 901, 100):
            hb_font.set_variations({"wght": wght})
            for lang in ("mk", "en"):
                buf = hb.Buffer()
                buf.add_str(CHECK_TEXT)
                buf.language = lang
                buf.guess_segment_properties()
                hb.shape(hb_font, buf, {})
                positions[label] += [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
                                     for i, p in zip(buf.glyph_infos, buf.glyph_positions)]
    shifts = [max(abs(x - y) for x, y in zip(p[1:], q[1:]))
              for p, q in zip(positions["before"], positions["after"]) if p[0] == q[0]]
    if len(shifts) != len(positions["before"]):
        sys.exit(f"{out.name}: moving the default instance changed which glyphs are used")
    worst = max(worst, *shifts)
    if worst > 2:
        sys.exit(f"{out.name}: moving the default instance moved a point or a position by {worst} units")
    print(f"{out.name}: default at wght {DEFAULT_WGHT}; largest change at any weight {worst:g} units")


def production_names() -> dict[str, str]:
    return serif.load_plist(masters("Italic")[0] / "lib.plist")["public.postscriptNames"]


def finish(built: dict[str, Path]) -> None:
    OUT_TTF.mkdir(parents=True, exist_ok=True)
    OUT_WEB.mkdir(parents=True, exist_ok=True)
    for stale in [*OUT_TTF.glob(f"{PS}*.ttf"), *OUT_WEB.glob(f"{PS}*.woff2")]:
        stale.unlink()
    licence = (ROOT / "OFL.txt").read_text(encoding="utf-8")
    if LICENCE_LINE not in licence.split("\n\n")[0]:
        sys.exit(f"OFL.txt: add Adobe's Source Sans line to the copyright lines: {LICENCE_LINE}")
    shutil.copyfile(ROOT / "OFL.txt", OUT_TTF.parent / "OFL.txt")
    prod = production_names()
    swap = {0x0433: "ghe.c", 0x0434: "de.c", 0x043F: "pe.c", 0x0442: "te.c", 0x0453: "gje.c"}
    if serif.ITALIC_BE == "delta":
        swap[0x0431] = "be.c"

    for slope, path in built.items():
        main_name, edition_name = OUT_NAMES[slope]
        shutil.copyfile(path, OUT_TTF / f"{main_name}.ttf")

        web = TTFont(path)
        web.flavor = "woff2"
        web.save(OUT_WEB / f"{main_name}.woff2")

        # The Macedonian edition, as for the serif: Macedonian forms as the
        # defaults, for apps that cannot tag Macedonian.
        edition = TTFont(path)
        if slope == "Italic":
            glyph_order = set(edition.getGlyphOrder())
            for table in edition["cmap"].tables:
                if table.isUnicode():
                    for cp, design in swap.items():
                        if cp in table.cmap:
                            assert prod[design] in glyph_order, prod[design]
                            table.cmap[cp] = prod[design]
        serif.rename_edition(edition, FAMILY, PS)
        edition.save(OUT_TTF / f"{edition_name}.ttf")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--skip-compile", action="store_true", help="patch build/sans/src only")
    args = parser.parse_args()

    # The serif's fixed timestamp (15 Dec 2026), so an unchanged rebuild gives identical files.
    os.environ.setdefault("SOURCE_DATE_EPOCH", "1797292800")
    copy_sources()
    patch_sources()
    print(f"patched sources in {SRC.relative_to(ROOT)}")
    if args.skip_compile:
        return
    with ThreadPoolExecutor(max_workers=2) as pool:
        built = dict(zip(SLOPES, pool.map(compile_vf, SLOPES)))
    finish(built)
    for path in sorted(OUT_TTF.glob(f"{PS}*.ttf")) + sorted(OUT_WEB.glob(f"{PS}*.woff2")):
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
