# Mock Heart Rate Monitor

A simulated wearable heart rate monitor that connects to Home Assistant through MQTT
discovery. You choose what the wearer is doing (sleeping, calm or exercising) in a small
window, and the live values appear on a Home Assistant dashboard.

> **All data is simulated. This project does not measure anything and is not for medical use.**

**To install it, follow [INSTALL.md](INSTALL.md).**

## What it does

- Simulates heart rate, blood oxygen, body temperature, battery and activity
- Sends new values every 5 seconds
- Changes gradually to a new mode in 30 to 60 seconds, like a real body
- Appears in Home Assistant by itself, without creating sensors by hand
- Shows "unavailable" when the program stops, even after a crash
- Has a "Find my device" button in Home Assistant that makes a fake LED in the window blink
- Reconnects by itself, and announces itself again when Home Assistant restarts

| Mode | Heart rate (bpm) | Blood oxygen (%) | Temperature (°C) |
|---|---|---|---|
| Sleeping | 48-58 | 95-98 | 36.1-36.5 |
| Calm | 60-75 | 96-99 | 36.4-36.8 |
| Exercising | 130-165 | 94-98 | 37.0-37.8 |

## Architecture

```text
 YOUR COMPUTER                                         INTERNET
+--------------------------------+
| Python program (main.py)       |   MQTT, port 1883   +--------------------+
|   ui.py          window        | <-----------------> | broker.hivemq.com  |
|   simulation.py  values        |                     | (public broker)    |
|   mqtt_client.py messages      |                     +--------------------+
+--------------------------------+                               |
+--------------------------------+                               |
| Docker                         |   MQTT, port 1883             |
|   homeassistant  dashboard     | <-----------------------------+
+--------------------------------+
        ^
        | OPTIONAL
+--------------------------------+                     +--------------------+
| cloudflared (tunnel.py)        | <-----------------> | Cloudflare         |
+--------------------------------+       HTTPS         +--------------------+
                                                                 ^
                                                                 | HTTPS
                                                           Phone app (OPTIONAL)
```

## How it works

1. **Discovery.** After connecting, the program sends one message that describes the device
   with its 5 sensors and its button. Home Assistant reads it and creates them.
2. **State.** Every 5 seconds, and directly after a button press, the program sends one
   message with all values:

   ```json
   {"heart_rate": 71, "oxygen": 97, "temperature": 36.5, "battery": 88, "activity": "calm"}
   ```

3. **Availability.** The program sends `online` when it connects and `offline` when it
   closes. If it crashes, the broker sends `offline` for it. This is called the last will.
4. **Home Assistant restart.** Home Assistant sends `online` to the status topic when it
   starts. The program then sends its discovery, availability and state again.
5. **Find my device.** This goes the other way. Pressing the button in Home Assistant sends
   `FIND` to the program, and the LED in the window blinks and beeps for 10 seconds.

| Topic | Content | Retained |
|---|---|---|
| `<prefix>/device/mock_heart_rate_monitor/config` | discovery | yes |
| `<prefix>/mock_heart_rate_monitor/state` | values | no |
| `<prefix>/mock_heart_rate_monitor/availability` | `online` / `offline` | yes |
| `<prefix>/mock_heart_rate_monitor/find` | `FIND`, sent by Home Assistant | no |
| `<prefix>/status` | sent by Home Assistant | no |

*Retained* means that the broker keeps the last message for new subscribers.

## Files

| File | Purpose |
|---|---|
| `main.py` | Starts the program; `--remove` deletes the device |
| `simulation.py` | Calculates the values |
| `mqtt_client.py` | Sends and receives the MQTT messages |
| `ui.py` | The window and the 5-second timer |
| `config.example.json` | Example settings; copy it to `config.json` |
| `docker-compose.yml` | Starts Home Assistant in Docker |
| `tunnel.py` | Optional: starts the Cloudflare Tunnel |
| `dashboard.yaml` | The Home Assistant dashboard |
| `.env.example` | Example for the optional tunnel token |

## Security

- The broker is public and not encrypted: anyone who knows the prefix can read or send
  messages. That is acceptable here because all data is simulated. A real product would use
  a private broker with a login and TLS.
- Home Assistant is only reachable from the computer itself, unless you add the optional
  tunnel.
- Personal settings are in `config.json` and `.env`. They are not part of this project's files.

## Screenshots

![The program window](docs/screenshots/window.png)

![The device in Home Assistant](docs/screenshots/device.png)

![The dashboard](docs/screenshots/dashboard.png)
