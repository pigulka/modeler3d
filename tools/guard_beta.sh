#!/usr/bin/env bash
# Bramka gałęzi beta. Uruchamiana w wersji z BAZY (git show BASE:tools/guard_beta.sh), nie z gałęzi.
# Użycie: guard_beta.sh BASE_REF [HEAD_REF]
set -euo pipefail
base="$1"; head="${2:-HEAD}"
if ! git cat-file -e "$base:tools/guard_beta.sh" 2>/dev/null; then
  echo "STOP: baza $base nie zawiera infrastruktury autopilota (ustaw zmienną AUTOPILOT_BASE_SHA)"; exit 1
fi
if ! git merge-base --is-ancestor "$base" "$head"; then
  echo "STOP: gałąź nie wyrasta z bazy $base"; exit 1
fi
if git diff --name-only --no-renames "$base" "$head" | grep -E '^(version\.json$|index\.html$|pobierz/|\.github/|\.claude/|CLAUDE\.md$|fixtures/)'; then
  echo "STOP: niedozwolone zmiany w gałęzi beta"; exit 1
fi
if git diff --name-only --no-renames --diff-filter=MDT "$base" "$head" -- tests tools pytest.ini | grep .; then
  echo "STOP: zmienione lub usunięte istniejące testy (wolno tylko dodawać)"; exit 1
fi
if git diff --name-only --diff-filter=A "$base" "$head" -- tests | grep -vE '^tests/test_[a-z0-9_]+\.py$' | grep .; then
  echo "STOP: w tests/ wolno dodawać tylko pliki test_*.py (nie conftest ani moduły)"; exit 1
fi
echo "OK: bramka beta"
