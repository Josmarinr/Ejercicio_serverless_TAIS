FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    localstack \
    boto3 \
    requests \
    awscli-local \
    pytest

COPY lambda_function.py /app/
COPY crear_infraestructura.py /app/
COPY probar_api.py /app/
COPY requirements.txt /app/
COPY run.sh /app/
COPY wait_for_localstack.sh /app/

RUN chmod +x /app/run.sh /app/wait_for_localstack.sh

ENV PYTHONUNBUFFERED=1
ENV SERVICES=lambda,s3,dynamodb,apigatewayv2
ENV DEBUG=1
ENV DOCKER_HOST=unix:///var/run/docker.sock
ENV LOCALSTACK_HOST=localhost

EXPOSE 4566 8080

CMD ["/app/run.sh"]