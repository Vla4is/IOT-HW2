# Installation guide

This guide starts from a clean computer. Follow the steps in order.
Steps 1-9 give you a complete, working project. Cloudflare and the phone app are
**optional** and come after that.

Time needed: about 30 minutes, mostly downloading.

## Requirements

| What | Download | Tested version |
|---|---|---|
| Docker Desktop (Windows, macOS) | <https://www.docker.com/products/docker-desktop/> | Docker 29.4.0, Compose 5.1.2 |
| Docker Engine (Linux) | <https://docs.docker.com/engine/install/> | not tested |
| Python 3.12 or newer, with Tkinter | <https://www.python.org/downloads/> | 3.12, 3.14 |
| Home Assistant | downloaded by Docker in step 3 | 2026.12.3 |
| paho-mqtt | installed by pip in step 5 | 2.2.0 |
| OPTIONAL: cloudflared | installed in step O3 | 2026.3.0 (start only) |

You also need an internet connection that allows outgoing connections on port 1883.
Some school and company networks block it.

## Values and credentials you need

| Value | Where you get it | Where it goes |
|---|---|---|
| MQTT prefix | You make it up in step 6 | `config.json`, and the MQTT options in Home Assistant (step 7) |
| MQTT client ID | You make it up in step 6 | `config.json` |
| MQTT broker and port | `broker.hivemq.com` and `1883` | already in `config.json`; type them in Home Assistant (step 7) |
| MQTT username and password | not needed, leave empty | nowhere |
| Home Assistant username and password | You choose them in step 4 | no file; use a password manager |
| OPTIONAL: domain name | Your own domain, added to Cloudflare | Cloudflare website and phone app |
| OPTIONAL: tunnel token | Cloudflare website | `.env` |

---

## Step 1: Install Docker and Python

**Windows**

1. Install Docker Desktop from the link above. Restart the computer if it asks.
2. Install Python from the link above.
3. Start **Docker Desktop** and wait until it shows **Engine running**.

**macOS**

1. Install Docker Desktop. Choose the right version: Apple silicon or Intel.
2. Install Python from python.org. This version includes Tkinter.
3. Start **Docker Desktop** and wait until it shows **Engine running**.

**Linux** (Ubuntu or Debian)

1. Install Docker Engine with the instructions from the link above.
2. Install Python with Tkinter:

   ```bash
   sudo apt update
   sudo apt install -y python3 python3-venv python3-tk
   ```

If Docker says "permission denied" on Linux, put `sudo` in front of every `docker` command.

**Check it.** Windows (PowerShell):

```powershell
docker info --format "Docker {{.ServerVersion}} is running"
python --version
python -m tkinter
```

macOS and Linux (Terminal):

```bash
docker info --format "Docker {{.ServerVersion}} is running"
python3 --version
python3 -m tkinter
```

**You should see:** `Docker 29.4.0 is running`, then `Python 3.12.10` (your numbers can be
different), and then a small test window. Close that window.

## Step 2: Open a terminal in the project folder

1. Unzip the project.
2. Open a terminal in the folder that contains `main.py`:
   - **Windows:** open the folder in File Explorer, right-click an empty spot and choose
     **Open in Terminal**.
   - **macOS and Linux:** type `cd ` (with a space), drag the folder into the terminal
     and press Enter.
3. Run this command on any system:

   ```
   ls
   ```

**You should see** a list that includes `main.py`, `docker-compose.yml` and
`config.example.json`.

Use this same folder for all commands below.

## Step 3: Start Home Assistant

Any system:

```
docker compose up -d
```

The first time, this is a large download: Home Assistant uses about 2.5 GB of disk space.

**You should see** at the end: `Container homeassistant Started`.

Wait about one minute, then open <http://localhost:8123> in a browser on the same computer.

**You should see** the Home Assistant welcome page. If the page does not load, wait one
more minute and refresh it.

## Step 4: Create your Home Assistant account

1. Click **Create my smart home**.
2. Fill in a name, username and strong password, and click **Create account**.
3. Choose a home location (a nearby city is enough) and click **Next**.
4. Choose what you want to share (everything can stay off) and click **Next**.
5. Click **Finish**.

