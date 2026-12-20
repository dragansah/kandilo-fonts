"""Regression tests for Kandilo Sans, built by scripts/build_sans.py.

    .venv/bin/python -m pytest tests

The same checks as test_fonts.py, for the sans: Macedonian forms, language
systems, naming, the Macedonian edition and the web fonts. Every shaping call
sets the language explicitly: HarfBuzz otherwise takes it from $LANG.
"""

from __future__ import annotations

import functools
import tomllib
from pathlib import Path

import pytest
import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
CFG = tomllib.loads((ROOT / "font.toml").read_text(encoding="utf-8"))
FAMILY = CFG["sans"]["name"]
PS = CFG["sans"]["ps_name"]
SUFFIX = CFG["family"]["edition_suffix"]
TTF = ROOT / "fonts" / "ttf"
WEB = ROOT / "fonts" / "webfonts"
FONTS = {
    "upright": TTF / f"{PS}[wght].ttf",
    "italic": TTF / f"{PS}-Italic[wght].ttf",
    "edition-upright": TTF / f"{PS}{SUFFIX}[wght].ttf",
    "edition-italic": TTF / f"{PS}{SUFFIX}-Italic[wght].ttf",
}
WEBFONTS = {"upright": WEB / f"{PS}[wght].woff2", "italic": WEB / f"{PS}-Italic[wght].woff2"}

LETTERS = "бгдптѓш"
DEFAULT = ["uni0431", "uni0433", "uni0434", "uni043F", "uni0442", "uni0453", "uni0448"]
MACEDONIAN_ITALIC = ["uni0431.a" if CFG["macedonian"]["italic_be"] == "delta" else "uni0431",
                     "uni0433.a", "uni0434.c", "uni043F.a", "uni0442.a", "uni0453.c", "uni0448"]
# what Adobe's Source Sans 3 gives the other Cyrillic languages, unchanged here
SERBIAN_ITALIC = ["uni0431.a", "uni0433.a", "uni0434.c", "uni043F.a", "uni0442.a", "uni0453.c", "uni0448"]
BULGARIAN_ITALIC = ["uni0431", "uni0433", "uni0434.a", "uni043F", "uni0442", "uni0453", "uni0448"]
MIN_GAP = 30
ADOBE_COPYRIGHT = "© 2023 Adobe (http://www.adobe.com/), with Reserved Font Name ‘Source’"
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
    assert path.is_file(), "run scripts/build_sans.py first"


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
def test_author_copyright_then_adobes(key):
    names = ttfont(key)["name"]
    assert names.getDebugName(0) == f"© 2026 {CFG['family']['copyright_holder']} (Macedonian forms). {ADOBE_COPYRIGHT}"
    assert names.getDebugName(9) == f"{CFG['family']['designer']}, based on the design by Paul D. Hunt"
    assert names.getDebugName(12) == CFG["family"]["designer_url"]


def test_licence_carries_adobes_source_sans_line():
    header = (ROOT / "fonts" / "OFL.txt").read_text(encoding="utf-8").split("\n\n")[0].splitlines()
    assert header[0] == f"Copyright 2026 {CFG['family']['copyright_holder']} (Macedonian forms)."
    assert any(line.startswith("Copyright 2010-2024 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'.")
               for line in header)


@pytest.mark.parametrize("key, family, ps", [
    ("upright", FAMILY, f"{PS}-Regular"),
    ("italic", FAMILY, f"{PS}-Italic"),
    ("edition-upright", f"{FAMILY} {SUFFIX}", f"{PS}{SUFFIX}-Regular"),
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
    font = ttfont(key)
    family = font["name"].getDebugName(1)
    for inst in font["fvar"].instances:
        words = font["name"].getDebugName(inst.subfamilyNameID).split()
        legacy = " ".join([family, *(w for w in words if w not in ("Regular", "Italic", "Bold"))])
        assert len(legacy) <= 31, legacy


@pytest.mark.parametrize("key", FONTS)
def test_default_instance_is_regular(key):
    """Upstream's default is ExtraLight; apps that ignore variations show the default."""
    font = ttfont(key)
    (axis,) = font["fvar"].axes
    assert (axis.axisTag, axis.minValue, axis.defaultValue, axis.maxValue) == ("wght", 200, 400, 900)
    assert font["OS/2"].usWeightClass == 400
    style = "Italic" if "italic" in key else "Regular"
    (default,) = [i for i in font["fvar"].instances if i.coordinates["wght"] == 400]
    assert font["name"].getDebugName(default.subfamilyNameID) == style == font["name"].getDebugName(2)


# ---------------------------------------------------------------- language systems

@pytest.mark.parametrize("key", FONTS)
@pytest.mark.parametrize("table", ["GSUB", "GPOS"])
def test_every_cyrillic_language_has_the_default_features(key, table):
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
    ("ru", DEFAULT), ("uk", DEFAULT), ("und", DEFAULT),
    ("bg", BULGARIAN_ITALIC),
    ("sr", SERBIAN_ITALIC),
    ("mk", MACEDONIAN_ITALIC), ("mk-MK", MACEDONIAN_ITALIC), ("mkd", MACEDONIAN_ITALIC),
])
def test_italic_forms_by_language(lang, expected):
    assert shape("italic", LETTERS, lang) == expected


