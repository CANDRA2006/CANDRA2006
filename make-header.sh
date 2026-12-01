#!/usr/bin/env bash
# Ubah Mikasa.gif (folder ini) jadi assets/header.gif untuk README.
# Opsi tambahan boleh ditulis, mis.:  ./make-header.sh --preview   atau   ./make-header.sh --focus-y 0.3
cd "$(dirname "$0")" || exit 1
PY="$(command -v python3 || command -v python)"
[ -z "$PY" ] && { echo "Python belum terpasang."; exit 1; }
"$PY" -c "import PIL" 2>/dev/null || "$PY" -m pip install --user pillow || exit 1
"$PY" scripts/make_header.py "$@"
