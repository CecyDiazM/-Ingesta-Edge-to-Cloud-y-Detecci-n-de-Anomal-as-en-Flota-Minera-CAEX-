# 🚛 Ingesta Edge-to-Cloud y Detección de Anomalías en Flota Minera (CAEX)

Este proyecto simula un entorno de procesamiento en el borde (**Edge Computing**) para camiones de extracción minera (CAEX). Evalúa reglas de seguridad en tiempo real para detectar anomalías críticas de temperatura y presión en el motor, resguardando la telemetría en un búfer local para su posterior sincronización con **Azure Blob Storage** mediante **Polars** y **DuckDB**.

---

## 🛠️ Arquitectura de la Solución

1. **Edge Processing & Alerting:** Evaluación continua de parámetros críticos en la maquinaria (alerta por sobrecalentamiento $>100^\circ\text{C}$ y caída de presión de aceite $<30\text{ PSI}$).
2. **Edge-to-Cloud Sync:** Exportación eficiente en formato comprimido `.parquet` y carga resiliente a Azure Data Lake / Blob Storage.
3. **Análisis OLAP In-Memory:** Generación instantánea de resúmenes consolidados de eventos utilizando **DuckDB SQL**.

---

## 🚀 Cómo ejecutar localmente

1. Clonar el repositorio:
   ```bash
   git clone [https://github.com/tu-usuario/proyecto3-edge-telemetry-anomalies.git](https://github.com/tu-usuario/proyecto3-edge-telemetry-anomalies.git)
   cd proyecto3-edge-telemetry-anomalies
   ```

2. Crear y activar el entorno virtual:
   ```bash
   python -m venv venv
   # En Windows:
   .\venv\Scripts\Activate
   # En Linux/Mac:
   source venv/bin/activate
   ```

3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

4. Configurar las variables de entorno en un archivo `.env`:
   ```env
   AZURE_CONNECTION_STRING=tu_cadena_de_conexion
   ```

5. Ejecutar el script principal:
   ```bash
   python main.py
   ```