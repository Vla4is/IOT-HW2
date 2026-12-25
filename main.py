"""Mock Heart Rate Monitor for Home Assistant. All data is simulated.

python main.py            opens the window
python main.py --remove   removes the device from Home Assistant
                          (close the window first)
"""

import argparse
import json
import sys
from pathlib import Path

from mqtt_client import MqttPublisher
from simulation import HeartRateSimulator
from ui import MonitorWindow

CONFIG_FILE = Path(__file__).with_name("config.json")


def load_config():
    if not CONFIG_FILE.exists():
        sys.exit("config.json is missing. Copy config.example.json to config.json "
                 "and replace each xxxxxxxx with your own random characters.")
    config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    if "xxxxxxxx" in config["prefix"] + config["client_id"]:
        sys.exit("Replace each xxxxxxxx in config.json with your own random characters.")
    return config


def main():
    parser = argparse.ArgumentParser(description="Mock Heart Rate Monitor")
    parser.add_argument("--remove", action="store_true",
                        help="clear the retained MQTT messages and exit")
    args = parser.parse_args()

    publisher = MqttPublisher(load_config())

    if args.remove:
        if not publisher.remove():
            sys.exit("Could not remove the device: no confirmation from the broker.")
        print("The device was removed.")
        return

    window = MonitorWindow(HeartRateSimulator(), publisher)
    publisher.start()
    try:
        window.run()      # waits here until the window is closed
    finally:
        publisher.stop()  # also runs after an error or Ctrl+C


if __name__ == "__main__":
    main()
