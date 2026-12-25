"""OPTIONAL: starts the Cloudflare Tunnel, so the phone can reach Home Assistant.

python tunnel.py     keep this terminal open; Ctrl+C stops the tunnel

The secret token is read from the .env file. It is handed to cloudflared in an
environment variable, so it is never visible on the screen or in the command.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

ENV_FILE = Path(__file__).with_name(".env")


def read_token():
    """Return the value after TUNNEL_TOKEN= in the .env file, or an empty text."""
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            if name.strip() == "TUNNEL_TOKEN":
                return value.strip().strip("\"'")
    return ""


def main():
    if shutil.which("cloudflared") is None:
        sys.exit("cloudflared is not installed. See the OPTIONAL part of INSTALL.md.")
    token = read_token()
    if not token:
        sys.exit("TUNNEL_TOKEN is missing. Fill it in in the .env file first.")

    print("Starting the tunnel. Press Ctrl+C to stop it.", flush=True)
    try:
        result = subprocess.run(["cloudflared", "tunnel", "--no-autoupdate", "run"],
                                env={**os.environ, "TUNNEL_TOKEN": token})
        sys.exit(result.returncode)
    except KeyboardInterrupt:
        print("The tunnel is stopped.")


if __name__ == "__main__":
    main()
