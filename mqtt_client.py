"""Sends the simulated data to Home Assistant through an MQTT broker, and
listens for the "Find my device" command.

paho-mqtt runs the network in a background thread. The on_... functions below
are called from that thread, so they must never touch the Tkinter window. They
only set self.status or a yes/no flag, which the window reads by itself.
"""

import json
import threading

import paho.mqtt.client as mqtt

DEVICE_ID = "mock_heart_rate_monitor"


def sensor(key, name, **extra):
    """Describe one Home Assistant sensor that reads `key` from the state JSON."""
    return {
        "platform": "sensor",
        "unique_id": f"{DEVICE_ID}_{key}",
        "name": name,
        "value_template": "{{ value_json." + key + " }}",
        **extra,
    }


class MqttPublisher:
    def __init__(self, config):
        self.broker = config["broker"]
        self.port = config["port"]

        # Every topic starts with our own unique prefix (public broker!).
        prefix = config["prefix"]
        self.discovery_topic = f"{prefix}/device/{DEVICE_ID}/config"
        self.state_topic = f"{prefix}/{DEVICE_ID}/state"
        self.availability_topic = f"{prefix}/{DEVICE_ID}/availability"
        self.find_topic = f"{prefix}/{DEVICE_ID}/find"  # commands TO this program
        self.ha_status_topic = f"{prefix}/status"

        self.status = "Connecting..."      # shown in the window
        self.connected = threading.Event()  # a thread-safe yes/no flag
        self.find_requested = threading.Event()  # set by "Find my device"
        self.last_state = None              # sent again after a reconnect
        self.removing = False               # True only for --remove

        self.client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=config["client_id"])
        self.client.on_connect = self._on_connect
        self.client.on_connect_fail = self._on_connect_fail
        self.client.on_disconnect = self._on_disconnect
        self.client.on_message = self._on_message
        # After a lost connection, wait 1, 2, 4... up to 30 seconds per retry.
        self.client.reconnect_delay_set(min_delay=1, max_delay=30)

    # ---------- Called by the main program ----------

    def start(self):
        """Connect in the background. Returns at once, even without internet."""
        # Last will: the broker sends this for us if we vanish unexpectedly.
        self.client.will_set(self.availability_topic, "offline", qos=1, retain=True)
        self._connect()

    def publish_state(self, values):
        """Send the current values, or only remember them if not connected."""
        self.last_state = values
        self._publish(self.state_topic, json.dumps(values))

    def stop(self):
        """Clean shutdown: say "offline", disconnect, stop the thread."""
        self._publish_and_wait(self.availability_topic, "offline")
        self.client.disconnect()
        self.client.loop_stop()

    def remove(self):
        """Delete our retained messages, so the device leaves Home Assistant."""
        self.removing = True
        self._connect()
        success = self.connected.wait(timeout=15)
        if success:
            # An empty retained message deletes the stored one.
            for topic in (self.discovery_topic, self.availability_topic):
                success = self._publish_and_wait(topic, "") and success
        self.client.disconnect()
        self.client.loop_stop()
        return success

    # ---------- Called by paho in the background thread ----------

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            self.status = f"Refused: {reason_code}"
            return
        self.status = "Connected"
        self.connected.set()
        print("[MQTT] connected")
        if not self.removing:
            # Subscribe here, so that it also happens after every reconnect.
            client.subscribe(self.ha_status_topic, qos=1)
            client.subscribe(self.find_topic, qos=1)
            self._announce()

    def _on_connect_fail(self, client, userdata):
        self.status = "Broker unreachable, retrying..."
        print("[MQTT] broker unreachable, retrying")

    def _on_disconnect(self, client, userdata, flags, reason_code, properties):
        self.connected.clear()
        self.status = "Disconnected, reconnecting..."
        print(f"[MQTT] disconnected ({reason_code})")

    def _on_message(self, client, userdata, message):
        # Home Assistant sends "online" when it (re)starts.
        if message.topic == self.ha_status_topic and message.payload == b"online":
            print("[MQTT] Home Assistant is online, announcing again")
            self._announce()

        # The button was pressed in Home Assistant. Anything else than "FIND" is
        # ignored, and so is an old message that the broker kept (retained).
        if (message.topic == self.find_topic and message.payload == b"FIND"
                and not message.retain):
            print("[MQTT] find my device")
            self.find_requested.set()  # the window sees this flag and blinks

    # ---------- Helpers ----------

    def _connect(self):
        self.client.connect_async(self.broker, self.port, keepalive=30)
        self.client.loop_start()  # starts the background thread

    def _announce(self):
        """Tell Home Assistant who we are, that we are online, and our values."""
        self._publish(self.discovery_topic, json.dumps(self.discovery_message()),
                      retain=True)
        self._publish(self.availability_topic, "online", retain=True)
        if self.last_state is not None:
            self._publish(self.state_topic, json.dumps(self.last_state))

    def _publish(self, topic, payload, retain=False):
        """Send one message. Skip it if not connected, so no old data piles up."""
        if not self.connected.is_set():
            return None
        print(f"[MQTT] {topic}{' (retained)' if retain else ''}: {payload or '<empty>'}")
        # qos=1: the broker confirms that it received the message.
        return self.client.publish(topic, payload, qos=1, retain=retain)

    def _publish_and_wait(self, topic, payload):
        """Send a retained message and wait until the broker has confirmed it."""
        message = self._publish(topic, payload, retain=True)
        if message is None:
            return False
        try:
            message.wait_for_publish(timeout=5)
            return message.is_published()
        except RuntimeError:  # the connection was lost at this very moment
            return False

    def discovery_message(self):
        """One message that describes the device, its sensors and its button."""
        return {
            "device": {
                "identifiers": [DEVICE_ID],
                "name": "Mock Heart Rate Monitor",
                "manufacturer": "Homework project",
                "model": "Simulated wearable",
            },
            "origin": {"name": "Mock heart rate script", "sw_version": "1.0"},
            # These two topics are shared by everything below.
            "state_topic": self.state_topic,
            "availability_topic": self.availability_topic,
            "components": {
                "heart_rate": sensor(
                    "heart_rate", "Heart rate", unit_of_measurement="bpm",
                    state_class="measurement", icon="mdi:heart-pulse"),
                "oxygen": sensor(
                    "oxygen", "Blood oxygen", unit_of_measurement="%",
                    state_class="measurement", icon="mdi:water-percent"),
                "temperature": sensor(
                    "temperature", "Body temperature", unit_of_measurement="°C",
                    device_class="temperature", state_class="measurement"),
                "battery": sensor(
                    "battery", "Battery", unit_of_measurement="%",
                    device_class="battery", state_class="measurement"),
                "activity": sensor(
                    "activity", "Activity", device_class="enum",
                    options=["sleeping", "calm", "exercising"]),
                # A button works the other way: Home Assistant sends "FIND" to us.
                "find": {
                    "platform": "button",
                    "unique_id": f"{DEVICE_ID}_find",
                    "name": "Find my device",
                    "icon": "mdi:bell-ring",
                    "command_topic": self.find_topic,
                    "payload_press": "FIND",
                },
            },
        }
