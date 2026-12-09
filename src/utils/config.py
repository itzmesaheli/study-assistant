"""Config module: loads settings such as the API key from the .env file."""
import os
from pathlib import Path

DEFAULT_MODEL = "gemini-3.8-flash"


def load_settings(env_path=".env"):
    """Return (api_key, model). Values in .env are used first."""
    values = {}
    path = Path(env_path)
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                name, value = line.split("=", 1)
                values[name.strip()] = value.strip().strip("\"'")

    api_key = values.get("AI_API_KEY") or os.environ.get("AI_API_KEY", "")
    model = values.get("AI_MODEL") or DEFAULT_MODEL
    return api_key, model
