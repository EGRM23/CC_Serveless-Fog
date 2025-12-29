import time
import random
import json
import requests
from datetime import datetime
import uuid

# ----------------------------
# Configuración del nodo Fog
# ----------------------------
API_GATEWAY_URL = "https://2n97kcqu66.execute-api.us-east-1.amazonaws.com/prod/alerts"
CPU_THRESHOLD = 70
MEM_THRESHOLD = 80
NODE_ID = "fog-node-1"
INTERVAL = 5  # segundos entre cada lectura

# ----------------------------
# Generación de datos simulados
# ----------------------------
def generate_sensor_data():
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "node_id": NODE_ID,
        "cpu_usage": random.randint(10, 100),
        "memory_usage": random.randint(10, 100)
    }

# ----------------------------
# Evaluación de reglas Fog
# ----------------------------
def process_data(data):
    alert = data["cpu_usage"] >= CPU_THRESHOLD or data["memory_usage"] >= MEM_THRESHOLD
    return {
        "alert": alert,
        "data": data
    }

# ----------------------------
# Envío de eventos al Cloud
# ----------------------------
def send_to_cloud(payload):
    try:
        response = requests.post(API_GATEWAY_URL, json=payload, timeout=5)
        print("[FOG] Payload enviado:", payload)
        print("[FOG] Status code:", response.status_code, "Response:", response.text)
        if response.status_code == 200:
            print("[FOG] Evento enviado correctamente")
        else:
            print("[WARN] Cloud returned status:", response.status_code)
    except Exception as e:
        print("[WARN] Cloud not reachable:", e)

# ----------------------------
# Loop principal
# ----------------------------
if __name__ == "__main__":
    while True:
        data = generate_sensor_data()
        result = process_data(data)
        print("[FOG]", result, flush=True)

        if result["alert"]:
            # Generar un ID único para cada alerta
            payload = {
                "alert_id": str(uuid.uuid4()),
                **result["data"],
                "severity": "CRITICAL"
            }
            print("[FOG] Enviando a URL:", API_GATEWAY_URL)
            send_to_cloud(payload)

        time.sleep(INTERVAL)
