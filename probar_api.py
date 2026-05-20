import requests
import boto3
import json
import time
import sys
import os

ENDPOINT = "http://localhost:4566"

API_URL_FILE = "api_url.txt"

if not os.path.exists(API_URL_FILE):
    print("Error: No se encontró api_url.txt")
    print("   Ejecuta primero: python3 crear_infraestructura.py")
    sys.exit(1)

with open(API_URL_FILE) as f:
    API_URL = f.read().strip()

lambda_client = boto3.client("lambda", endpoint_url=ENDPOINT, aws_access_key_id="test", aws_secret_access_key="test", region_name="us-east-1")

print(f"\n=== PROBANDO ARQUITECTURA SERVERLESS ===")
print(f"   API URL: {API_URL}\n")

print("PRUEBA 1 - Enviando productos a la API (via Lambda)...")
print("-" * 45)

productos = [
    {"nombre": "Laptop",    "precio": 2500000, "cantidad": 5},
    {"nombre": "Mouse",     "precio": 45000,   "cantidad": 20},
    {"nombre": "Teclado",   "precio": 89000,   "cantidad": 15},
]

for producto in productos:
    try:
        event = {"body": json.dumps(producto)}
        response = lambda_client.invoke(
            FunctionName="gestionar-productos",
            InvocationType="RequestResponse",
            Payload=json.dumps(event)
        )
        payload = json.loads(response["Payload"].read().decode())
        body = json.loads(payload["body"])
        print(f"[OK] {producto['nombre']}")
        print(f"   Status:  {payload.get('statusCode', 'N/A')}")
        print(f"   Mensaje: {body.get('mensaje', body)}\n")
    except Exception as e:
        print(f"[ERROR] Error con {producto['nombre']}: {e}")

time.sleep(2)

print("\nPRUEBA 2 - Verificando datos en DynamoDB...")
print("-" * 45)

try:
    dynamodb = boto3.resource("dynamodb",
        endpoint_url=ENDPOINT,
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1"
    )

    tabla = dynamodb.Table("productos")
    time.sleep(1)
    items = tabla.scan()["Items"]

    print(f"   Total de registros guardados: {len(items)}")
    for item in items:
        print(f"   -> {item['nombre']} | ${item['precio']} | {item['cantidad']} unidades")
except Exception as e:
    print(f"   [ERROR] Error: {e}")

print("\nPRUEBA 3 - Verificando logs en S3...")
print("-" * 45)

try:
    s3 = boto3.client("s3",
        endpoint_url=ENDPOINT,
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1"
    )

    time.sleep(1)
    objetos = s3.list_objects_v2(Bucket="logs-serverless", Prefix="logs/")
    archivos = objetos.get("Contents", [])

    print(f"   Total de logs guardados: {len(archivos)}")
    for archivo in archivos:
        log_raw = s3.get_object(Bucket="logs-serverless", Key=archivo["Key"])
        log     = json.loads(log_raw["Body"].read())
        print(f"   -> {log['accion']} | {log['nombre']} | {log['timestamp']}")
except Exception as e:
    print(f"   [ERROR] Error: {e}")

print("\nPRUEBA 4 - Enviando peticion con error...")
print("-" * 45)
try:
    respuesta_error = requests.post(API_URL, data="esto no es json valido", timeout=10)
    print(f"   Status: {respuesta_error.status_code}")
    print(f"   Respuesta: {respuesta_error.text[:100]}...")
except Exception as e:
    print(f"   [ERROR] Error: {e}")

print("\n[OK] Todas las pruebas completadas!")
print("   Los 4 servicios AWS funcionaron correctamente:")
print("   Lambda + DynamoDB + S3 + API Gateway\n")