import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

print("--- Melatih Model Isolation Forest untuk Pipeline Smart Agriculture ---")
np.random.seed(42)

suhu_hist = np.random.normal(28.0, 2.0, 1000)
kelembaban_hist = 100.0 - (1.15 * suhu_hist) + np.random.normal(0.0, 2.5, 1000)
ph_hist = np.random.normal(6.5, 0.3, 1000)

df_train = pd.DataFrame({
    'suhu': suhu_hist,
    'kelembaban': kelembaban_hist,
    'ph_tanah': ph_hist
})

model_iso = IsolationForest(n_estimators=100, contamination=0.02, random_state=42)
model_iso.fit(df_train[['suhu', 'kelembaban', 'ph_tanah']])

joblib.dump(model_iso, 'model_isolation_iot.pkl')
print("[SUKSES] Model tersimpan sebagai 'model_isolation_iot.pkl'!")
