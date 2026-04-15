# processor.py
import asyncio
import json
import logging
import time
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Optional, Tuple, List

import requests

from config import OPENWEATHER_API_KEY

WIB = timezone(timedelta(hours=7))
ONECALL_URL = "https://api.openweathermap.org/data/3.0/onecall"


def safe_json_loads(payload_bytes: bytes) -> Optional[Dict[str, Any]]:
    """Hanya menerima JSON object (dict)."""
    try:
        obj = json.loads(payload_bytes.decode("utf-8", errors="strict"))
        return obj if isinstance(obj, dict) else None
    except Exception:
        return None


def validate_payload(payload: Dict[str, Any]) -> bool:
    return isinstance(payload, dict) and len(payload) > 0


# =========================
# daftarcuaca.h (port)
# =========================
DAFTAR_CUACA = [
    {"id": 1, "code": 200, "group": "Badai Petir", "deskripsi": "Badai Petir & Hujan ringan"},
    {"id": 2, "code": 201, "group": "Badai Petir", "deskripsi": "Badai Petir & Hujan "},
    {"id": 3, "code": 202, "group": "Badai Petir", "deskripsi": "Badai Petir & Hujan Lebat"},
    {"id": 4, "code": 210, "group": "Badai Petir", "deskripsi": "Badai Petir Ringan"},
    {"id": 5, "code": 211, "group": "Badai Petir", "deskripsi": "Badai Petir"},
    {"id": 6, "code": 212, "group": "Badai Petir", "deskripsi": "Badai Petir Yang Berat"},
    {"id": 7, "code": 221, "group": "Badai Petir", "deskripsi": "Badai Petir & Gemuruh"},
    {"id": 8, "code": 230, "group": "Badai Petir", "deskripsi": "Badai Petir & Gerimis Ringan"},
    {"id": 9, "code": 231, "group": "Badai Petir", "deskripsi": "Badai Petir & Gerimis"},
    {"id": 10, "code": 232, "group": "Badai Petir", "deskripsi": "Badai Petir & Gerimis Lebat "},
    {"id": 11, "code": 300, "group": "Gerimis", "deskripsi": "Gerimis Ringan"},
    {"id": 12, "code": 301, "group": "Gerimis", "deskripsi": "Gerimis"},
    {"id": 13, "code": 302, "group": "Gerimis", "deskripsi": "Gerimis Lebat"},
    {"id": 14, "code": 310, "group": "Gerimis", "deskripsi": "Hujan Gerimis Ringan"},
    {"id": 15, "code": 311, "group": "Gerimis", "deskripsi": "Hujan Gerimis"},
    {"id": 16, "code": 312, "group": "Gerimis", "deskripsi": "Hujan Gerimis Lebat"},
    {"id": 17, "code": 313, "group": "Gerimis", "deskripsi": "Hujan Turun & Gerimis"},
    {"id": 18, "code": 314, "group": "Gerimis", "deskripsi": "Hujan Deras & Gerimis"},
    {"id": 19, "code": 321, "group": "Gerimis", "deskripsi": "Hujan Gerimis"},
    {"id": 20, "code": 500, "group": "Hujan", "deskripsi": "Hujan Ringan"},
    {"id": 21, "code": 501, "group": "Hujan", "deskripsi": "Hujan Sedang"},
    {"id": 22, "code": 502, "group": "Hujan", "deskripsi": "Hujan Intensitas Lebat"},
    {"id": 23, "code": 503, "group": "Hujan", "deskripsi": "Hujan Sangat Lebat"},
    {"id": 24, "code": 504, "group": "Hujan", "deskripsi": "Hujan Ekstream"},
    {"id": 25, "code": 511, "group": "Hujan", "deskripsi": "Hujan Beku"},
    {"id": 26, "code": 520, "group": "Hujan", "deskripsi": "Hujan Intensitas Ringan"},
    {"id": 27, "code": 521, "group": "Hujan", "deskripsi": "Hujan Turun"},
    {"id": 28, "code": 522, "group": "Hujan", "deskripsi": "Hujan Intensitas Lebat"},
    {"id": 29, "code": 531, "group": "Hujan", "deskripsi": "Hujan Turun Tidak Merata"},
    {"id": 30, "code": 701, "group": "Kabut/Mist", "deskripsi": "Berkabut Tipis"},
    {"id": 31, "code": 711, "group": "Asap", "deskripsi": "Berasap"},
    {"id": 32, "code": 721, "group": "Kabut/Haze", "deskripsi": "Berkabut Tipis"},
    {"id": 33, "code": 731, "group": "Debu", "deskripsi": "Berdebu & Angin"},
    {"id": 34, "code": 741, "group": "Kabut/Fog", "deskripsi": "Berkabut Tebal"},
    {"id": 35, "code": 751, "group": "Pasir", "deskripsi": "Berpasir"},
    {"id": 36, "code": 761, "group": "Debu", "deskripsi": "Berdebu"},
    {"id": 37, "code": 762, "group": "Debu", "deskripsi": "Berdebu Vulcanik"},
    {"id": 38, "code": 771, "group": "Badai", "deskripsi": "Badai"},
    {"id": 39, "code": 781, "group": "Tornado", "deskripsi": "Badai Tornado"},
    {"id": 40, "code": 800, "group": "Cerah", "deskripsi": "Langit Cerah"},
    {"id": 41, "code": 801, "group": "Berawan", "deskripsi": "Sedikit Awan 11-25%"},
    {"id": 42, "code": 802, "group": "Berawan", "deskripsi": "Awan Tersebar 25-50%"},
    {"id": 43, "code": 803, "group": "Berawan", "deskripsi": "Awan Pecah 51-84%"},
    {"id": 44, "code": 804, "group": "Berawan", "deskripsi": "Awan Mendung 85-100%"},
]
CODE_TO_ROW = {row["code"]: row for row in DAFTAR_CUACA}