@pytest.mark.parametrize("lang", ["ru", "und", "bg"])
def test_ss11_gives_the_macedonian_forms_in_other_languages(lang):
    assert shape("italic", LETTERS, lang, {"ss11": True}) == MACEDONIAN_ITALIC


def test_ss11_is_named_like_the_serifs_ss04():
    font = ttfont("italic")
    (record,) = [r for r in font["GSUB"].table.FeatureList.FeatureRecord if r.FeatureTag == "ss11"]
    name_id = record.Feature.FeatureParams.UINameID
    assert font["name"].getDebugName(name_id) == "Cyrillic: Macedonian alternates"
    assert font["name"].getName(name_id, 3, 1, 0x042F).toUnicode() == "Кирилица: опции за македонски"


@pytest.mark.parametrize("lang, features", [("mk", {}), ("ru", {"ss11": True})])
def test_decomposed_gje_becomes_the_macedonian_glyph(lang, features):
    assert shape("italic", "г\u0301", lang, features) == ["uni0453.c"]


def test_italic_capitals_stay_sloped_romans():
    assert shape("italic", "БГДПТЃ", "mk") == shape("italic", "БГДПТЃ", "ru")


# ---------------------------------------------------------------- the upright

@pytest.mark.parametrize("lang", ["mk", "mk-MK", "ru", "und"])
def test_upright_macedonian_uses_the_default_forms(lang):
    assert shape("upright", LETTERS, lang) == DEFAULT


def test_upright_serbian_still_gets_its_be():
    assert shape("upright", "б", "sr") == ["uni0431.a"]


# ---------------------------------------------------------------- features under mk

@pytest.mark.parametrize("key, feature, text", [
    ("upright", "smcp", "аве"),
    ("upright", "c2sc", "АВЕ"),
    ("upright", "onum", "1234567890"),
    ("upright", "frac", "1/2"),
    ("upright", "sups", "12"),
    ("upright", "ss02", "ажз"),
    ("upright", "ss04", "дл"),
    ("upright", "ss07", "вжз"),
    ("italic", "onum", "1234567890"),
    ("italic", "frac", "1/2"),
    ("italic", "sups", "12"),
    ("italic", "ss02", "ажз"),
    ("italic", "ss03", "аа"),
    ("italic", "ss07", "вжз"),
])
def test_features_work_under_mk_as_under_ru(key, feature, text):
    with_feature = shape(key, text, "mk", {feature: True}, script="Cyrl")
    assert with_feature != shape(key, text, "mk", {feature: False}, script="Cyrl"), f"{feature} did nothing under mk"
    assert with_feature == shape(key, text, "ru", {feature: True}, script="Cyrl")


# ---------------------------------------------------------------- ѓ

def test_gje_is_the_bar_and_an_acute():
    font = ttfont("italic")
    assert font.getBestCmap()[0x0453] == "uni0453"
    assert font.getBestCmap()[0x00ED] == "iacute"
    assert [c.glyphName for c in font["glyf"]["uni0453.c"].components] == ["dotlessi", "uni03040301"]


@pytest.mark.parametrize("wght", [200, 400, 700, 900])
def test_gje_acute_clears_the_bar(wght):
    font = instantiateVariableFont(TTFont(FONTS["italic"]), {"wght": wght})
    glyphs = font.getGlyphSet()
    pen = DecomposingRecordingPen(glyphs)
    glyphs["uni03040301"].draw(pen)
    contours, current = [], []
    for op, args in pen.value:
        current += args
        if op in ("closePath", "endPath"):
            contours.append(current)
            current = []
    bar, acute = sorted(((min(y for _, y in c), max(y for _, y in c)) for c in contours))
    assert acute[0] - bar[1] >= MIN_GAP - 1


@pytest.mark.parametrize("follower", ["а", "о", "у", ".", ",", "“"])
def test_gje_kerns_like_ghe(follower):
    assert kern_after("italic", "ѓ" + follower, "mk") == kern_after("italic", "г" + follower, "mk")


# ---------------------------------------------------------------- the Macedonian edition

@pytest.mark.parametrize("lang", ["und", "ru", "mk"])
def test_edition_italic_defaults_to_macedonian(lang):
    assert shape("edition-italic", LETTERS, lang) == MACEDONIAN_ITALIC


@pytest.mark.parametrize("slope", ["upright", "italic"])
def test_edition_differs_only_in_names_and_cmap(slope):
    main, edition = ttfont(slope), ttfont(f"edition-{slope}")
    assert main.getGlyphOrder() == edition.getGlyphOrder()
    changed = {cp for cp, g in main.getBestCmap().items() if edition.getBestCmap().get(cp) != g}
    if slope == "upright":
        assert changed == set()
    else:
        swapped = {0x0433, 0x0434, 0x043F, 0x0442, 0x0453}
        if CFG["macedonian"]["italic_be"] == "delta":
            swapped.add(0x0431)
        assert changed == swapped


# ---------------------------------------------------------------- web fonts

@pytest.mark.parametrize("slope", ["upright", "italic"])
def test_webfont_matches_the_ttf(slope):
    web = TTFont(WEBFONTS[slope])
    assert web.flavor == "woff2"
    assert web.getGlyphOrder() == ttfont(slope).getGlyphOrder()
    assert web.getBestCmap() == ttfont(slope).getBestCmap()
