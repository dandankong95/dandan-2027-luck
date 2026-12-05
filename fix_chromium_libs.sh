#!/bin/bash
# Chromium missing-lib fetcher for Debian bookworm (no root)
set -u
SYS=/workspace/tmp/syslibs
DEBS=/workspace/tmp/debs
mkdir -p "$DEBS" "$SYS"
export LD_LIBRARY_PATH="$SYS/lib/x86_64-linux-gnu:$SYS/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"

declare -A POOL=(
  [libcups2]=c/cups [libcairo2]=c/cairo [libpango-1.0-0]=p/pango1.0
  [libpangoft2-1.0-0]=p/pango1.0 [libpangocairo-1.0-0]=p/pango1.0
  [libavahi-client3]=a/avahi [libavahi-common3]=a/avahi
  [libpixman-1-0]=p/pixman [libfontconfig1]=f/fontconfig
  [libharfbuzz0b]=h/harfbuzz [libfribidi0]=f/fribidi [libthai0]=t/libthai
  [libdatrie1]=d/datrie [libgraphite2-3]=g/graphite2 [libpng16-16]=libp/libpng1.6
  [libfreetype6]=f/freetype
)

fetch() {
  local pkg="$1" path="${POOL[$1]:-}"
  if [ -z "$path" ]; then echo "? no pool for $pkg"; return 1; fi
  local f
  f=$(curl -s "http://deb.debian.org/debian/pool/main/$path/" \
      | grep -o "${pkg}_[0-9][^\"]*_amd64\.deb" | grep -v 'deb1[0-9]u\?[0-9]*~' | sort -V -u | tail -1)
  [ -z "$f" ] && { echo "? no file for $pkg"; return 1; }
  if [ ! -f "$DEBS/$f" ]; then
    curl -sSL -o "$DEBS/$f" "http://deb.debian.org/debian/pool/main/$path/$f" || return 1
  fi
  dpkg-deb -x "$DEBS/$f" "$SYS"
  echo "ok $f"
}

for round in 1 2 3 4 5; do
  missing=$(ldd /workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome 2>/dev/null | grep "not found" | sed 's/.*\(lib[^ ]*\)\.so.*/\1/' | sort -u)
  [ -z "$missing" ] && { echo "ALL RESOLVED"; break; }
  echo "--- round $round missing: $missing"
  declare -A CACHE
  for stem in $missing; do
    for cand in "${!POOL[@]}"; do
      case "$stem" in
        libcups2*) pkg=libcups2;; libcairo*) pkg=libcairo2;; libpango-*) pkg=libpango-1.0-0;;
        libpangoft2*) pkg=libpangoft2-1.0-0;; libpangocairo*) pkg=libpangocairo-1.0-0;;
        libavahi-client*) pkg=libavahi-client3;; libavahi-common*) pkg=libavahi-common3;;
        libpixman*) pkg=libpixman-1-0;; libfontconfig*) pkg=libfontconfig1;;
        libharfbuzz*) pkg=libharfbuzz0b;; libfribidi*) pkg=libfribidi0;;
        libthai*) pkg=libthai0;; libdatrie*) pkg=libdatrie1;;
        libgraphite2*) pkg=libgraphite2-3;; libpng16*) pkg=libpng16-16;;
        libfreetype*) pkg=libfreetype6;; *) continue;;
      esac
      [ "${CACHE[$pkg]:-}" = 1 ] && continue
      CACHE[$pkg]=1
      fetch "$pkg"
      break
    done
  done
done
ldd /workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome 2>/dev/null | grep "not found" | sort -u
