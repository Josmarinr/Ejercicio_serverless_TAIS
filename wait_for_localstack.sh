#!/bin/bash
echo "⏳ Esperando que LocalStack esté disponible..."

for i in {1..30}; do
    if curl -s http://localhost:4566/_localstack/health > /dev/null 2>&1; then
        echo "LocalStack está listo!"
        exit 0
    fi
    sleep 2
done

echo "LocalStack no respondió a tiempo"
exit 1