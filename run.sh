#!/bin/bash
set -e

echo "Iniciando entorno Serverless Local..."

# Iniciar LocalStack en background
echo "Iniciando LocalStack..."
localstack start -d &
LOCALSTACK_PID=$!

# Esperar a que LocalStack esté listo
echo "Esperando que LocalStack esté disponible..."
for i in {1..60}; do
    if curl -s http://localhost:4566/_localstack/health > /dev/null 2>&1; then
        echo "LocalStack está listo!"
        break
    fi
    if [ $i -eq 60 ]; then
        echo "Timeout esperando LocalStack"
        kill $LOCALSTACK_PID 2>/dev/null || true
        exit 1
    fi
    sleep 2
done

# Esperar un poco más para que los servicios estén totalmente listos
sleep 5

# Mostrar servicios disponibles
echo ""
echo "Servicios disponibles en LocalStack:"
curl -s http://localhost:4566/_localstack/health | python3 -m json.tool 2>/dev/null || echo "Verificando servicios..."
echo ""

# Crear infraestructura
echo "Creando infraestructura AWS..."
python3 crear_infraestructura.py

echo ""
echo "============================================"
echo "¡Todo listo!"
echo "============================================"
echo ""
echo "Instrucciones:"
echo "   1. LocalStack ya está corriendo"
echo "   2. La infraestructura fue creada"
echo "   3. Ejecuta las pruebas con:"
echo ""
echo "      python3 probar_api.py"
echo ""
echo "Para acceder a la UI de LocalStack:"
echo "   http://localhost:8080"
echo ""
echo "Para ver los logs de LocalStack:"
echo "   docker logs <container-id>"
echo ""
echo "Presiona Ctrl+C para detener..."

# Mantener el contenedor vivo
wait $LOCALSTACK_PID