# =========================
# decision tree (port + fix bug lembap)
# =========================
def grup_cuaca_from_id(id_cuaca: int) -> str:
    if 1 <= id_cuaca <= 10:
        return "Badai Petir"
    if 11 <= id_cuaca <= 19:
        return "Gerimis"
    if 20 <= id_cuaca <= 29:
        return "Hujan"
    if (30 <= id_cuaca <= 34) or (id_cuaca == 32):
        return "Kabut"
    if id_cuaca == 31:
        return "Asap"
    if id_cuaca in (35, 36, 37):
        return "Debu"
    if id_cuaca in (38, 39):
        return "Badai"
    if id_cuaca == 40:
        return "Cerah"
    if 41 <= id_cuaca <= 44:
        return "Berawan"
    return "Tidak Dikenali"


def klasifikasi_rekomendasi(id_cuaca: int, suhu: float, kelembapan: int, angin: float) -> str:
    cuaca = grup_cuaca_from_id(id_cuaca)

    if cuaca == "Cerah":
        if suhu > 35 and kelembapan < 60:
            return (
                "Perbanyak irigasi. Gunakan mulsa jika memungkinkan. "
                "Hindari pemupukan siang hari. Pantau gejala kekeringan daun."
            )
        elif suhu > 32:
            return "Lakukan irigasi rutin pagi/sore. Waspadai stres panas, terutama saat tanaman berbunga."
        else:
            return "Waktu ideal untuk pemupukan, pengendalian gulma, dan panen."

    if cuaca == "Hujan":
        if suhu < 18:
            return "Lindungi benih dari genangan dan suhu rendah. Pakai varietas toleran. Periksa drainase."
        return "Tunda pemupukan dan penyemprotan pestisida cair. Periksa drainase sawah agar tidak tergenang."

    if cuaca == "Berawan":
        if kelembapan > 85:  # FIX
            return "Waspadai penyakit blas dan hawar daun. Kurangi kepadatan tanaman. Tingkatkan sirkulasi udara."
        return "Aktivitas normal. Tetap pantau perubahan cuaca mendadak."

    if cuaca in ("Kabut", "Asap"):
        return "Pantau gejala penyakit jamur, seperti blast dan hawar. Kurangi kegiatan lapangan jika visibilitas rendah."

    if cuaca == "Gerimis":
        if kelembapan > 85:  # FIX
            return "Waspadai serangan penyakit jamur. Hindari penyemprotan pestisida cair. Pantau daun dan batang."
        return "Lanjutkan aktivitas ringan. Perhatikan perkembangan gulma dan hama."

    if (cuaca == "Badai Petir") or (cuaca == "Badai") or (id_cuaca == 39):
        if angin > 10.0:
            return "Tunda seluruh aktivitas. Amankan peralatan dan benih. Risiko rebah dan kerusakan tanaman sangat tinggi."
        return "Tunda aktivitas lapangan. Pastikan saluran air lancar. Segera evaluasi kondisi setelah cuaca membaik."

    if (cuaca == "Debu") or (cuaca == "Pasir"):
        if angin > 10.0:
            return "Lindungi tanaman dari pengikisan angin. Gunakan pelindung angin atau barier alami."
        return "Siram secara berkala. Gunakan mulsa untuk menjaga kelembapan tanah."

    return "Lanjutkan praktik budidaya padi sesuai rekomendasi GAP (Good Agricultural Practice)."


