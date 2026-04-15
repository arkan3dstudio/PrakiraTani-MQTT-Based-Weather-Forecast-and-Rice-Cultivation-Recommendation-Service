# PrakiraTani-MQTT-Based-Weather-Forecast-and-Rice-Cultivation-Recommendation-Service
Layanan Python berbasis MQTT untuk memproses data lokasi, mengambil prakiraan cuaca dari OpenWeather, dan menghasilkan rekomendasi agronomis budidaya padi secara rule-based.

Analisis code kamu
Gambaran umum

Project ini adalah service MQTT asynchronous yang:

subscribe pesan dari topic tertentu,
membaca payload JSON berisi lat/lon,
mengambil data cuaca dari OpenWeather One Call 3.0,
mengubahnya menjadi format JSON yang lebih terstruktur,
menambahkan rekomendasi agronomis budidaya padi berbasis rule-based expert system,
lalu publish hasilnya kembali ke topic MQTT lain.

Secara konsep, ini sudah bagus karena project kamu bukan cuma “MQTT listener”, tetapi pipeline data cuaca → analisis → rekomendasi pertanian.

Nilai plus project kamu
1. Arsitektur sudah jelas dan modular

Pembagian file sudah rapi:

main.py untuk bootstrap aplikasi
mqtt_handler.py untuk koneksi, subscribe, queue, publish
processor.py untuk validasi, fetch API, transform data, dan rule-based logic
config.py untuk konfigurasi
logging_setup.py untuk logging dasar

Ini bagus untuk maintenance dan scaling.

2. Sudah pakai async queue + semaphore

Kamu memakai asyncio.Queue dan Semaphore(MAX_CONCURRENCY) untuk membatasi pemrosesan pesan secara paralel. Ini keputusan yang bagus untuk aplikasi MQTT yang menerima banyak message.

3. Logic domain pertanian cukup kuat

Bagian klasifikasi_rekomendasi() adalah inti nilai jual project ini. Kamu tidak hanya menampilkan cuaca, tapi menerjemahkan kondisi cuaca menjadi aksi praktis untuk budidaya padi, misalnya:

tunda penyemprotan,
prioritaskan drainase,
waspadai jamur,
lakukan irigasi,
amankan alat saat badai.

Ini membuat repo kamu punya identitas yang kuat.

4. Output JSON cukup rapi

Struktur hasil seperti meta, sun, cuaca, atmosfer, angin, rekomendasi, dan forecast sudah enak dipakai oleh client lain seperti dashboard, ESP32, mobile app, atau backend lanjutan.

5. Sudah containerized

Ada docker-compose.yml untuk menjalankan service dan itu sudah bagus untuk deployment sederhana.
