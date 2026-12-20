#!/usr/bin/env python3
"""Make the release files in dist/ from the current folder.

    .venv/bin/python scripts/make_release.py

dist/kandilo-<version>.tar.xz       the source release: builds both families offline,
                                    since it carries Adobe's sources (upstream/, with
                                    the pinned commit beside each tree)
dist/kandilo-fonts-<version>.zip    the built fonts, for packages that install binaries

Neither holds the website, the packaging or the working notes. The same files
give the same bytes: fixed dates, sorted entries, no owner names.
"""

from __future__ import annotations

import io
import lzma
import re
import subprocess
import sys
import tarfile
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = tomllib.loads((ROOT / "font.toml").read_text(encoding="utf-8"))
VERSION = CFG["family"]["version"]
DIST = ROOT / "dist"
EPOCH = 1797292800  # 15 Dec 2026, the fonts' own timestamp

# the source release, as paths relative to ROOT
SOURCE_FILES = [
    "README.md", "OFL.txt", "font.toml", "requirements.txt",
    "scripts/build.py", "scripts/build_sans.py", "scripts/fetch_upstream.sh",
    "scripts/proof.py", "scripts/make_release.py",
    "tests/test_fonts.py", "tests/test_sans.py",
    "proofs/forms.png", "proofs/axes.png",
    "fontconfig/56-kandilo.conf", "fontconfig/56-kandilo-sans.conf",
]
UPSTREAMS = ["source-serif", "source-sans"]

ZIP_README = f"""Kandilo {VERSION}

Kandilo / Кандило is a serif typeface with a true Macedonian italic, made from Adobe's
Source Serif 4. Weight 200-900 and optical size 8-60. Kandilo Sans is its sans, made
from Adobe's Source Sans 3, for headings and titles. Weight 200-900.

By Dragan Shahpaski: https://www.linkedin.com/in/dragan-sahpaski
Copyright 2026 Dragan Shahpaski (Macedonian forms). Source Serif 4: copyright 2014 - 2023
Adobe. Source Sans 3: copyright 2010 - 2024 Adobe.

ttf/Kandilo[opsz,wght].ttf, ttf/Kandilo-Italic[opsz,wght].ttf
ttf/KandiloSans[wght].ttf, ttf/KandiloSans-Italic[wght].ttf
  The families. The Macedonian italic forms appear when the text is tagged Macedonian:
  lang="mk" on the web, Macedonian as the text language in LibreOffice.
  "Cyrillic: Macedonian alternates" turns them on anywhere: stylistic set 4 in Kandilo,
  set 11 in Kandilo Sans.

ttf/KandiloMK[opsz,wght].ttf, ttf/KandiloMK-Italic[opsz,wght].ttf
ttf/KandiloSansMK[wght].ttf, ttf/KandiloSansMK-Italic[wght].ttf
  Kandilo MK and Kandilo Sans MK, for InDesign, Figma and Word, which cannot tag text
  as Macedonian. The Macedonian forms are the default here.

webfonts/
  WOFF2 files for websites.

fontconfig/56-kandilo.conf
  For Linux: makes Kandilo the serif for Macedonian text. Copy it to
  ~/.config/fontconfig/conf.d/. 56-kandilo-sans.conf does the same for Kandilo Sans
  as the sans-serif, which also changes the desktop's interface text.

OFL.txt
  The licence: SIL Open Font License 1.1.

---

Кандило е серифен фонт со вистински македонски курзив, а Kandilo Sans е неговиот
безсерифен пар, за наслови. Во InDesign, Figma и Word користете ги Kandilo MK и
Kandilo Sans MK. На веб означете ја страницата со lang="mk".
Автор: Драган Шахпаски.
"""


def pinned_commits() -> dict[str, str]:
    text = (ROOT / "scripts" / "fetch_upstream.sh").read_text(encoding="utf-8")
    found = dict(re.findall(r"^fetch (\S+) \S+ \\\n\s*([0-9a-f]{40})", text, flags=re.M))
    if sorted(found) != sorted(UPSTREAMS):
        sys.exit(f"fetch_upstream.sh: expected pins for {UPSTREAMS}, found {sorted(found)}")
    return found


