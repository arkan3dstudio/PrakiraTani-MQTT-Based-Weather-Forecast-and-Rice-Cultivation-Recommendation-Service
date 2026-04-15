# config.py
BROKER = "mqtt.arkan3dstudio.com"
PORT = 1884
USERNAME = "pkmunimed"
PASSWORD = "pkmunimed123"
CLIENT_ID = "Broker_client_Aws001"  # <-- ganti sesukamu

TOPIC_SUBSCRIBE = "pkmunimed/+/subcriber"
TOPIC_PUBLISH = "pkmunimed/{}/publisher"

QOS = 0
KEEPALIVE = 60

# batasi concurrency processing
MAX_CONCURRENCY = 200

# === OpenWeather ===
# OPENWEATHER_API_KEY = "c04aff3631a8224c57fd07bd2982b***" ini versi 2.5 
OPENWEATHER_API_KEY = "0d01b4aa36675cbf798b76ef7705a***"  # versi 3.0
