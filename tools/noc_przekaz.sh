#!/usr/bin/env bash
# Przekaz nocnego cyklu do kolejnej sesji. Uzycie: tools/noc_przekaz.sh FIXxx.yy
# Tworzy reports/przekaz/RRRR-MM-DD/: BAZA.txt, CHANGELOG.md, zmiany.patch, ZIP.
# Nic nie publikuje i nie zmienia main.
set -euo pipefail
cd "$(dirname "$0")/.."
WER="${1:?podaj numer, np. FIX06.42}"
BAZA="${AUTOPILOT_BASE_SHA:-origin/main}"
D="reports/przekaz/$(date +%F)"
N="Modeler3D_${WER//./_}"
mkdir -p "$D" && rm -rf "$D/$N" "$D/$N.zip"
git rev-parse "$BAZA" > "$D/BAZA.txt"
git diff "$BAZA" HEAD -- . ':!reports' > "$D/zmiany.patch"
awk 'NR>1 && /^# /{exit} {print}' CHANGELOG.md > "$D/CHANGELOG.md"
mkdir -p "$D/$N"
cp -r program/Modeler3D.html program/biblioteka program/LICENSE program/LICENCJE_BIBLIOTEK.txt CHANGELOG.md "$D/$N/"
(cd "$D" && python3 -c "import shutil,sys;shutil.make_archive('$N','zip','.','$N')")
rm -rf "$D/$N"
echo "Przekaz: $D (baza $(cat "$D/BAZA.txt"), patch $(wc -c < "$D/zmiany.patch") B)"
echo "Dalej: project_write claude/nocny-$(date +%F)-przekaz.md (BAZA + CHANGELOG + patch), SendUserFile na ZIP."
echo "Odtworzenie: git checkout BAZA; git apply zmiany.patch"