**You should see** the Home Assistant start page with a menu on the left.

## Step 5: Install the Python package

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS and Linux**

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
```

**You should see** at the end: `Successfully installed paho-mqtt-2.2.0`. A notice about a
new pip version is not a problem.

## Step 6: Set your own unique prefix

The MQTT broker is public: everybody uses the same one. Your prefix keeps your messages
apart from those of other people, so it must be unique.

1. Copy the example config.

   **Windows (PowerShell)**

   ```powershell
   Copy-Item config.example.json config.json
   ```

   **macOS and Linux**

   ```bash
   cp config.example.json config.json
   ```

2. Make 8 random characters.

   **Windows (PowerShell)**

   ```powershell
   python -c "import secrets; print(secrets.token_hex(4))"
   ```

   **macOS and Linux**

   ```bash
   python3 -c "import secrets; print(secrets.token_hex(4))"
   ```

   **You should see** something like `3fa94c1e`.

3. Open `config.json` in a text editor. Replace **both** `xxxxxxxx` with your own 8
   characters and save the file. Example (do not use these characters):

   ```json
   {
     "broker": "broker.hivemq.com",
     "port": 1883,
     "prefix": "ha-mock-3fa94c1e",
     "client_id": "mock-hr-3fa94c1e"
   }
   ```

Your **prefix** is the complete text `ha-mock-` plus your characters. You need it in step 7.

## Step 7: Connect Home Assistant to the MQTT broker

Do parts A and B **directly after each other**. Until part B is done, Home Assistant uses
the default prefix `homeassistant`, and devices of strangers can appear.

**A. Add MQTT**

1. In Home Assistant, go to **Settings** > **Devices & services**.
2. Click **Add integration**, search for `MQTT` and select it. If you see a list, select
   **MQTT** again.
3. Broker: `broker.hivemq.com`. Port: `1883`. Leave the username and password empty.
4. Click **Submit** and close the success message.

**B. Set your prefix**

1. In **Devices & services**, click the **MQTT** card.
2. Click the **gear icon** (Configure). A window with the title **MQTT options** opens.
3. Change these three fields, with your own prefix:

   | Field | Value |
   |---|---|
   | Discovery prefix | `ha-mock-3fa94c1e` |
   | Birth message topic | `ha-mock-3fa94c1e/status` |
   | Will message topic | `ha-mock-3fa94c1e/status` |

4. Leave everything else as it is and click **Submit**.

**You should see** the MQTT page again, without an error.

**C. Remove devices of strangers (only if you see any)**

1. First finish part B. Then restart Home Assistant and wait one minute:

   ```
   docker compose restart homeassistant
   ```

   Do not skip this restart. If you delete a device while it is still connected, Home
   Assistant also deletes the owner's saved message on the public broker.
2. Go to **Settings** > **Devices & services** > **Devices** and filter on the MQTT
   integration.
3. Select the devices you do not recognise, and choose **Delete selected** in the menu.
   Do not select "Mock Heart Rate Monitor".

## Step 8: Start the heart rate monitor

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\python.exe main.py
```

**macOS and Linux**

```bash
./.venv/bin/python main.py
```

**You should see:**

- a window with live values and a green text **MQTT: Connected**
- lines that start with `[MQTT]` in the terminal
- in Home Assistant, under **Settings** > **Devices & services** > **MQTT**: the device
  **Mock Heart Rate Monitor** with 5 sensors and a **Find my device** button

Keep the window open. Closing it stops the device.

## Step 9: Add the dashboard

1. In Home Assistant, go to **Settings** > **Dashboards** > **Add dashboard** >
   **New dashboard from scratch**.
2. Title: `Heart Monitor`. Save it, and open it from the menu on the left.
3. Click the **pencil** (Edit dashboard) at the top right.
4. Click the **three dots** at the top right > **Raw configuration editor**.
5. Delete the text in the editor, and paste the complete content of `dashboard.yaml`.
6. Click **Save** and close the editor. A warning that comments will not be saved is fine.

**You should see** a heart rate gauge, four small cards (activity, blood oxygen,
temperature, battery) and two history graphs.

