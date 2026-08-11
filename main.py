import io
import os
import time
import numpy as np
import polars as pl
import duckdb as dd
from datetime import datetime, timedelta
from dotenv import load_dotenv
from azure.storage.blob import BlobServiceClient

load_dotenv()

CONNECTION_STRING = os.getenv("AZURE_CONNECTION_STRING")
CONTAINER_NAME = "datos-telemetria"
BLOB_PATH = "flota_caex/telemetria_edge_alerta.parquet"

print("🚛 INICIANDO MÓDULO EDGE: SIMULACIÓN DE MONITORIZACIÓN CAEX-04...")

# 1. Simulación de 100 lecturas de sensores de motor en tiempo real
np.random.seed(101)
n_lecturas = 100
inicio = datetime.now()

timestamps = [inicio + timedelta(seconds=i*5) for i in range(n_lecturas)]
# Temperaturas normales operan entre 85°C y 92°C
temperaturas = np.random.uniform(85.0, 92.0, size=n_lecturas)

# Inyectar anomalía crítica de sobrecalentamiento en las lecturas 75 a 80
temperaturas[75:81] = [98.5, 102.1, 106.4, 108.9, 105.2, 99.8]

# Presión de aceite (normal: 40-50 PSI, caída durante anomalía)
presion_aceite = np.random.uniform(42.0, 48.0, size=n_lecturas)
presion_aceite[75:81] = [38.1, 32.0, 28.4, 25.1, 31.0, 39.5]

df_edge = pl.DataFrame({
    "timestamp": timestamps,
    "equipo_id": "CAEX-04",
    "temp_motor_c": temperaturas,
    "presion_aceite_psi": presion_aceite
})

# 2. Detección de Anomalías en el Edge (Regla de Seguridad)
TEMP_LIMITE_ALERTA = 100.0
PRESION_MINIMA_ALERTA = 30.0

df_anomalias = df_edge.filter(
    (pl.col("temp_motor_c") > TEMP_LIMITE_ALERTA) | 
    (pl.col("presion_aceite_psi") < PRESION_MINIMA_ALERTA)
)

print(f"\n🔍 REVISIÓN DE SEGURIDAD EN EL EQUIPO:")
if len(df_anomalias) > 0:
    print(f"⚠️ ¡ALERTA CRÍTICA DETECTADA! Se registraron {len(df_anomalias)} eventos fuera de rango en el motor.")
    print(df_anomalias)
else:
    print("✅ Operación normal. Sin anomalías térmicas ni de presión.")

# 3. Sincronización Edge-to-Cloud (Búfer local subido a Azure Storage)
print("\n📡 SINCRONIZANDO BÚFER LOCAL CON AZURE BLOB STORAGE...")
buffer = io.BytesIO()
df_edge.write_parquet(buffer)
buffer.seek(0)

try:
    blob_service_client = BlobServiceClient.from_connection_string(CONNECTION_STRING)
    blob_client = blob_service_client.get_blob_client(container=CONTAINER_NAME, blob=BLOB_PATH)
    blob_client.upload_blob(buffer, overwrite=True)
    print("☁️ ✅ Telemetría del CAEX-04 sincronizada exitosamente con el Data Lake de Azure.")
except Exception as e:
    print(f"❌ Error de conectividad al sincronizar con Azure: {e}")

# 4. Consulta Analítica OLAP instantánea con DuckDB
print("\n📊 RESUMEN OPERATIVO DEL EVENTO (DUCKDB SQL):")
query = """
SELECT 
    equipo_id,
    ROUND(AVG(temp_motor_c), 2) as temp_promedio,
    ROUND(MAX(temp_motor_c), 2) as temp_maxima,
    ROUND(MIN(presion_aceite_psi), 2) as presion_minima,
    COUNT(CASE WHEN temp_motor_c > 100.0 THEN 1 END) as lecturas_criticas
FROM df_edge
GROUP BY equipo_id;
"""
print(dd.sql(query).df())