# =========================
# helpers
# =========================
def unix_to_wib_str(unix_time: int) -> str:
    dt = datetime.fromtimestamp(unix_time, tz=timezone.utc).astimezone(WIB)
    return dt.strftime("%d %b %Y %H:%M:%S")


def unix_to_wib_time(unix_time: int) -> str:
    dt = datetime.fromtimestamp(unix_time, tz=timezone.utc).astimezone(WIB)
    return dt.strftime("%H:%M:%S")


def interpret_arah_angin(deg: int) -> str:
    if deg >= 337.5 or deg < 22.5:
        return "Utara"
    elif deg >= 22.5 and deg < 67.5:
        return "Timur Laut"
    elif deg >= 67.5 and deg < 112.5:
        return "Timur"
    elif deg >= 112.5 and deg < 157.5:
        return "Tenggara"
    elif deg >= 157.5 and deg < 202.5:
        return "Selatan"
    elif deg >= 202.5 and deg < 247.5:
        return "Barat Daya"
    elif deg >= 247.5 and deg < 292.5:
        return "Barat"
    else:
        return "Barat Laut"


# =========================
# Fetch One Call 3.0
# =========================
def _fetch_onecall_sync(lat: float, lon: float, timeout_s: int = 20) -> Dict[str, Any]:
    if not OPENWEATHER_API_KEY:
        raise RuntimeError("OPENWEATHER_API_KEY belum diisi di config.py")

    params = {
        "lat": lat,
        "lon": lon,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",
        "exclude": "minutely,hourly,alerts",  # kita pakai current + daily
    }

    r = requests.get(ONECALL_URL, params=params, timeout=timeout_s)
    r.raise_for_status()
    return r.json()


async def fetch_onecall(lat: float, lon: float) -> Dict[str, Any]:
    return await asyncio.to_thread(_fetch_onecall_sync, lat, lon)


def map_code(code: int) -> Tuple[int, str, str]:
    row = CODE_TO_ROW.get(code)
    if not row:
        return -1, "-", "-"
    return int(row["id"]), str(row["group"]), str(row["deskripsi"])


def build_day_forecast(day: Dict[str, Any]) -> Dict[str, Any]:
    dt_ts = int(day.get("dt", 0) or 0)
    sunrise_ts = int(day.get("sunrise", 0) or 0)
    sunset_ts = int(day.get("sunset", 0) or 0)

    temp = day.get("temp", {}) or {}
    suhu_day = float(temp.get("day", 0.0))
    temp_min = float(temp.get("min", 0.0))
    temp_max = float(temp.get("max", 0.0))

    humidity = int(day.get("humidity", 0) or 0)
    pressure = int(day.get("pressure", 0) or 0)
    clouds = int(day.get("clouds", 0) or 0)

    wind_speed = float(day.get("wind_speed", 0.0) or 0.0)
    wind_deg = int(day.get("wind_deg", 0) or 0)
    gust = float(day.get("wind_gust", 0.0) or 0.0)

    rain_mm = float(day.get("rain", 0.0) or 0.0)

    weather0 = (day.get("weather") or [{}])[0] or {}
    code = int(weather0.get("id", -1))
    id_cuaca, group, desc = map_code(code)

    saran = None
    if id_cuaca != -1:
        saran = klasifikasi_rekomendasi(id_cuaca, suhu_day, humidity, wind_speed)

    return {
        "tanggal_wib": unix_to_wib_str(dt_ts),
        "sunrise_wib": unix_to_wib_time(sunrise_ts) if sunrise_ts else "00:00:00",
        "sunset_wib": unix_to_wib_time(sunset_ts) if sunset_ts else "00:00:00",
        "cuaca": {
            "code": code,
            "idCuaca": id_cuaca,
            "group": group,
            "deskripsi": desc,
            "cloud_percent": clouds,
        },
        "atmosfer": {
            "suhu_day_c": suhu_day,
            "temp_min_c": temp_min,
            "temp_max_c": temp_max,
            "humidity_percent": humidity,
            "pressure_hpa": pressure,
            "rain_mm": rain_mm,
        },
        "angin": {
            "speed_mps": wind_speed,
            "deg": wind_deg,
            "arah": interpret_arah_angin(wind_deg),
            "gust_mps": gust,
        },
        "rekomendasi": {
            "saran_agronomis": saran,
        },
    }


