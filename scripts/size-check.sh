#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Fail if the firmware exceeds its flash or RAM budget.
# Usage: size-check.sh <target> <flash-budget-bytes> <ram-budget-bytes>
set -euo pipefail
target="$1" flash_max="$2" ram_max="$3"
out=$(tinygo build -target="$target" -size short -o /dev/null ./cmd/trunnion)
echo "$out"
# Last line looks like: "  code    data     bss |   flash     ram" values
read -r _ _ _ _ flash ram < <(echo "$out" | tail -1)
echo "flash: $flash / $flash_max bytes, ram: $ram / $ram_max bytes"
fail=0
[ "$flash" -le "$flash_max" ] || { echo "FAIL: flash over budget"; fail=1; }
[ "$ram" -le "$ram_max" ] || { echo "FAIL: ram over budget"; fail=1; }
exit $fail
