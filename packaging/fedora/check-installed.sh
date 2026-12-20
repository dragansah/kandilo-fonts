#!/bin/sh
# Checks the installed Fedora packages against Fedora's default fonts.
# Needs kandilo-fonts-all, Noto Serif and Noto Sans (default-fonts-core-serif
# and default-fonts-core-sans) and hb-shape (harfbuzz-devel).
set -eu
export LC_ALL=C.UTF-8
fail=0

match() {  # what fc-match picks first
	got=$(fc-match -f '%{family[0]}' "$1")
	if [ "$got" = "$2" ]; then
		echo "ok: $1 -> $got"
	else
		echo "FAIL: fc-match '$1' gave '$got', expected '$2'"; fail=1
	fi
}

families() {  # the family list after fontconfig's rules: has $2, lacks $3
	got=$(fc-pattern -c -f '%{family}' "$1")
	case ",$got," in
	*",$2,"*) ;;
	*) echo "FAIL: '$1' lacks $2: $got"; fail=1; return ;;
	esac
	if [ -n "${3-}" ]; then
		case ",$got," in
		*",$3,"*) echo "FAIL: '$1' offers $3: $got"; fail=1; return ;;
		esac
	fi
	echo "ok: '$1' has $2${3:+, not $3}"
}

shape() {  # glyphs for бгдптѓ in one font under one language tag
	got=$(hb-shape --no-positions --no-clusters --language="$2" \
		"/usr/share/fonts/$1" "бгдптѓ")
	if [ "$got" = "$3" ]; then
		echo "ok: $1 $2 $got"
	else
		echo "FAIL: $1 under $2 gave $got, expected $3"; fail=1
	fi
}

# 55-kandilo-fonts.conf: Kandilo is the serif for Macedonian text, and
# nothing else changes.
match 'serif:lang=mk' 'Kandilo'
match 'serif:lang=mk-mk' 'Kandilo'
match 'serif:lang=mk:slant=italic' 'Kandilo'
match 'serif:lang=en' 'Noto Serif'
match 'Noto Serif:lang=mk' 'Noto Serif'
match 'sans-serif:lang=mk' 'Noto Sans'
match 'Kandilo Sans' 'Kandilo Sans'
match 'Kandilo MK' 'Kandilo MK'
match 'Kandilo Sans MK' 'Kandilo Sans MK'

# The 61- rules: each family's generic family. The MK editions fall back to
# theirs but are not offered for text in general.
families 'serif:lang=en' 'Kandilo' 'Kandilo MK'
families 'sans-serif:lang=en' 'Kandilo Sans' 'Kandilo Sans MK'
families 'Kandilo MK' 'serif'
families 'Kandilo Sans MK' 'sans-serif'

# The italic г д п т ѓ take the Macedonian forms under the Macedonian tag, and
# б stays ordinary; the MK editions do the same with no tag.
serif='[uni0431|uni0433.srb|uni0434.srb|uni043F.srb|uni0442.srb|uni0453.mkd]'
sans='[uni0431|uni0433.a|uni0434.c|uni043F.a|uni0442.a|uni0453.c]'
upright='[uni0431|uni0433|uni0434|uni043F|uni0442|uni0453]'
shape kandilo-fonts/Kandilo-Italic.ttf mk "$serif"
shape kandilo-mk-fonts/KandiloMK-Italic.ttf und "$serif"
shape kandilo-sans-fonts/KandiloSans-Italic.ttf mk "$sans"
shape kandilo-sans-mk-fonts/KandiloSansMK-Italic.ttf und "$sans"
shape kandilo-fonts/Kandilo.ttf mk "$upright"
shape kandilo-sans-fonts/KandiloSans.ttf mk "$upright"

exit $fail
