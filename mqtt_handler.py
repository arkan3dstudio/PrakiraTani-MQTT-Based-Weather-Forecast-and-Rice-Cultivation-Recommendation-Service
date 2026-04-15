# mqtt_handler.py
import asyncio
import logging
from typing import Any, Dict, Tuple

import paho.mqtt.client as mqtt

from config import TOPIC_SUBSCRIBE, TOPIC_PUBLISH, QOS, MAX_CONCURRENCY, CLIENT_ID
from processor import safe_json_loads, process_message

MessageItem = Tuple[str, str, Dict[str, Any]]  # (producer_id, topic, payload_dict)

class MqttApp:
    def __init__(self):
        self.queue: asyncio.Queue[MessageItem] = asyncio.Queue()
        self.semaphore = asyncio.Semaphore(MAX_CONCURRENCY)
        self.client = mqtt.Client(client_id=CLIENT_ID)

    def setup(self, username: str, password: str, loop: asyncio.AbstractEventLoop):
        self.client.username_pw_set(username, password)
        self.client.user_data_set({"loop": loop})

        self.client.on_connect = self.on_connect
        self.client.on_disconnect = self.on_disconnect
        self.client.on_message = self.on_message

    # ---- MQTT callbacks ----
    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logging.info("MQTT Connected (rc=%s). Subscribing %s", rc, TOPIC_SUBSCRIBE)
            client.subscribe(TOPIC_SUBSCRIBE, qos=QOS)
        else:
            logging.error("MQTT Connection failed (rc=%s)", rc)

    def on_disconnect(self, client, userdata, rc):
        logging.warning("MQTT Disconnected (rc=%s)", rc)

    def on_message(self, client, userdata, msg):
        # topic: status/{producer_id}/producer
        parts = msg.topic.split("/")
        producer_id = parts[1] if len(parts) >= 3 else "unknown"

        payload = safe_json_loads(msg.payload)
        if payload is None:
            logging.error("Invalid JSON from topic=%s payload=%r", msg.topic, msg.payload[:200])
            return

        loop = userdata.get("loop")
        if loop is None:
            logging.error("Event loop not found in userdata.")
            return

        asyncio.run_coroutine_threadsafe(
            self.queue.put((producer_id, msg.topic, payload)),
            loop
        )

    # ---- Async workers ----
    async def worker(self):
        while True:
            producer_id, topic, payload = await self.queue.get()
            try:
                async with self.semaphore:
                    output = await process_message(producer_id, topic, payload)
                    if output == "":
                        continue

                    topic_publish = TOPIC_PUBLISH.format(producer_id)
                    #result = self.client.publish(topic_publish, output, qos=QOS)
                    result = self.client.publish(topic_publish, output, qos=QOS, retain=True)


                    if result.rc == 0:
                        #logging.info("Published to %s | output=%s", topic_publish, output)
                        logging.info("Published to %s | output=OK Terkirim", topic_publish)
                    else:
                        logging.error("Publish failed rc=%s to %s", result.rc, topic_publish)

            except Exception as e:
                logging.exception("Error in worker: %s", e)
            finally:
                self.queue.task_done()
