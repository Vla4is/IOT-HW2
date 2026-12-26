"""OPTIONAL: starts the Cloudflare Tunnel. Ctrl+C stops it.

Reads the secret token from .env and gives it to cloudflared in an environment
variable, so it is never visible on the screen.
"""

import os
import subprocess
import sys

# Find the line TUNNEL_TOKEN=... in the .env file
token = ""
for line in open(".env", encoding="utf-8-sig"):
    name, _, value = line.partition("=")
    if name.strip() == "TUNNEL_TOKEN":
        token = value.strip().strip("\"'")

if not token:
    sys.exit("TUNNEL_TOKEN is missing. Fill it in in the .env file first.")

os.environ["TUNNEL_TOKEN"] = token
try:
    subprocess.run(["cloudflared", "tunnel", "--no-autoupdate", "run"])
except FileNotFoundError:
    sys.exit("cloudflared is not installed. See the OPTIONAL part of INSTALL.md.")
except KeyboardInterrupt:
    print("The tunnel is stopped.")
