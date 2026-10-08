#!/usr/bin/env bash
# Dependency vulnerability scan. Reports findings; does NOT auto-patch.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p audit
echo "---- pip-audit ----"
pip-audit --requirement requirements.txt || true
