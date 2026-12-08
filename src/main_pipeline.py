import os, json, statistics
from collections import deque
import pandas as pd
import joblib
import paho.mqtt.client as mqtt
import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS

MQTT_BROKER, MQTT_PORT = "localhost", 1884
MQTT_USER, MQTT_PASS, MQTT_TOPIC = "admin", "passwordrahasia", "kebun/+/telemetri"
INFLUX_URL, INFLUX_ORG, INFLUX_BUCKET = "http://localhost:8086", "politani", "sensor_pertanian"
INFLUX_TOKEN = os.getenv("INFLUX_TOKEN", "")

print("[INIT] Memuat model 'model_isolation_iot.pkl'...")
model_iso = joblib.load("model_isolation_iot.pkl")
influx_client = influxdb_client.InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
write_api = influx_client.write_api(write_options=SYNCHRONOUS)

buffer_suhu = deque(maxlen=5)
buffer_kelembaban = deque(maxlen=5)
buffer_ph = deque(maxlen=5)
def bersihkan_dan_imputasi(nilai_mentah, b_bawah, b_atas, buf, default_val):
    try:
        val = float(nilai_mentah)
        if val < b_bawah or val > b_atas or pd.isna(val):
            raise ValueError("Outlier")
        status = "VALID"
    except (ValueError, TypeError):
        val = statistics.mean(buf) if len(buf) > 0 else default_val
        status = "IMPUTED_OR_CLEANED"
    buf.append(val)
    return val, round(statistics.mean(buf), 2), status

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"[PIPELINE AKTIF] Terhubung ke MQTT (kode: {reason_code}). Menunggu data...")
    client.subscribe(MQTT_TOPIC, qos=1)
def on_message(client, userdata, message):
    try:
        p = json.loads(message.payload.decode("utf-8"))
        lokasi, node_id = str(p.get("lokasi", "Zona_A")), str(p.get("node_id", "ESP32_01"))
        s_clean, s_sma, flag_s = bersihkan_dan_imputasi(p.get("suhu"), 10.0, 48.0, buffer_suhu, 28.0)
        rh_clean, rh_sma, _ = bersihkan_dan_imputasi(p.get("kelembaban"), 15.0, 100.0, buffer_kelembaban, 68.0)
        ph_clean, ph_sma, _ = bersihkan_dan_imputasi(p.get("ph_tanah"), 3.0, 9.5, buffer_ph, 6.5)
        df_fitur = pd.DataFrame([[s_sma, rh_sma, ph_sma]], columns=['suhu', 'kelembaban', 'ph_tanah'])
        label = int(model_iso.predict(df_fitur)[0])
        skor = float(model_iso.decision_function(df_fitur)[0])
        point = (
            influxdb_client.Point("smart_agriculture_pipeline")
            .tag("lokasi", lokasi).tag("node_id", node_id)
            .field("suhu_bersih", float(s_clean)).field("suhu_sma", float(s_sma))
            .field("kelembaban_sma", float(rh_sma)).field("ph_tanah_sma", float(ph_sma))
            .field("status_anomali", label).field("skor_anomali", round(skor, 4))
        )
        write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=point)
        teks = "NORMAL (+1)" if label == 1 else "!!! ANOMALI TERDETEKSI (-1) !!!"
        print(f"[{lokasi}] Suhu={s_sma}°C | RH={rh_sma}% | pH={ph_sma} | {flag_s} | AI: {teks}")
    except Exception as e:
        print(f"[ERROR PIPELINE] {e}")

if __name__ == "__main__":
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="Main_Pipeline_Orchestrator")
    c.username_pw_set(MQTT_USER, MQTT_PASS)
    c.on_connect, c.on_message = on_connect, on_message
    c.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    try:
        c.loop_forever()
    except KeyboardInterrupt:
        influx_client.close()
