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
    {"id": 1, "code": 200, "group": "Badai Petir", "deskripsi": "Badai petir disertai hujan ringan"},
    {"id": 2, "code": 201, "group": "Badai Petir", "deskripsi": "Badai petir disertai hujan"},
    {"id": 3, "code": 202, "group": "Badai Petir", "deskripsi": "Badai petir disertai hujan lebat"},
    {"id": 4, "code": 210, "group": "Badai Petir", "deskripsi": "Badai petir ringan"},
    {"id": 5, "code": 211, "group": "Badai Petir", "deskripsi": "Badai petir"},
    {"id": 6, "code": 212, "group": "Badai Petir", "deskripsi": "Badai petir kuat/berat"},
    {"id": 7, "code": 221, "group": "Badai Petir", "deskripsi": "Badai petir tidak merata (datang-putus/acak)"},
    {"id": 8, "code": 230, "group": "Badai Petir", "deskripsi": "Badai petir disertai gerimis ringan"},
    {"id": 9, "code": 231, "group": "Badai Petir", "deskripsi": "Badai petir disertai gerimis"},
    {"id": 10, "code": 232, "group": "Badai Petir", "deskripsi": "Badai petir disertai gerimis lebat"},

    {"id": 11, "code": 300, "group": "Gerimis", "deskripsi": "Gerimis ringan"},
    {"id": 12, "code": 301, "group": "Gerimis", "deskripsi": "Gerimis"},
    {"id": 13, "code": 302, "group": "Gerimis", "deskripsi": "Gerimis lebat"},
    {"id": 14, "code": 310, "group": "Gerimis", "deskripsi": "Hujan gerimis ringan"},
    {"id": 15, "code": 311, "group": "Gerimis", "deskripsi": "Hujan gerimis"},
    {"id": 16, "code": 312, "group": "Gerimis", "deskripsi": "Hujan gerimis lebat"},
    {"id": 17, "code": 313, "group": "Gerimis", "deskripsi": "Hujan sesaat disertai gerimis"},
    {"id": 18, "code": 314, "group": "Gerimis", "deskripsi": "Hujan sesaat deras disertai gerimis"},
    {"id": 19, "code": 321, "group": "Gerimis", "deskripsi": "Gerimis sesaat (shower)"},

    {"id": 20, "code": 500, "group": "Hujan", "deskripsi": "Hujan ringan"},
    {"id": 21, "code": 501, "group": "Hujan", "deskripsi": "Hujan sedang"},
    {"id": 22, "code": 502, "group": "Hujan", "deskripsi": "Hujan lebat"},
    {"id": 23, "code": 503, "group": "Hujan", "deskripsi": "Hujan sangat lebat"},
    {"id": 24, "code": 504, "group": "Hujan", "deskripsi": "Hujan ekstrem"},
    {"id": 25, "code": 511, "group": "Hujan", "deskripsi": "Hujan beku"},
    {"id": 26, "code": 520, "group": "Hujan", "deskripsi": "Hujan sesaat ringan"},
    {"id": 27, "code": 521, "group": "Hujan", "deskripsi": "Hujan sesaat"},
    {"id": 28, "code": 522, "group": "Hujan", "deskripsi": "Hujan sesaat lebat"},
    {"id": 29, "code": 531, "group": "Hujan", "deskripsi": "Hujan sesaat tidak merata"},

    {"id": 30, "code": 600, "group": "Salju", "deskripsi": "Salju ringan"},
    {"id": 31, "code": 601, "group": "Salju", "deskripsi": "Salju"},
    {"id": 32, "code": 602, "group": "Salju", "deskripsi": "Salju lebat"},
    {"id": 33, "code": 611, "group": "Salju", "deskripsi": "Hujan es / sleet"},
    {"id": 34, "code": 612, "group": "Salju", "deskripsi": "Hujan es sesaat ringan"},
    {"id": 35, "code": 613, "group": "Salju", "deskripsi": "Hujan es sesaat"},
    {"id": 36, "code": 615, "group": "Salju", "deskripsi": "Hujan ringan bercampur salju"},
    {"id": 37, "code": 616, "group": "Salju", "deskripsi": "Hujan bercampur salju"},
    {"id": 38, "code": 620, "group": "Salju", "deskripsi": "Salju sesaat ringan"},
    {"id": 39, "code": 621, "group": "Salju", "deskripsi": "Salju sesaat"},
    {"id": 40, "code": 622, "group": "Salju", "deskripsi": "Salju sesaat lebat"},

    {"id": 41, "code": 701, "group": "Atmosfer", "deskripsi": "Kabut tipis (mist)"},
    {"id": 42, "code": 711, "group": "Atmosfer", "deskripsi": "Asap"},
    {"id": 43, "code": 721, "group": "Atmosfer", "deskripsi": "Kabut asap (haze)"},
    {"id": 44, "code": 731, "group": "Atmosfer", "deskripsi": "Pusaran pasir/debu"},
    {"id": 45, "code": 741, "group": "Atmosfer", "deskripsi": "Kabut tebal (fog)"},
    {"id": 46, "code": 751, "group": "Atmosfer", "deskripsi": "Pasir"},
    {"id": 47, "code": 761, "group": "Atmosfer", "deskripsi": "Debu"},
    {"id": 48, "code": 762, "group": "Atmosfer", "deskripsi": "Abu vulkanik"},
    {"id": 49, "code": 771, "group": "Atmosfer", "deskripsi": "Angin kencang mendadak (squalls)"},
    {"id": 50, "code": 781, "group": "Atmosfer", "deskripsi": "Tornado"},

    {"id": 51, "code": 800, "group": "Cerah", "deskripsi": "Langit cerah"},

    {"id": 52, "code": 801, "group": "Berawan", "deskripsi": "Sedikit awan (11–25%)"},
    {"id": 53, "code": 802, "group": "Berawan", "deskripsi": "Awan tersebar (25–50%)"},
    {"id": 54, "code": 803, "group": "Berawan", "deskripsi": "Awan terputus/pecah (51–84%)"},
    {"id": 55, "code": 804, "group": "Berawan", "deskripsi": "Mendung/awan tertutup (85–100%)"},
]