## Final check

1. Click **Exercise** in the window. The dashboard shows `exercising` at once, and the
   heart rate climbs to 130-165 within one minute.
2. Close the window. All values become **Unavailable**.
3. Start the program again. The values return.

The basic installation is now complete.

---

## OPTIONAL: Phone access with a Cloudflare Tunnel

Skip this section if you only want to use the project on your computer. You need:

- a free Cloudflare account: <https://dash.cloudflare.com/sign-up>
- your own domain, added to Cloudflare and shown there as **Active**

You do **not** need to open a port on your router. The examples use `ha.example.com`:
replace `example.com` with your own domain.

Your login page becomes reachable from the whole internet. Use a strong, unique password.
Two-factor authentication is recommended: click your name at the bottom left, then
**Security** > **Multi-factor authentication modules**.

### O1. Let Home Assistant accept the tunnel

**Do not skip this step.** Without it, Home Assistant refuses every visitor from the tunnel
and your phone only shows `400: Bad Request`.

1. Go to **Settings** > **System** > **Network** and find **HTTP server**.
2. Under **Reverse proxy**, turn on **Trust X-Forwarded-For** and add this address to
   **Trusted proxies**: `172.30.0.0/24`
3. Recommended: under **IP banning**, turn off **Unlimited login attempts** and set
   **Login attempts before ban** to `5`.
4. Click **Save**, then **Save and restart**.
5. After the restart, open Home Assistant again and confirm the new settings **within 5
   minutes**. Otherwise Home Assistant goes back to the old settings.

**You should see** the new values when you open **HTTP server** again.

(Home Assistant versions before 2026.8 used an `http:` block in `configuration.yaml`.)

### O2. Create the tunnel and get the token

1. In the Cloudflare dashboard, go to **Networking** > **Tunnels** and select
   **Create a tunnel**.
2. Enter a name, for example `homework`, and select **Create Tunnel**.
3. Cloudflare shows an installation command. Do **not** run it. Copy only the long text
   that starts with `eyJ`: this is your tunnel token. Keep it secret.

### O3. Install cloudflared, save the token and start the tunnel

