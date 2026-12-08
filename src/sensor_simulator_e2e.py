import time, json, random
import paho.mqtt.client as mqtt

c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="Simulator_Edge_ESP32")
c.username_pw_set("admin", "passwordrahasia")
c.connect("localhost", 1884, 60); c.loop_start()

print("=== SIMULATOR SENSOR SMART AGRICULTURE AKTIF ===")
try:
    siklus = 0
    while True:
        siklus += 1
        suhu = round(random.gauss(28.0, 1.2), 2)
        rh = round(100.0 - (1.15 * suhu) + random.gauss(0, 1.5), 2)
        ph = round(random.gauss(6.5, 0.15), 2)
        skenario = "NORMAL"
        if siklus % 10 == 0: suhu, skenario = None, "MISSING VALUE (NaN)"
        elif siklus % 15 == 0: suhu, skenario = 999.0, "HARD OUTLIER (999C)"
        elif siklus % 12 == 0: suhu, rh, ph, skenario = 39.5, 32.0, 4.2, "ANOMALI AI (-1)"
        payload = {"lokasi": "Zona_A", "node_id": "ESP32_Cabai_01", "suhu": suhu, "kelembaban": rh, "ph_tanah": ph}
        c.publish("kebun/Zona_A/telemetri", json.dumps(payload), qos=1)
        print(f"[#{siklus:03d} | {skenario:20s}] {payload}")
        time.sleep(2)
except KeyboardInterrupt:
    c.loop_stop(); c.disconnect()
