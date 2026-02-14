import json
import os
from pathlib import Path

# --- THE SOVEREIGN PATH ---
CONFIG_DIR = Path.home() / ".accessmundi"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "server_url": "https://axismundi.fun",  # Points to your Nginx/SSL
    "token": None,
    "thread_id": "main",
    "chamber_dir": "./rejuvenation_chamber"
}

def load():
    if not CONFIG_FILE.exists():
        return dict(DEFAULT_CONFIG)
    try:
        with open(CONFIG_FILE, "r") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    except:
        return dict(DEFAULT_CONFIG)

def save(config):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)

def get_token():
    return load().get("token")

def set_token(token):
    cfg = load()
    cfg["token"] = token
    save(cfg)