# Progress

No secrets, real domain or real MQTT prefix in this file.

## Step 1: Setup and planning (done)

### Verified
- Windows 11 Pro, 64-bit
- Docker 29.4.0 and Docker Compose 5.1.2
- Python 3.12.10 is the default `python`; pip and venv are available
- Tkinter works (Tk 8.6.15, a test window could be created)
- broker.hivemq.com port 1883 accepts connections from this PC (no MQTT messages tested yet)

### Answers from me
- No existing Home Assistant, so a new one is used
- I have a Cloudflare account and a domain

## Step 2: Home Assistant (account created)

- docker-compose.yml: service `homeassistant`, port 8123 (this PC only), config
  folder `./ha_config`, network `ha_net` with subnet 172.30.0.0/24
- Version 2026.12.3 responds on http://localhost:8123, first-time setup is complete
- Verified: my account is still there after a container restart
- Decision: I chose not to use two-factor authentication

## Step 3: Mock device (code done, my own check is missing)

### Done
- config.json (private, ignored by git) with a random prefix and client ID;
  config.example.json with placeholders
- simulation.py (values), mqtt_client.py (MQTT), ui.py (window), main.py (start)
- requirements.txt and virtual environment `.venv` with paho-mqtt 2.2.0

### Verified (with a separate MQTT subscriber on broker.hivemq.com)
- Port 1883 is not blocked on this network
- Discovery and availability are retained; state arrives every 5 seconds
- Each mode reaches its range within 60 seconds; a button press is published at once
- Battery drains slowly and resets to 100% at 10%
- "online" on <prefix>/status makes the app announce everything again
- "offline" is sent after a crash (last will) and after closing the window
- The app reconnects by itself after a lost connection
- The window opens and stays responsive when the broker is unreachable
- `--remove` clears all retained messages
- Home Assistant's own validation code accepts the discovery message and all 5 sensors

### Missing
- I check the window myself: buttons, highlight, values, status

## Step 4: Connect the device to Home Assistant (in progress)
- [x] 1. Add the MQTT integration (broker and port, empty login)
- [x] 2. Set the discovery prefix to my prefix
- [x] 3. Set the birth and last will topics to <prefix>/status
- [x] 4. The device appears with all 5 sensors
- [ ] 5. Phone dashboard: dashboard.yaml is saved in the project, but not pasted or checked yet
- [x] 6a. Values update and the activity changes (seen in the Home Assistant history)
- [ ] 6b. The device becomes unavailable when I close the window
- [ ] 6c. Everything returns after a Home Assistant restart
- [ ] 7. Clean-up: 164 devices of strangers were discovered while the default
      "homeassistant" prefix was active; remove them (waiting for my OK)

## Step 5: Cloudflare Tunnel and phone (works, reported by me)
- Verified (simplified version, fake tokens): tunnel.py hides the token, and gives a clear message when
  cloudflared or the token is missing or the token is wrong
- Verified: Home Assistant sees programs on this PC as 172.30.0.1, so the trusted proxy
  172.30.0.0/24 is still right
- Verified: the tunnel connects to Cloudflare, and the address exists
- Reported by me: Home Assistant opens through the tunnel, after fixing the service URL
- Missing: phone app test on mobile data, if not done yet
- Missing: I confirm that my password is strong and unique (I chose no 2FA)

## Needed for later steps
- Cloudflare step: `TUNNEL_TOKEN` in `.env` has a valid format, but was not used to connect yet
- Cloudflare step: the domain is "Active" in Cloudflare (confirmed by me)
- Phone step: install the Home Assistant app

## Extra feature: Find my device (code done)
- A button in Home Assistant sends "FIND"; the fake LED in the window blinks and beeps for 10 s
- Verified on the real broker with a temporary prefix: blinks 10 s and ends off, a second
  press starts the 10 s again, other messages are ignored
- Verified: Home Assistant's own validation code accepts the button
- Missing: restart main.py, paste the new dashboard.yaml, press the button on my phone

## Step 6: Documentation and hand-in (waiting for screenshots)

### Done
- INSTALL.md, README.md, .env.example, private notes (ignored by git)
- Decision: the optional tunnel runs in the terminal (tunnel.py), not in Docker

### Verified (in a separate fresh copy with its own Home Assistant)
- INSTALL.md steps 3-9 and uninstall on Windows with Python 3.12; the Home Assistant
  screens were done through its API, not by clicking
- The dashboard works at phone size
- Unavailable after closing, back after a program start and a Home Assistant restart
- The program works on Python 3.14 (Windows) and in Ubuntu 24.04 (Python 3.12)
- Through a proxy: "400: Bad Request" without the proxy settings, no error with them

### Not tested
- macOS; Docker itself on Linux; installing Docker and Python from zero
- pip download inside Linux (certificate problem on this PC; the package came from the PC)
- The real tunnel, the Cloudflare website steps and the phone app

### Missing
- Screenshots in docs/screenshots: window.png, device.png, dashboard.png
- Clean ZIP, searched for my domain, prefix and token
