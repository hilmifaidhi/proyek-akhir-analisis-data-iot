import os, time, random, influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS

client = influxdb_client.InfluxDBClient(
    url="http://localhost:8086",
    token=os.getenv("INFLUX_TOKEN", ""),
    org="politani"
)
write_api = client.write_api(write_options=SYNCHRONOUS)

print("Mengirim simulasi suhu panas (>35°C) selama 3 menit untuk memicu Alert Telegram...")
try:
    for i in range(1, 91):
        suhu = round(random.uniform(35.8, 37.5), 2)
        kelembaban = round(random.uniform(40.0, 50.0), 2)
        point = (
            influxdb_client.Point("iklim_mikro")
            .tag("lokasi", "Lahan_A")
            .tag("node_id", "ESP32_01")
            .field("suhu_udara", float(suhu))
            .field("kelembaban_tanah", float(kelembaban))
        )
        write_api.write(bucket="sensor_pertanian", org="politani", record=point)
        print(f"[{i:02d}/90] Suhu Panas -> {suhu}°C | Kelembaban: {kelembaban}%")
        time.sleep(2)
except KeyboardInterrupt:
    print("\nDihentikan.")
finally:
    client.close()
