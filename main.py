# main.py
import asyncio

from config import BROKER, PORT, USERNAME, PASSWORD, KEEPALIVE
from logging_setup import setup_logging
from mqtt_handler import MqttApp

async def main():
    setup_logging()

    app = MqttApp()
    loop = asyncio.get_event_loop()
    app.setup(USERNAME, PASSWORD, loop)

    app.client.connect(BROKER, PORT, KEEPALIVE)
    app.client.loop_start()

    await app.worker()

if __name__ == "__main__":
    asyncio.run(main())
