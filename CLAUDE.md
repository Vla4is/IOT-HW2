# Project description and rules

## PROJECT

A mock wearable heart rate monitor in Python that connects to Home Assistant through MQTT discovery. A Tkinter window lets me choose the wearer's mode. I view the live data on my phone through a Cloudflare Tunnel. All data is simulated. My teacher wants it "more sophisticated", but I must be able to explain the code, so keep it clear and commented.

## ARCHITECTURE

- Python script + Tkinter window: directly on my PC, not in Docker
- MQTT broker: broker.hivemq.com, port 1883, no login, no TLS
- Home Assistant: on my PC, in Docker Compose
- cloudflared (the tunnel, optional): directly on my PC, started with `tunnel.py`, not in Docker
- Phone app: through `https://ha.<my domain>`

## RULES

- Do only the step I ask for, then stop.
- If you need something from me (a domain, token, account, installed program or decision), STOP and ask. Never guess, invent a value or skip it silently.
- When you ask, say what you need, why, and exactly where I can find it, click by click.
- Secrets (tokens, passwords): never ask me to paste them in chat. Create the .env entry, tell me which line to fill in, and wait until I say "done". Then check only that the value is not empty. Never print it.
- Never put my domain, token, passwords or real MQTT prefix in files I will hand in. Use placeholders such as ha.example.com.
- The broker is public: send only simulated data and use my unique prefix for ALL topics, never the default "homeassistant" prefix.
- Don't say something works until it is verified. Tell me which checks I must do myself.
- Keep PROGRESS.md updated: what is done, what is verified, and what is missing. Read it at the start of each step.
- End each step with: what was done, how I can check it, and whether we are ready for the next step.
