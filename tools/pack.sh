#!/bin/sh
set -eu

PKG_DIR="${1:?usage: pack.sh <package-dir> [output.dpm]}"
DPAC_BIN="${DPAC_BIN:-$(command -v dpac || echo /home/keru/darwinite/dpac/build/dpac)}"

if [ ! -x "$DPAC_BIN" ]; then
  echo "pack.sh: dpac not found (set DPAC_BIN)" >&2
  exit 1
fi

NAME=$(grep '^name' "$PKG_DIR/package.toml" | head -1 | sed 's/.*= *"\(.*\)"/\1/')
VER=$(grep '^version' "$PKG_DIR/package.toml" | head -1 | sed 's/.*= *"\(.*\)"/\1/')
OUT="${2:-$PKG_DIR/$NAME-$VER.dpm}"

DPAC_LEVEL="${DPAC_LEVEL:-12}" "$DPAC_BIN" pack "$PKG_DIR" "$OUT"
