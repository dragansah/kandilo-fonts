"""Regression tests for the built fonts.

    .venv/bin/python -m pytest tests

They shape text with HarfBuzz and read the font tables, so a change in the
sources, the build or a tool upgrade that breaks a Macedonian form, a language
system or the naming fails here. Every shaping call sets the language
explicitly: HarfBuzz otherwise takes it from $LANG.
"""

from __future__ import annotations

import functools
import tomllib
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
CFG = tomllib.loads((ROOT / "font.toml").read_text(encoding="utf-8"))
FAMILY = CFG["family"]["name"]
PS = CFG["family"]["ps_name"]
SUFFIX = CFG["family"]["edition_suffix"]
TTF = ROOT / "fonts" / "ttf"
WEB = ROOT / "fonts" / "webfonts"
FONTS = {
    "roman": TTF / f"{PS}[opsz,wght].ttf",
    "italic": TTF / f"{PS}-Italic[opsz,wght].ttf",
    "edition-roman": TTF / f"{PS}{SUFFIX}[opsz,wght].ttf",
    "edition-italic": TTF / f"{PS}{SUFFIX}-Italic[opsz,wght].ttf",
}
WEBFONTS = {"roman": WEB / f"{PS}[opsz,wght].woff2", "italic": WEB / f"{PS}-Italic[opsz,wght].woff2"}

LETTERS = "бгдптѓш"
RUSSIAN = ["uni0431", "uni0433", "uni0434", "uni043F", "uni0442", "uni0453", "uni0448"]
BULGARIAN_ITALIC = ["uni0431", "uni0433", "uni0434.bgr", "uni043F", "uni0442", "uni0453", "uni0448"]
SERBIAN_ITALIC = ["uni0431.srb", "uni0433.srb", "uni0434.srb", "uni043F.srb", "uni0442.srb", "uni0453", "uni0448"]
MACEDONIAN_ITALIC = ["uni0431.srb" if CFG["macedonian"]["italic_be"] == "delta" else "uni0431",
                     "uni0433.srb", "uni0434.srb", "uni043F.srb", "uni0442.srb", "uni0453.mkd", "uni0448"]
MIN_GAP = 30
ADOBE_TRADEMARK = "Source is a trademark of Adobe in the United States and/or other countries."


@functools.cache
def ttfont(key: str) -> TTFont:
    return TTFont(FONTS[key])


@functools.cache
def face(path: Path) -> hb.Face:
    return hb.Face(hb.Blob.from_file_path(str(path)))


def shape(key: str, text: str, lang: str, features: dict | None = None, script: str | None = None) -> list[str]:
    font = hb.Font(face(FONTS[key]))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.language = lang
    if script:
        buf.script = script
    buf.guess_segment_properties()
    hb.shape(font, buf, features or {})
    return [font.glyph_to_string(info.codepoint) for info in buf.glyph_infos]


def kern_after(key: str, text: str, lang: str) -> int:
    """How far kerning moves the second glyph: first advance minus its default width."""
    font = hb.Font(face(FONTS[key]))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.language = lang
    buf.guess_segment_properties()
    hb.shape(font, buf, {})
    first = buf.glyph_infos[0].codepoint
    return buf.glyph_positions[0].x_advance - font.get_glyph_h_advance(first)


# ---------------------------------------------------------------- files and names

@pytest.mark.parametrize("path", [*FONTS.values(), *WEBFONTS.values()], ids=lambda p: p.name)
def test_built_file_exists(path):
    assert path.is_file(), "run scripts/build.py first"


@pytest.mark.parametrize("key", FONTS)
def test_names_avoid_the_reserved_name(key):
    font = ttfont(key)
    ids = {1, 2, 3, 4, 6, 16, 17, 18, 21, 22, 25}
    ids |= {i.subfamilyNameID for i in font["fvar"].instances}
    ids |= {i.postscriptNameID for i in font["fvar"].instances}
    for rec in font["name"].names:
        if rec.nameID in ids:
            assert "source" not in rec.toUnicode().lower(), (rec.nameID, rec.toUnicode())
    assert font["name"].getDebugName(7) == ADOBE_TRADEMARK, "OFL FAQ 3.7: the trademark notice stays"
    assert not [r for r in font["name"].names if r.nameID in (8, 11)], "no Adobe manufacturer or URL"
    assert font["OS/2"].achVendID != "ADBO"


