import os, time, random, influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS

URL = "http://localhost:8086"
TOKEN = os.getenv("INFLUX_TOKEN", "")
ORG = "politani"
BUCKET = "sensor_pertanian"

client = influxdb_client.InfluxDBClient(url=URL, token=TOKEN, org=ORG)
write_api = client.write_api(write_options=SYNCHRONOUS)

print("Mulai mengirim 20 data telemetri ke InfluxDB...")
for i in range(1, 21):
    suhu = round(random.uniform(26.0, 34.5), 2)
    kelembaban = round(random.uniform(55.0, 82.0), 2)
    point = (
        influxdb_client.Point("iklim_mikro")
        .tag("lokasi", "Lahan_A")
        .tag("node_id", "ESP32_01")
        .field("suhu_udara", float(suhu))
        .field("kelembaban_tanah", float(kelembaban))
    )
    write_api.write(bucket=BUCKET, org=ORG, record=point)
    print(f"[{i:02d}] Tersimpan -> Suhu: {suhu}°C | Kelembaban: {kelembaban}%")
    time.sleep(1)
client.close()