CODE_TO_ROW = {row["code"]: row for row in DAFTAR_CUACA}


# =========================
# Decision tree rekomendasi budidaya padi (expert rule-based)
# (versi variatif: pakai code + hujan_mm + visibility + cloud)
# =========================

def grup_cuaca_from_code(code: int) -> str:
    if 200 <= code <= 232:
        return "Badai Petir"
    if 300 <= code <= 321:
        return "Gerimis"
    if 500 <= code <= 531:
        return "Hujan"
    if 600 <= code <= 622:
        return "Salju"
    if 701 <= code <= 781:
        return "Atmosfer"
    if code == 800:
        return "Cerah"
    if 801 <= code <= 804:
        return "Berawan"
    return "Tidak Dikenali"


def klasifikasi_rekomendasi(
    code: int,
    suhu: float,
    kelembapan: int,
    angin: float,
    hujan_mm: float = 0.0,
    visibility_m: Optional[int] = None,
    cloud_percent: Optional[int] = None
) -> str:
    cuaca = grup_cuaca_from_code(code)

    # CERAH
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

    # BADAI PETIR / ANGIN EKSTREM
    if cuaca == "Badai Petir" or code in (771, 781):
        if angin > 10.0:
            return "Tunda seluruh aktivitas. Amankan peralatan dan benih. Risiko rebah dan kerusakan tanaman sangat tinggi."
        return "Tunda aktivitas lapangan. Pastikan saluran air lancar. Segera evaluasi kondisi setelah cuaca membaik."

    # HUJAN (variatif dengan hujan_mm)
    if cuaca == "Hujan":
        if hujan_mm >= 10:
            return "Hujan lebat: prioritaskan drainase, cegah genangan/erosi. Tunda pemupukan & penyemprotan cair."
        if hujan_mm >= 5:
            return "Hujan sedang: tunda penyemprotan cair. Pantau genangan dan cek saluran air."
        if hujan_mm >= 1:
            return "Hujan ringan: tunda penyemprotan/pupuk cair (risiko wash-off). Tetap monitoring gulma & hama."
        return "Ada potensi hujan: tunda aplikasi cair jika daun masih basah. Pantau drainase."

    # GERIMIS
    if cuaca == "Gerimis":
        if kelembapan > 85:
            return "Gerimis + lembap tinggi: risiko penyakit jamur meningkat. Tunda penyemprotan cair, pantau blas/hawar."
        return "Gerimis ringan: aktivitas terbatas oke. Hindari aplikasi cair jika daun masih basah."

    # BERAWAN
    if cuaca == "Berawan":
        if kelembapan > 85:
            return "Berawan + lembap tinggi: waspadai blas/hawar. Tingkatkan aerasi, kurangi kepadatan tajuk."
        if (cloud_percent is not None) and cloud_percent >= 85:
            return "Mendung tebal: pengeringan lambat. Tunda penyemprotan jika daun basah, tetap pantau penyakit."
        return "Berawan: aktivitas normal. Tetap pantau perubahan cuaca."

    # ATMOSFER
    if cuaca == "Atmosfer":
        kabut_asap = {701, 711, 721, 741}  # mist, smoke, haze, fog
        debu_pasir = {731, 751, 761, 762}  # sand/dust whirls, sand, dust, volcanic ash

        if code in kabut_asap:
            if (visibility_m is not None) and visibility_m < 3000:
                return "Kabut/asap pekat (visibilitas rendah): kurangi aktivitas lapangan, pantau blas/hawar."
            if kelembapan > 85:
                return "Kabut/asap + lembap tinggi: risiko penyakit jamur meningkat. Pantau blas/hawar, tingkatkan aerasi."
            return "Kabut/asap: pantau kondisi tajuk & visibilitas. Hindari penyemprotan jika daun basah."

        if code in debu_pasir:
            if angin > 10.0:
                return "Debu/pasir + angin kencang: lindungi tanaman (barier angin). Risiko pengikisan & stres meningkat."
            return "Debu/pasir: siram berkala. Gunakan mulsa untuk menjaga kelembapan tanah."

        return "Fenomena atmosfer: pantau kondisi lapangan & risiko penyakit/visibilitas."

    # SALJU
    if cuaca == "Salju":
        return "Waspadai suhu rendah/hujan es. Minimalkan aktivitas lapangan dan cek kondisi tanaman setelah kejadian."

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

    # OneCall daily "rain" = total mm for the day (may be absent)
    rain_mm = float(day.get("rain", 0.0) or 0.0)

    weather0 = (day.get("weather") or [{}])[0] or {}
    code = int(weather0.get("id", -1))
    id_cuaca, group, desc = map_code(code)

    # ✅ IMPORTANT: decision tree pakai "code", bukan "idCuaca"
    saran = klasifikasi_rekomendasi(
        code=code,
        suhu=suhu_day,
        kelembapan=humidity,
        angin=wind_speed,
        hujan_mm=rain_mm,
        visibility_m=None,          # daily tidak ada visibility
        cloud_percent=clouds
    )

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