@pytest.mark.parametrize("key", FONTS)
def test_copyright_keeps_adobes_notice(key):
    copyright = ttfont(key)["name"].getDebugName(0)
    assert "© 2014 - 2023 Adobe (http://www.adobe.com/), with Reserved Font Name ‘Source’." in copyright


@pytest.mark.parametrize("key", FONTS)
def test_author_copyright_and_link(key):
    names = ttfont(key)["name"]
    # the author's copyright comes first, before Adobe's
    assert names.getDebugName(0).startswith(f"© 2026 {CFG['family']['copyright_holder']} (Macedonian forms). © 2014 - 2023 Adobe")
    assert names.getDebugName(9) == f"{CFG['family']['designer']}, based on the design by Frank Grießhammer"
    assert names.getDebugName(12) == CFG["family"]["designer_url"]


def test_licence_names_the_author_first():
    lines = (ROOT / "fonts" / "OFL.txt").read_text(encoding="utf-8").splitlines()
    assert lines[0] == f"Copyright 2026 {CFG['family']['copyright_holder']} (Macedonian forms)."
    assert lines[1].startswith("Copyright 2014 - 2023 Adobe (http://www.adobe.com/), with Reserved Font Name ‘Source’.")


@pytest.mark.parametrize("key, family, ps", [
    ("roman", FAMILY, f"{PS}-Regular"),
    ("italic", FAMILY, f"{PS}-Italic"),
    ("edition-roman", f"{FAMILY} {SUFFIX}", f"{PS}{SUFFIX}-Regular"),
    ("edition-italic", f"{FAMILY} {SUFFIX}", f"{PS}{SUFFIX}-Italic"),
])
def test_family_names(key, family, ps):
    name = ttfont(key)["name"]
    assert name.getDebugName(1) == family
    assert name.getDebugName(6) == ps
    for inst in ttfont(key)["fvar"].instances:
        assert name.getDebugName(inst.postscriptNameID).startswith(ps.split("-")[0] + "-")


@pytest.mark.parametrize("key", FONTS)
def test_windows_family_names_fit_31_characters(key):
    """Windows (GDI) gives each named instance outside regular, italic, bold and bold
    italic its own family, "Kandilo MK Subhead ExtraLight"; GDI cuts names at 31."""
    font = ttfont(key)
    family = font["name"].getDebugName(1)
    for inst in font["fvar"].instances:
        words = font["name"].getDebugName(inst.subfamilyNameID).split()
        legacy = " ".join([family, *(w for w in words if w not in ("Regular", "Italic", "Bold"))])
        assert len(legacy) <= 31, legacy


# ---------------------------------------------------------------- language systems

@pytest.mark.parametrize("key", FONTS)
@pytest.mark.parametrize("table", ["GSUB", "GPOS"])
def test_every_cyrillic_language_has_the_default_features(key, table):
    """The upstream bug: a Macedonian system with locl only drops ligatures, figures, sets."""
    t = ttfont(key)[table].table
    features = t.FeatureList.FeatureRecord
    (cyrl,) = [s.Script for s in t.ScriptList.ScriptRecord if s.ScriptTag == "cyrl"]
    default = {features[i].FeatureTag for i in cyrl.DefaultLangSys.FeatureIndex}
    langs = {r.LangSysTag: {features[i].FeatureTag for i in r.LangSys.FeatureIndex} for r in cyrl.LangSysRecord}
    if table == "GSUB":
        assert "MKD " in langs
    for tag, feats in langs.items():
        assert default <= feats, f"{tag} lacks {sorted(default - feats)}"


# ---------------------------------------------------------------- the italic forms

@pytest.mark.parametrize("lang, expected", [
    ("ru", RUSSIAN), ("uk", RUSSIAN), ("und", RUSSIAN),
    ("bg", BULGARIAN_ITALIC),
    ("sr", SERBIAN_ITALIC),
    ("mk", MACEDONIAN_ITALIC), ("mk-MK", MACEDONIAN_ITALIC), ("mkd", MACEDONIAN_ITALIC),
])
def test_italic_forms_by_language(lang, expected):
    assert shape("italic", LETTERS, lang) == expected


@pytest.mark.parametrize("lang", ["ru", "und", "bg"])
def test_ss04_gives_the_macedonian_forms_in_other_languages(lang):
    assert shape("italic", LETTERS, lang, {"ss04": True}) == MACEDONIAN_ITALIC


def test_ss02_is_serbian():
    assert shape("italic", LETTERS, "ru", {"ss02": True}) == SERBIAN_ITALIC


def test_decomposed_gje_becomes_the_macedonian_glyph():
    assert shape("italic", "ѓ", "mk") == ["uni0453.mkd"]