def process_onecall(payload: Dict[str, Any]) -> Dict[str, Any]:
    current = payload.get("current", {}) or {}
    daily = payload.get("daily", []) or []

    # ===== CURRENT =====
    dt_ts = int(current.get("dt", int(time.time())))
    sunrise_ts = int(current.get("sunrise", 0) or 0)
    sunset_ts = int(current.get("sunset", 0) or 0)

    suhu = float(current.get("temp", 0.0))
    feels_like = float(current.get("feels_like", 0.0))
    humidity = int(current.get("humidity", 0) or 0)
    pressure = int(current.get("pressure", 0) or 0)
    clouds = int(current.get("clouds", 0) or 0)
    visibility = int(current.get("visibility", 0) or 0)

    wind_speed = float(current.get("wind_speed", 0.0) or 0.0)
    wind_deg = int(current.get("wind_deg", 0) or 0)
    gust = float(current.get("wind_gust", 0.0) or 0.0)

    rain1h = 0.0
    rain_obj = current.get("rain")
    if isinstance(rain_obj, dict):
        rain1h = float(rain_obj.get("1h", 0.0) or 0.0)
    elif isinstance(rain_obj, (int, float)):
        rain1h = float(rain_obj)

    weather0 = (current.get("weather") or [{}])[0] or {}
    code = int(weather0.get("id", -1))
    id_cuaca, group, desc = map_code(code)

    saran = None
    if id_cuaca != -1:
        saran = klasifikasi_rekomendasi(id_cuaca, suhu, humidity, wind_speed)

    # ===== FORECAST MAX 8 DAYS =====
    daily_8 = [build_day_forecast(d) for d in daily[:8]]

    return {
        "meta": {
            "valid": True,
            "waktu_wib": unix_to_wib_str(dt_ts),
        },
        "sun": {
            "sunrise_wib": unix_to_wib_time(sunrise_ts) if sunrise_ts else "00:00:00",
            "sunset_wib": unix_to_wib_time(sunset_ts) if sunset_ts else "00:00:00",
        },
        "cuaca": {
            "code": code,
            "idCuaca": id_cuaca,
            "group": group,
            "deskripsi": desc,
            "cloud_percent": clouds,
            "visibility_m": visibility,
        },
        "atmosfer": {
            "suhu_c": suhu,
            "feels_like_c": feels_like,
            "humidity_percent": humidity,
            "pressure_hpa": pressure,
            "rain_1h_mm": rain1h,
        },
        "angin": {
            "speed_mps": wind_speed,
            "deg": wind_deg,
            "arah": interpret_arah_angin(wind_deg),
            "gust_mps": gust,
        },
        "lokasi": {
            "sea_level_hpa": None,
            "grnd_level_hpa": None,
            "keterangan": "Tidak diketahui",
        },
        "rekomendasi": {
            "saran_agronomis": saran,
        },
        "forecast": {
            "daily_8": daily_8,
        },
    }


def _extract_lat_lon(payload: Dict[str, Any]) -> Optional[Tuple[float, float]]:
    lat = payload.get("lat")
    lon = payload.get("lon", payload.get("long"))
    try:
        lat_f = float(lat)
        lon_f = float(lon)
        if not (-90.0 <= lat_f <= 90.0 and -180.0 <= lon_f <= 180.0):
            return None
        return lat_f, lon_f
    except Exception:
        return None


async def process_message(producer_id: str, topic: str, payload: Dict[str, Any]) -> str:
    if not validate_payload(payload):
        logging.warning("Invalid/empty JSON object from %s: %s", topic, payload)
        return ""

    latlon = _extract_lat_lon(payload)
    if latlon is None:
        err = {"meta": {"valid": False}, "error": "lat/lon tidak valid. Contoh: {'lat': 3.63206, 'lon': 98.93649}"}
        return json.dumps(err, ensure_ascii=False, separators=(",", ":"))

    lat, lon = latlon

    try:
        ow = await fetch_onecall(lat, lon)
        result = process_onecall(ow)
        out_str = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
        logging.info("Result JSON producer_id=%s topic=%s", producer_id, topic)
        return out_str
    except Exception as e:
        logging.exception("Processing failed producer_id=%s topic=%s err=%s", producer_id, topic, e)
        err = {"meta": {"valid": False}, "error": str(e)}
        return json.dumps(err, ensure_ascii=False, separators=(",", ":"))