def process_onecall(payload: Dict[str, Any], kota: str = "", negara: str = "") -> Dict[str, Any]:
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

    # current rain: {"1h": mm} or absent
    rain1h = 0.0
    rain_obj = current.get("rain")
    if isinstance(rain_obj, dict):
        rain1h = float(rain_obj.get("1h", 0.0) or 0.0)
    elif isinstance(rain_obj, (int, float)):
        rain1h = float(rain_obj)

    weather0 = (current.get("weather") or [{}])[0] or {}
    code = int(weather0.get("id", -1))
    id_cuaca, group, desc = map_code(code)

    # ✅ IMPORTANT: decision tree pakai "code", bukan "idCuaca"
    saran = klasifikasi_rekomendasi(
        code=code,
        suhu=suhu,
        kelembapan=humidity,
        angin=wind_speed,
        hujan_mm=rain1h,
        visibility_m=visibility,
        cloud_percent=clouds
    )

    # ===== FORECAST MAX 8 DAYS =====
    daily_8 = [build_day_forecast(d) for d in daily[:8]]

    return {
        "meta": {
            "valid": True,
            "waktu_wib": unix_to_wib_str(dt_ts),
            "kota": kota,
            "negara": negara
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

    kota = str(payload.get("kota", "")).strip()
    negara = str(payload.get("negara", "")).strip()
    latlon = _extract_lat_lon(payload)
    if latlon is None:
        err = {"meta": {"valid": False}, "error": "lat/lon tidak valid. Contoh: {'lat': 3.63206, 'lon': 98.93649}"}
        return json.dumps(err, ensure_ascii=False, separators=(",", ":"))

    lat, lon = latlon

    try:
        ow = await fetch_onecall(lat, lon)
        result = process_onecall(ow, kota=kota, negara=negara)
        out_str = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
        logging.info("Result JSON producer_id=%s topic=%s", producer_id, topic)
        return out_str
    except Exception as e:
        logging.exception("Processing failed producer_id=%s topic=%s err=%s", producer_id, topic, e)
        err = {"meta": {"valid": False}, "error": str(e)}
        return json.dumps(err, ensure_ascii=False, separators=(",", ":"))
