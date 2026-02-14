"""Bootstrap enrollment gate for first-run token exchange."""

import json
import os
import platform
import hashlib
from typing import Dict, Any

import requests


def _device_fingerprint() -> str:
    host = platform.node() or "unknown-host"
    user = os.environ.get("USER") or os.environ.get("USERNAME") or "unknown-user"
    plat = f"{platform.system()}-{platform.machine()}"
    raw = f"{host}|{user}|{plat}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:32]


def enroll_if_needed(config_path: str) -> Dict[str, Any]:
    """
    If token exists, do nothing.
    If token is null but bootstrap_key exists, exchange it for a token.
    Writes token back to config.json and returns updated config.
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Missing config: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    token = cfg.get("token")
    bkey = (cfg.get("bootstrap_key") or "").strip()
    server = (cfg.get("server") or "").rstrip("/")

    if token or not bkey or not server:
        return cfg

    url = f"{server}/api/bootstrap/exchange"
    payload = {
        "bootstrap_key": bkey,
        "device_fingerprint": _device_fingerprint(),
        "device_name": platform.node() or "unknown",
    }

    resp = requests.post(url, json=payload, timeout=20)
    resp.raise_for_status()
    data = resp.json()

    new_token = data.get("token")
    if not new_token:
        raise RuntimeError("Bootstrap exchange succeeded but no token returned.")

    cfg["token"] = new_token
    cfg["bootstrap_key"] = None

    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)

    return cfg
