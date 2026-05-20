#!/bin/bash
set -e

echo "=== Iniciando entorno Serverless ==="

# Esperar a que LocalStack este listo
echo "Esperando LocalStack..."
for i in {1..60}; do
    if curl -s http://localhost:4566/_localstack/health > /dev/null 2>&1; then
        echo "[OK] LocalStack listo!"
        break
    fi
    sleep 2
done

echo ""
echo "Creando infraestructura..."
cd /workspace
python3 crear_infraestructura.py

# Esperar a que Lambda este activa
echo ""
echo "Esperando que Lambda este activa..."
for i in {1..30}; do
    STATE=$(docker exec ejercicio-aws python3 -c "
import boto3
lambda_client = boto3.client('lambda', endpoint_url='http://localhost:4566', aws_access_key_id='test', aws_secret_access_key='test', region_name='us-east-1')
r = lambda_client.get_function(FunctionName='gestionar-productos')
print(r['Configuration']['State'])
" 2>/dev/null || echo "Pending")

    if [ "$STATE" = "Active" ]; then
        echo "[OK] Lambda activa!"
        break
    fi
    echo "   Estado: $STATE (esperando...)"
    sleep 2
done

echo ""
echo "Ejecutando pruebas..."
python3 probar_api.py

echo ""
echo "============================================"
echo "Ejercicio completado exitosamente!"
echo "============================================"