def test_italic_capitals_stay_sloped_romans():
    assert shape("italic", "БГДПТЃ", "mk") == shape("italic", "БГДПТЃ", "ru")


# ---------------------------------------------------------------- the upright

@pytest.mark.parametrize("lang", ["mk", "mk-MK", "ru", "und"])
def test_upright_macedonian_uses_the_default_forms(lang):
    assert shape("roman", LETTERS, lang) == RUSSIAN


def test_upright_serbian_still_gets_its_be():
    assert shape("roman", "б", "sr") == ["uni0431.srb"]


# ---------------------------------------------------------------- features under mk

@pytest.mark.parametrize("key, feature, text", [
    ("roman", "smcp", "аве"),
    ("roman", "c2sc", "АВЕ"),
    ("roman", "onum", "1234567890"),
    ("roman", "frac", "1/2"),
    ("roman", "liga", "fi"),
    ("roman", "ss01", "вжз"),
    ("italic", "onum", "1234567890"),
    ("italic", "frac", "1/2"),
    ("italic", "liga", "fi"),
    ("italic", "ss01", "вжз"),
    ("italic", "ss03", "&"),
])
def test_features_work_under_mk_as_under_ru(key, feature, text):
    with_feature = shape(key, text, "mk", {feature: True}, script="Cyrl")
    assert with_feature != shape(key, text, "mk", {feature: False}, script="Cyrl"), f"{feature} did nothing under mk"
    assert with_feature == shape(key, text, "ru", {feature: True}, script="Cyrl")


# ---------------------------------------------------------------- ѓ

def test_gje_has_its_own_glyph():
    font = ttfont("italic")
    assert font.getBestCmap()[0x0453] == "uni0453"
    assert font.getBestCmap()[0x00ED] == "iacute"
    expected = ["uni0433.srb", "uni0301"] if CFG["macedonian"]["gje"] == "bar" else ["dotlessi", "uni0301"]
    assert [c.glyphName for c in font["glyf"]["uni0453.mkd"].components] == expected


@pytest.mark.parametrize("wght", [200, 400, 700, 900])
@pytest.mark.parametrize("opsz", [8, 20, 60])
def test_gje_acute_clears_the_bar(wght, opsz):
    if CFG["macedonian"]["gje"] != "bar":
        pytest.skip("no bar")
    font = instantiateVariableFont(TTFont(FONTS["italic"]), {"wght": wght, "opsz": opsz})
    glyphs = font.getGlyphSet()

    def bounds(name):
        pen = BoundsPen(glyphs)
        glyphs[name].draw(pen)
        return pen.bounds

    (acute,) = [c for c in font["glyf"]["uni0453.mkd"].components if c.glyphName == "uni0301"]
    gap = bounds("uni0301")[1] + acute.y - bounds("uni0433.srb")[3]
    assert gap >= MIN_GAP - 1


@pytest.mark.parametrize("follower", ["а", "о", "у", ".", ",", "“"])
def test_gje_kerns_like_ghe(follower):
    assert kern_after("italic", "ѓ" + follower, "mk") == kern_after("italic", "г" + follower, "mk")


# ---------------------------------------------------------------- the Macedonian edition

@pytest.mark.parametrize("lang", ["und", "ru", "mk"])
def test_edition_italic_defaults_to_macedonian(lang):
    assert shape("edition-italic", LETTERS, lang) == MACEDONIAN_ITALIC


@pytest.mark.parametrize("slope", ["roman", "italic"])
def test_edition_differs_only_in_names_and_cmap(slope):
    main, edition = ttfont(slope), ttfont(f"edition-{slope}")
    assert main.getGlyphOrder() == edition.getGlyphOrder()
    changed = {cp for cp, g in main.getBestCmap().items() if edition.getBestCmap().get(cp) != g}
    if slope == "roman":
        assert changed == set()
    else:
        swapped = {0x0433, 0x0434, 0x043F, 0x0442, 0x0453}
        if CFG["macedonian"]["italic_be"] == "delta":
            swapped.add(0x0431)
        assert changed == swapped


# ---------------------------------------------------------------- web fonts

@pytest.mark.parametrize("slope", ["roman", "italic"])
def test_webfont_matches_the_ttf(slope):
    web = TTFont(WEBFONTS[slope])
    assert web.flavor == "woff2"
    assert web.getGlyphOrder() == ttfont(slope).getGlyphOrder()
    assert web.getBestCmap() == ttfont(slope).getBestCmap()
