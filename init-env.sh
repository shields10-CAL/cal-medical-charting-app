#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ -e .env ]; then printf '%s\n' '.env exists; leaving it unchanged.'; exit 0; fi
umask 077
python3 - <<'PY'
import secrets
from pathlib import Path
Path(".env").write_text("DJANGO_SECRET_KEY="+secrets.token_hex(48)+"\nPOSTGRES_PASSWORD="+secrets.token_hex(32)+"\nBIND_IP=127.0.0.1\nHOST_PORT=8790\nDJANGO_ALLOWED_HOSTS=localhost,127.0.0.1\nDJANGO_CSRF_TRUSTED_ORIGINS=\nDJANGO_SECURE_COOKIES=0\nDJANGO_TRUST_PROXY=0\n")
PY
printf '%s\n' 'Created private .env. Do not commit it.'
