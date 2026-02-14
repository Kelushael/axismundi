#!/usr/bin/env bash
set -euo pipefail

URL="https://axismundi.fun/authorize"

printf "Open this URL to authorize:\n  %s\n\n" "$URL"

# Try to open browser (best effort)
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$URL" >/dev/null 2>&1 || true
elif command -v open >/dev/null 2>&1; then
  open "$URL" >/dev/null 2>&1 || true
fi

read -r -p "Paste the admin token here: " TOKEN
if [ -z "${TOKEN}" ]; then
  echo "No token provided. Aborting."
  exit 1
fi

export AM_TOKEN="$TOKEN"

python3 - <<'PY'
import json
import os
from pathlib import Path

config_dir = Path.home() / ".accessmundi"
config_file = config_dir / "config.json"

config_dir.mkdir(parents=True, exist_ok=True)

cfg = {
    "server": "https://axismundi.fun",
    "token": None,
    "thread_id": "main",
    "chamber_dir": "./rejuvenation_chamber",
}

if config_file.exists():
    try:
        cfg.update(json.loads(config_file.read_text()))
    except Exception:
        pass

TOKEN = os.environ.get("AM_TOKEN")
if not TOKEN:
    raise SystemExit("Missing AM_TOKEN")

cfg["token"] = TOKEN
config_file.write_text(json.dumps(cfg, indent=2))

(Path.home() / ".axis-mundi-token").write_text(TOKEN)
PY

echo "Saved token to ~/.accessmundi/config.json and ~/.axis-mundi-token"
