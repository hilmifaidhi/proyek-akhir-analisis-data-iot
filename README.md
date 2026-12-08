# 🌱 Smart Agriculture IoT: End-to-End Analytics & Anomaly Detection

Sistem pemantauan iklim mikro pertanian (*suhu udara*, *kelembaban tanah*, dan *pH tanah*) berbasis **IoT 5-Lapis** dengan pembersihan data *on-the-fly* dan deteksi dini anomali multivariat menggunakan **Isolation Forest**.

- **Nama:** Muhammad Hilmi Faidhi (`24254312032`)
- **Program Studi:** Teknologi Rekayasa Komputer — Politeknik Pertanian Negeri Payakumbuh
- **Mata Kuliah:** Analisis Data untuk IoT (Semester 5)

## 🏗️ Arsitektur Sistem 5-Lapis

```text
[1. Data Collector] ---> [2. MQTT Broker] ---> [3. Pipeline Worker] ---> [4. InfluxDB v2] ---> [5. Grafana + Telegram]
 sensor_simulator_e2e     Mosquitto (:1884)     Deque SMA-5 + AI .pkl     TSDB (:8086)          Dashboard (:3000) & EWS


