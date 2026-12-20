#!/usr/bin/env python3
"""Sign a Debian source upload the way debsign does, on a Mac without devscripts.

    .venv/bin/python packaging/debsign.py dist/debian/fonts-kandilo_1.100-1_source.changes

It clearsigns the .dsc and .buildinfo files that the .changes lists, writes their new sizes
and checksums into the .changes, then clearsigns the .changes. The key is the one for the
Changed-By address in the .changes, or DEBSIGN_KEYID if that is set. GnuPG asks for the
passphrase in this terminal once; gpg-agent keeps it for the other signatures. Running it
again re-signs: it takes the old signatures off first.
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

BEGIN = "-----BEGIN PGP SIGNED MESSAGE-----"
SIGNATURE = "-----BEGIN PGP SIGNATURE-----"
SIGNED_PARTS = (".dsc", ".buildinfo")


def unsigned(text: str) -> str:
    """A clearsigned file's text without its signature; other text as it is."""
    if not text.startswith(BEGIN):
        return text
    _, _, rest = text.partition("\n\n")  # the armor headers end at the first blank line
    body = rest.split("\n" + SIGNATURE, 1)[0]
    return "\n".join(line[2:] if line.startswith("- ") else line for line in body.split("\n")) + "\n"


def clearsign(path: Path, user: str) -> None:
    text = unsigned(path.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        plain, signed = Path(tmp) / path.name, Path(tmp) / f"{path.name}.asc"
        plain.write_text(text, encoding="utf-8")
        subprocess.run(
            ["gpg", "--local-user", user, "--clearsign", "--armor", "--textmode", "--output", str(signed), str(plain)],
            check=True,
        )
        path.write_bytes(signed.read_bytes())


def digests(path: Path) -> dict[str, str]:
    data = path.read_bytes()
    return {
        "size": str(len(data)),
        "md5": hashlib.md5(data).hexdigest(),
        "sha1": hashlib.sha1(data).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def with_new_digests(changes: str, name: str, d: dict[str, str]) -> str:
    """The .changes with the size and checksums of one listed file replaced."""
    out, field = [], ""
    for line in changes.split("\n"):
        start = re.match(r"^([A-Za-z0-9-]+):", line)
        if start:
            field = start.group(1)
        elif line.startswith(" ") and line.split()[-1:] == [name]:
            parts = line.split()
            if field == "Checksums-Sha1":
                line = f" {d['sha1']} {d['size']} {name}"
            elif field == "Checksums-Sha256":
                line = f" {d['sha256']} {d['size']} {name}"
            elif field == "Files":
                line = f" {d['md5']} {d['size']} {parts[2]} {parts[3]} {name}"
        out.append(line)
    return "\n".join(out)


def main() -> None:
    if len(sys.argv) != 2 or not sys.argv[1].endswith(".changes"):
        sys.exit(__doc__)
    changes = Path(sys.argv[1]).resolve()
    text = unsigned(changes.read_text(encoding="utf-8"))
    by = re.search(r"^Changed-By:.*<([^>]+)>", text, re.M)
    user = os.environ.get("DEBSIGN_KEYID") or (f"<{by.group(1)}>" if by else "")
    if not user:
        sys.exit("The .changes has no Changed-By address: set DEBSIGN_KEYID.")

    # pinentry asks for the passphrase in this terminal
    if sys.stdin.isatty():
        os.environ["GPG_TTY"] = os.ttyname(sys.stdin.fileno())
        subprocess.run(["gpg-connect-agent", "updatestartuptty", "/bye"], check=False, capture_output=True)

    parts = [n for n in re.findall(r"^ [0-9a-f]{32} \d+ \S+ \S+ (\S+)$", text, re.M) if n.endswith(SIGNED_PARTS)]
    for name in parts:
        path = changes.parent / name
        clearsign(path, user)
        text = with_new_digests(text, name, digests(path))
        print(f"signed {name}")
    changes.write_text(text, encoding="utf-8")
    clearsign(changes, user)
    print(f"signed {changes.name}")

    for name in parts + [changes.name]:
        check = subprocess.run(["gpg", "--verify", str(changes.parent / name)], capture_output=True, text=True)
        if check.returncode:
            sys.exit(f"{name}: the signature does not verify\n{check.stderr}")
        print(f"{name}: good signature")


if __name__ == "__main__":
    main()
