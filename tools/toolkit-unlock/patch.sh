#!/usr/bin/env bash
# Build and apply the BOTOR Toolkit unlock to the pinned BG3 Toolkit's EditorFramework.dll.
# See README.md in this folder. Linux; needs `wine` with Wine Mono (for mcs + Mono.Cecil).
#
#   tools/toolkit-unlock/patch.sh build   <toolkit dir> <work dir>   # build + patch into work dir only
#   tools/toolkit-unlock/patch.sh install <toolkit dir> <work dir>   # also back up stock and install
#   tools/toolkit-unlock/patch.sh restore <toolkit dir>              # put the stock DLL back
set -euo pipefail

STOCK_SHA256="317c2fac6fa21e30321f8e4be584d44231a267f5c5f4b37f870f7267022c2734"  # Toolkit 4.1.1.6931813
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MODE="${1:-}"; TOOLKIT="${2:-}"; WORK="${3:-}"

sha() { sha256sum "$1" | cut -d' ' -f1; }
die() { echo "patch.sh: $*" >&2; exit 1; }

[ -n "$MODE" ] && [ -d "$TOOLKIT" ] || die "usage: patch.sh build|install <toolkit dir> <work dir> | restore <toolkit dir>"
DLL="$TOOLKIT/EditorFramework.dll"
BACKUP="$TOOLKIT/EditorFramework.dll.stock"

if [ "$MODE" = restore ]; then
  [ -f "$BACKUP" ] || die "no backup at $BACKUP"
  [ "$(sha "$BACKUP")" = "$STOCK_SHA256" ] || die "backup does not match the pinned stock hash"
  cp -f "$BACKUP" "$DLL"; rm -f "$TOOLKIT/BotorToolkitUnlock.dll"
  echo "restored stock EditorFramework.dll"; exit 0
fi

[ -n "$WORK" ] || die "work dir required"
mkdir -p "$WORK"

# The stock input: the backup if one exists, else the installed DLL. Must match the pin.
SRC="$DLL"; [ -f "$BACKUP" ] && SRC="$BACKUP"
[ "$(sha "$SRC")" = "$STOCK_SHA256" ] || die "$SRC is not the pinned stock EditorFramework.dll
  (Toolkit updated, or already patched without a backup). Re-pin per docs/SETUP.md before patching."

MONO_ROOT="${WINE_MONO_ROOT:-$(ls -d /usr/share/wine/mono/wine-mono-* 2>/dev/null | sort -V | tail -1)}"
[ -d "$MONO_ROOT" ] || die "Wine Mono not found (set WINE_MONO_ROOT)"
MCS="$MONO_ROOT/lib/mono/4.5/mcs.exe"
CECIL="$(ls "$MONO_ROOT"/lib/mono/gac/Mono.Cecil/0.11*/Mono.Cecil.dll | head -1)"
[ -f "$MCS" ] && [ -f "$CECIL" ] || die "mcs.exe or Mono.Cecil 0.11 not found under $MONO_ROOT"

export WINEPREFIX="${WINEPREFIX:-$WORK/wineprefix}" WINEDEBUG=-all WINEDLLOVERRIDES="winemenubuilder.exe=d"
cp -f "$SRC" "$WORK/EditorFramework.stock.dll"
cp -f "$CECIL" "$WORK/Mono.Cecil.dll"
cp -f "$HERE/UnlockHelper.cs" "$HERE/Patcher.cs" "$WORK/"
cd "$WORK"
rm -f BotorToolkitUnlock.dll Patcher.exe EditorFramework.patched.dll
wine "$MCS" -nologo -target:library -out:BotorToolkitUnlock.dll UnlockHelper.cs
wine "$MCS" -nologo -target:exe -r:Mono.Cecil.dll -out:Patcher.exe Patcher.cs
wine Patcher.exe EditorFramework.stock.dll BotorToolkitUnlock.dll EditorFramework.patched.dll "$(winepath -w "$TOOLKIT")"
[ -s EditorFramework.patched.dll ] || die "patcher produced no output"
echo "patched  sha256 $(sha EditorFramework.patched.dll)"
echo "helper   sha256 $(sha BotorToolkitUnlock.dll)"

if [ "$MODE" = install ]; then
  [ -f "$BACKUP" ] || cp "$DLL" "$BACKUP"
  [ "$(sha "$BACKUP")" = "$STOCK_SHA256" ] || die "backup verification failed; nothing installed"
  cp -f EditorFramework.patched.dll "$DLL"
  cp -f BotorToolkitUnlock.dll "$TOOLKIT/BotorToolkitUnlock.dll"
  echo "installed into $TOOLKIT (stock kept as EditorFramework.dll.stock)"
fi
