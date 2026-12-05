#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Run every Fuzz* target under internal/ for FUZZTIME each (default 10s).
set -euo pipefail
FUZZTIME="${FUZZTIME:-10s}"
found=0
for pkg in $(go list ./internal/...); do
  for fn in $(go test -list '^Fuzz' "$pkg" | grep '^Fuzz' || true); do
    found=1
    echo "==> $pkg $fn ($FUZZTIME)"
    go test -run='^$' -fuzz="^${fn}\$" -fuzztime="$FUZZTIME" "$pkg"
  done
done
[ "$found" = 1 ] || echo "no fuzz targets yet"
