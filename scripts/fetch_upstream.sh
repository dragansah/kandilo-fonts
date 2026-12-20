#!/usr/bin/env bash
# Fetch the pinned Adobe sources into upstream/: Source Serif 4 for Kandilo,
# Source Sans 3 for Kandilo Sans.
#
# Only the files the variable-font builds need are checked out (no static
# instances, no git history). Change a pinned commit on purpose only: the
# Macedonian patches are checked against these exact commits.
#
# A source release already carries both trees, each with its commit in
# upstream/<name>.commit, and builds offline: then this script only checks them.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

fetch() {
	local name=$1 repo=$2 sha=$3
	shift 3
	local dest="$ROOT/upstream/$name" stamp="$ROOT/upstream/$name.commit" have

	if [[ ! -d "$dest/.git" && -f "$stamp" ]]; then
		have="$(cat "$stamp")"
		[[ "$have" == "$sha" ]] || { echo "$name: bundled sources are at $have, expected $sha" >&2; exit 1; }
		echo "$name bundled at $sha"
		return
	fi
	if [[ -d "$dest/.git" ]]; then
		have="$(git -C "$dest" rev-parse HEAD)"
		if [[ "$have" == "$sha" ]]; then
			echo "$name already at $sha"
			return
		fi
		echo "$name is at $have, refetching $sha"
		rm -rf "$dest"
	fi

	mkdir -p "$dest"
	git -C "$dest" init -q
	git -C "$dest" remote add origin "$repo"
	git -C "$dest" sparse-checkout set --no-cone "$@"
	git -C "$dest" fetch -q --depth 1 --filter=blob:none origin "$sha"
	git -C "$dest" checkout -q FETCH_HEAD

	have="$(git -C "$dest" rev-parse HEAD)"
	[[ "$have" == "$sha" ]] || { echo "$name: fetched $have, expected $sha" >&2; exit 1; }
	echo "$name at $sha"
}

# main, 6 Oct 2026 (sources = 4.005)
fetch source-serif https://github.com/adobe-fonts/source-serif.git \
	06ca2cfd0f0bfd2947d4871dfa2bd35be8387ba6 \
	'/LICENSE.md' '/README.md' '/relnotes.txt' '/*.fea' \
	'/Roman/*.fea' '/Roman/*.designspace' '/Roman/GlyphOrderAndAliasDB' '/Roman/Masters/' \
	'/Italic/*.fea' '/Italic/*.designspace' '/Italic/GlyphOrderAndAliasDB' '/Italic/Masters/' \
	'/Roman/Instances/**/*.fea' '/Italic/Instances/**/*.fea'

# main, 15 Jan 2025 (sources = 3.052)
fetch source-sans https://github.com/adobe-fonts/source-sans.git \
	272b22b02e097e8eff1372111f88b5ab6063499f \
	'/LICENSE.md' '/README.md' '/relnotes.txt' '/*.fea' '/GlyphOrderAndAliasDB' \
	'/Upright/*.fea' '/Upright/*.designspace' '/Upright/Poles/' \
	'/Italic/*.fea' '/Italic/*.designspace' '/Italic/Poles/' \
	'/Upright/Instances/**/*.fea' '/Italic/Instances/**/*.fea'