def upstream_commit(name: str) -> str:
    """The commit of upstream/<name>, which must be clean and at the pinned commit."""
    tree, stamp = ROOT / "upstream" / name, ROOT / "upstream" / f"{name}.commit"
    if (tree / ".git").is_dir():
        git = ["git", "-C", str(tree)]
        if subprocess.run([*git, "status", "--porcelain"], capture_output=True, text=True, check=True).stdout:
            sys.exit(f"upstream/{name} has local changes")
        return subprocess.run([*git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
    if stamp.is_file():
        return stamp.read_text(encoding="utf-8").strip()
    sys.exit(f"upstream/{name} is missing: run scripts/fetch_upstream.sh")


def source_entries() -> dict[str, bytes | Path]:
    """Release path -> file to copy, or bytes to write."""
    entries: dict[str, bytes | Path] = {}
    for rel in SOURCE_FILES:
        path = ROOT / rel
        if not path.is_file():
            sys.exit(f"missing {rel}")
        entries[rel] = path
    pins = pinned_commits()
    for name in UPSTREAMS:
        commit = upstream_commit(name)
        if commit != pins[name]:
            sys.exit(f"upstream/{name} is at {commit}, fetch_upstream.sh pins {pins[name]}")
        entries[f"upstream/{name}.commit"] = (commit + "\n").encode()
        tree = ROOT / "upstream" / name
        for path in tree.rglob("*"):
            if path.is_file() and ".git" not in path.relative_to(tree).parts:
                entries[path.relative_to(ROOT).as_posix()] = path
    return entries


def tar_info(name: str, size: int, mode: int, kind: bytes = tarfile.REGTYPE) -> tarfile.TarInfo:
    info = tarfile.TarInfo(name)
    info.size, info.mode, info.type, info.mtime = size, mode, kind, EPOCH
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    return info


def make_tarball(entries: dict[str, bytes | Path]) -> Path:
    top = f"kandilo-{VERSION}"
    dirs = {"/".join(rel.split("/")[:i]) for rel in entries for i in range(1, rel.count("/") + 1)}
    out = DIST / f"{top}.tar.xz"
    with lzma.open(out, "wb", preset=9) as xz, tarfile.open(fileobj=xz, mode="w", format=tarfile.GNU_FORMAT) as tar:
        tar.addfile(tar_info(top, 0, 0o755, tarfile.DIRTYPE))
        for rel in sorted(dirs | set(entries)):
            if rel in dirs:
                tar.addfile(tar_info(f"{top}/{rel}", 0, 0o755, tarfile.DIRTYPE))
                continue
            src = entries[rel]
            data = src if isinstance(src, bytes) else src.read_bytes()
            mode = 0o755 if isinstance(src, Path) and src.stat().st_mode & 0o100 else 0o644
            tar.addfile(tar_info(f"{top}/{rel}", len(data), mode), io.BytesIO(data))
    return out


def make_font_zip() -> Path:
    top = f"kandilo-fonts-{VERSION}"
    fonts = ROOT / "fonts"
    files = {f"ttf/{p.name}": p for p in sorted((fonts / "ttf").glob("*.ttf"))}
    files |= {f"webfonts/{p.name}": p for p in sorted((fonts / "webfonts").glob("*.woff2"))}
    if len([f for f in files if f.startswith("ttf/")]) != 8 or len(files) != 12:
        sys.exit(f"expected 8 TTFs and 4 web fonts in fonts/, found {sorted(files)}: build both families first")
    files["fontconfig/56-kandilo.conf"] = ROOT / "fontconfig" / "56-kandilo.conf"
    files["fontconfig/56-kandilo-sans.conf"] = ROOT / "fontconfig" / "56-kandilo-sans.conf"
    files["OFL.txt"] = fonts / "OFL.txt"
    out = DIST / f"{top}.zip"
    with zipfile.ZipFile(out, "w") as z:
        def add(name: str, data: bytes | None, mode: int) -> None:
            info = zipfile.ZipInfo(f"{top}/{name}", date_time=(2026, 12, 15, 0, 0, 0))
            info.external_attr = mode << 16
            info.create_system = 3  # Unix, so the modes are read
            if data is None:
                z.writestr(info, b"")
            else:
                info.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(info, data, compresslevel=9)
        add("", None, 0o40755)
        for folder in ("fontconfig/", "ttf/", "webfonts/"):
            add(folder, None, 0o40755)
        for name in sorted(files):
            add(name, files[name].read_bytes(), 0o100644)
        add("README.txt", ZIP_README.encode(), 0o100644)
    return out


def main() -> None:
    DIST.mkdir(exist_ok=True)
    for path in (make_tarball(source_entries()), make_font_zip()):
        print(f"{path.relative_to(ROOT)}  {path.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