1. Install cloudflared.

   **Windows (PowerShell)**

   ```powershell
   winget install --id Cloudflare.cloudflared
   ```

   If `winget` is not found, download the Windows installer (`.msi`) from the
   [cloudflared downloads page](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/).

   **macOS** (needs [Homebrew](https://brew.sh))

   ```bash
   brew install cloudflared
   ```

   **Linux:** follow the instructions for your system on <https://pkg.cloudflare.com/>

2. **Open a new terminal** in the project folder (see step 2) and check the installation.
   Any system:

   ```
   cloudflared --version
   ```

   **You should see** something like `cloudflared version 2026.3.0`.

3. Copy the example file.

   **Windows (PowerShell)**

   ```powershell
   Copy-Item .env.example .env
   ```

   **macOS and Linux**

   ```bash
   cp .env.example .env
   ```

4. Open `.env` in a text editor, paste your token directly after `TUNNEL_TOKEN=` and save.
5. Start the tunnel.

   **Windows (PowerShell)**

   ```powershell
   python tunnel.py
   ```

   **macOS and Linux**

   ```bash
   python3 tunnel.py
   ```

**You should see** `Registered tunnel connection`. In Cloudflare, the tunnel becomes
**Healthy**. Keep this terminal open: closing it, or pressing Ctrl+C, stops the tunnel.
Use another terminal for the heart rate monitor. The text in the terminal can contain your
domain name, so do not share screenshots of it.

### O4. Connect your domain name to the tunnel

1. In Cloudflare, go to **Networking** > **Tunnels** and select your tunnel.
2. On the **Routes** tab, select **Add route** > **Published application**.
3. Subdomain: `ha`. Domain: choose your domain. Service URL: `http://127.0.0.1:8123`
4. Select **Add route**.

**You should see** the Home Assistant login page at `https://ha.example.com` (with your own
domain).

### O5. Connect the phone app

1. Install **Home Assistant** from Google Play or the App Store.
2. Choose to enter the address manually and type `https://ha.example.com` (with your own
   domain).
3. Log in, and open the **Heart Monitor** dashboard.
4. Turn off Wi-Fi on the phone and test again with mobile data.

**You should see** the same live values as on your computer.

---

## Troubleshooting

### There are no sensors in Home Assistant

1. Is the window open, and does it show **MQTT: Connected**?
2. Is the **Discovery prefix** in the MQTT options exactly the same as `prefix` in
   `config.json`? Check for spaces and missing characters. This is the most common mistake.
3. Is **Enable discovery** on in the MQTT options?
4. Close the window and start the program again.

### No connection to the broker

The window shows **Broker unreachable, retrying...** or keeps disconnecting.

1. Check your internet connection.
2. Test the port. **Windows (PowerShell):**

   ```powershell
   Test-NetConnection broker.hivemq.com -Port 1883
   ```

   **macOS and Linux:**

   ```bash
   nc -vz broker.hivemq.com 1883
   ```

   `TcpTestSucceeded : True` or `succeeded` means that the port is open. If it fails, your
   network blocks port 1883. Try another network, such as a phone hotspot.
3. If it connects and disconnects again and again, a second copy of the program is running
   with the same `client_id`. Close one of them.

### Port 8123 is already in use

`docker compose up -d` shows `port is already allocated` or `address already in use`.
Another program, often another Home Assistant, uses the port. Stop that program, or use
another port:

1. In `docker-compose.yml`, change `"127.0.0.1:8123:8123"` to `"127.0.0.1:8124:8123"`.
   Change only the first 8123.
2. Run `docker compose up -d` again.
3. Use <http://localhost:8124> instead of <http://localhost:8123> in this guide.

### Tkinter is missing

The error is `No module named 'tkinter'` or `No module named '_tkinter'`.

- **Windows:** run the Python installer again, choose **Modify**, and select
  **tcl/tk and IDLE**.
- **macOS:** use Python from python.org. With Homebrew: `brew install python-tk`.
- **Linux:** `sudo apt install python3-tk`

Then delete the `.venv` folder and repeat step 5.

### "400: Bad Request" through the tunnel (OPTIONAL part)

Home Assistant does not trust the tunnel yet.

1. Repeat O1. The trusted proxy must be `172.30.0.0/24`, the same as `subnet` in
   `docker-compose.yml`.
2. Did you confirm the settings within 5 minutes after the restart? If not, Home Assistant
   restored the old settings.

### "502 Bad Gateway" through the tunnel (OPTIONAL part)

The tunnel works, but it cannot reach Home Assistant.

1. Does <http://localhost:8123> open on the computer itself? If not, repeat step 3.
2. Is the Service URL in O4 exactly `http://127.0.0.1:8123`? If you changed the port, use
   your own port here too.

### "cloudflared is not installed" (OPTIONAL part)

Open a new terminal and try again. If it still fails, repeat part 1 of O3.

### "Provided Tunnel token is not valid" (OPTIONAL part)

Copy the token again: only the long text that starts with `eyJ`, without the rest of the
command. Save `.env` and start the tunnel again.

---

## Uninstall

1. Close the window. Then remove the device from Home Assistant and the broker.

   **Windows (PowerShell)**

   ```powershell
   .\.venv\Scripts\python.exe main.py --remove
   ```

   **macOS and Linux**

   ```bash
   ./.venv/bin/python main.py --remove
   ```

   **You should see:** `The device was removed.`

2. Stop and remove the containers. Any system:

   ```
   docker compose down
   docker image rm ghcr.io/home-assistant/home-assistant:stable
   ```

3. Only if you used the tunnel: stop it with Ctrl+C. Remove cloudflared with
   `winget uninstall --id Cloudflare.cloudflared` (Windows; or use Settings > Apps) or `brew uninstall cloudflared`
   (macOS); on Linux, use your package manager. In Cloudflare, delete the tunnel and the DNS record `ha`. Remove the server from the
   phone app.
4. Delete the project folder. This also deletes your Home Assistant account and history.
   On Linux the folder `ha_config` belongs to root, so use `sudo rm -r ha_config` first.
5. Uninstall Docker and Python if you do not need them anymore.
