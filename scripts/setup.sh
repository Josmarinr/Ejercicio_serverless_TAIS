#!/bin/bash
set -e

echo "Iniciando entorno..."

# Esperar a que LocalStack esté listo
echo "Esperando LocalStack..."
for i in {1..60}; do
    if curl -s http://localhost:4566/_localstack/health > /dev/null 2>&1; then
        echo "LocalStack listo!"
        break
    fi
    sleep 2
done

# Instalar dependencias
echo "Instalando dependencias..."
pip install --quiet boto3 requests awscli-local

# Crear infraestructura
echo "Creando infraestructura..."
cd /app
python3 crear_infraestructura.py

echo ""
echo "============================================"
echo "¡Todo listo! Ejecuta:"
echo "   python3 probar_api.py"
echo "============================================"