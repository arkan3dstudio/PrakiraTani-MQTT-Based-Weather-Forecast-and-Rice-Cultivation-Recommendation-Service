# processor.py
import json
import logging
from typing import Any, Dict, Optional

def safe_json_loads(payload_bytes: bytes) -> Optional[Dict[str, Any]]:
    """
    Hanya menerima JSON object (dict).
    """
    try:
        obj = json.loads(payload_bytes.decode("utf-8", errors="strict"))
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None

def validate_payload(payload: Dict[str, Any]) -> bool:
    return isinstance(payload, dict) and len(payload) > 0

async def process_message(producer_id: str, topic: str, payload: Dict[str, Any]) -> str:
    """
    Output hanya JSON result (tanpa input).
    """
    if not validate_payload(payload):
        logging.warning("Invalid/empty JSON object from %s: %s", topic, payload)
        return ""

    # TODO: ganti dengan hasil algoritma kamu nanti
    result = payload  # sementara: echo

    out_str = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
    logging.info("Result JSON producer_id=%s topic=%s out=%s", producer_id, topic, out_str)
    return out_str
