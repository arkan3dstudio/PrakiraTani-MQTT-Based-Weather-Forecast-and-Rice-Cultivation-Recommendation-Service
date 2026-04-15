import json
import time
import logging

import paho.mqtt.client as mqtt

# from config import BROKER, PORT, USERNAME, PASSWORD, CLIENT_ID, KEEPALIVE, QOS, TOPIC_TEMPLATE, PAYLOADS

# =========================
# MQTT Broker Configuration
# =========================
BROKER = "mqtt.arkan3dstudio.com"
PORT = 1884
USERNAME = "pkmunimed"
PASSWORD = "pkmunimed123"
CLIENT_ID = "Broker_Tester_Laptop_arkan"  # ganti jika perlu
TOPIC_SUBSCRIBE = "pkmunimed/+/subcriber"
TOPIC_PUBLISH = "pkmunimed/{}/publisher"
QOS = 0
KEEPALIVE = 60
PUBLISH_RETAIN = False

# Auto reconnect tuning
MQTT_RECONNECT_DELAY_MIN = 1
MQTT_RECONNECT_DELAY_MAX = 30
MAX_CONCURRENCY = 50
WORKER_COUNT = 20
QUEUE_MAXSIZE = 1000

# =========================
# HARD CODE PAYLOADS
# Tambah data baru cukup di list ini
# =========================
PAYLOADS = [
    {
        "producer_id": "001",
        "payload": {
            "lat": 3.4609072,
            "lon": 98.8886672,
            "kota": "Petangguhan",
            "negara": "ID"
        }
    },
    {
        "producer_id": "002",
        "payload": {
            "lat": 3.63206,
            "lon": 98.93649,
            "kota": "Medan",
            "negara": "ID"
        }
    },
    {
        "producer_id": "003",
        "payload": {
            "lat": 3.5952,
            "lon": 98.6722,
            "kota": "Binjai",
            "negara": "ID"
        }
    },
    {
        "producer_id": "004",
        "payload": {
            "lat": 3.3274,
            "lon": 99.1623,
            "kota": "Lubuk Pakam",
            "negara": "ID"
        }
    },
    {
        "producer_id": "005",
        "payload": {
            "lat": 2.9646,
            "lon": 99.0687,
            "kota": "Tebing Tinggi",
            "negara": "ID"
        }
    }
]

TOPIC_TEMPLATE = "pkmunimed/{}/subcriber"


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        logging.info("Connected to MQTT broker.")
    else:
        logging.error("Failed to connect to MQTT broker. rc=%s", rc)


def on_disconnect(client, userdata, rc):
    if rc == 0:
        logging.info("Disconnected from MQTT broker.")
    else:
        logging.warning("Unexpected disconnect. rc=%s", rc)


def main():
    setup_logging()

    client = mqtt.Client(client_id=f"{CLIENT_ID}_publisher_batch")
    client.username_pw_set(USERNAME, PASSWORD)

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect

    logging.info("Connecting to broker=%s port=%s", BROKER, PORT)
    client.connect(BROKER, PORT, KEEPALIVE)
    client.loop_start()

    time.sleep(2)

    for item in PAYLOADS:
        producer_id = item["producer_id"]
        payload = item["payload"]

        topic = TOPIC_TEMPLATE.format(producer_id)
        payload_str = json.dumps(payload, ensure_ascii=False)

        result = client.publish(topic, payload_str, qos=QOS)

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            logging.info("Published to %s | payload=%s", topic, payload_str)
        else:
            logging.error("Publish failed rc=%s topic=%s", result.rc, topic)

        time.sleep(1)

    time.sleep(2)
    client.loop_stop()
    client.disconnect()


if __name__ == "__main__":
    main()