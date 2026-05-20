import json
import boto3
import datetime
import uuid

import os

ENDPOINT = os.environ.get("LOCALSTACK_ENDPOINT", "http://host.docker.internal:4566")

s3 = boto3.client("s3", endpoint_url=ENDPOINT,
                  aws_access_key_id="test",
                  aws_secret_access_key="test",
                  region_name="us-east-1")

dynamodb = boto3.resource("dynamodb", endpoint_url=ENDPOINT,
                          aws_access_key_id="test",
                          aws_secret_access_key="test",
                          region_name="us-east-1")

BUCKET_NAME = "logs-serverless"
TABLE_NAME  = "productos"


def lambda_handler(event, context):
    try:
        body = json.loads(event.get("body", "{}"))
        nombre   = body.get("nombre", "Sin nombre")
        precio   = body.get("precio", 0)
        cantidad = body.get("cantidad", 0)

        timestamp = datetime.datetime.utcnow().isoformat()
        request_id = getattr(context, 'aws_request_id', str(uuid.uuid4()))

        tabla = dynamodb.Table(TABLE_NAME)
        tabla.put_item(Item={
            "id":        f"{nombre}-{timestamp}",
            "nombre":    nombre,
            "precio":    str(precio),
            "cantidad":  str(cantidad),
            "timestamp": timestamp
        })

        log = {
            "accion":      "producto_creado",
            "nombre":      nombre,
            "precio":      precio,
            "cantidad":    cantidad,
            "timestamp":   timestamp,
            "invocation_id": request_id,
            "request_body": body
        }
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=f"logs/{timestamp}.json",
            Body=json.dumps(log)
        )

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "mensaje":   f"Producto '{nombre}' guardado exitosamente",
                "timestamp": timestamp,
                "request_id": request_id,
                "datos": {
                    "nombre":   nombre,
                    "precio":   precio,
                    "cantidad": cantidad
                }
            })
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }


if __name__ == "__main__":
    test_event = {
        "body": json.dumps({
            "nombre": "Laptop",
            "precio": 1000,
            "cantidad": 5
        })
    }
    test_context = type('Context', (), {'aws_request_id': 'test-123'})()
    print(json.dumps(lambda_handler(test_event, test_context), indent=2))