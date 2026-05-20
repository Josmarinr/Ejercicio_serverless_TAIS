import boto3
import json
import zipfile
import os
import time

import os

ENDPOINT   = os.environ.get("LOCALSTACK_ENDPOINT", "http://localhost:4566")
REGION     = "us-east-1"
ACCOUNT_ID = "000000000000"

s3        = boto3.client("s3",       endpoint_url=ENDPOINT, aws_access_key_id="test", aws_secret_access_key="test", region_name=REGION)
dynamodb  = boto3.client("dynamodb", endpoint_url=ENDPOINT, aws_access_key_id="test", aws_secret_access_key="test", region_name=REGION)
lambda_   = boto3.client("lambda",   endpoint_url=ENDPOINT, aws_access_key_id="test", aws_secret_access_key="test", region_name=REGION)
apigw     = boto3.client("apigateway", endpoint_url=ENDPOINT, aws_access_key_id="test", aws_secret_access_key="test", region_name=REGION)
lambda_client = boto3.client("lambda", endpoint_url=ENDPOINT, aws_access_key_id="test", aws_secret_access_key="test", region_name=REGION)

print("\n=== Creando infraestructura en LocalStack ===\n")

print("[1/5] Creando bucket S3 'logs-serverless'...")
try:
    s3.create_bucket(Bucket="logs-serverless")
    print("   [OK] Bucket creado")
except Exception as e:
    print(f"   [WARN] Bucket ya existe o error: {e}")

print("[2/5] Creando tabla DynamoDB 'productos'...")
try:
    dynamodb.create_table(
        TableName="productos",
        KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST"
    )
    print("   [OK] Tabla creada")
except Exception as e:
    print(f"   [WARN] La tabla ya existe o error: {e}")

time.sleep(2)

print("[3/5] Desplegando función Lambda...")

with zipfile.ZipFile("lambda.zip", "w") as z:
    z.write("lambda_function.py")

with open("lambda.zip", "rb") as f:
    codigo_zip = f.read()

try:
    lambda_.create_function(
        FunctionName="gestionar-productos",
        Runtime="python3.11",
        Role=f"arn:aws:iam::{ACCOUNT_ID}:role/lambda-role",
        Handler="lambda_function.lambda_handler",
        Code={"ZipFile": codigo_zip},
        Timeout=30,
        MemorySize=128,
        Environment={"Variables": {"STAGE": "local"}}
    )
    print("   [OK] Lambda desplegada")
except Exception as e:
    print(f"   [WARN] Lambda ya existe o error: {e}")

print("[4/5] Configurando permisos para API Gateway...")

try:
    lambda_client.add_permission(
        FunctionName="gestionar-productos",
        StatementId="api-gateway-invoke",
        Action="lambda:InvokeFunction",
        Principal="apigateway.amazonaws.com",
        SourceArn=f"arn:aws:execute-api:{REGION}:{ACCOUNT_ID}:*"
    )
    print("   [OK] Permisos configurados")
except Exception as e:
    print(f"   [WARN] Permiso ya existe o error: {e}")

print("[5/5] Creando API Gateway REST...")

try:
    apis = apigw.get_rest_apis()
    for api in apis.get('items', []):
        if api.get('name') == 'productos-api':
            print(f"   [INFO] Eliminando API anterior: {api['id']}")
            apigw.delete_rest_api(restApiId=api['id'])
            break

    api = apigw.create_rest_api(
        name="productos-api",
        description="API para gestionar productos",
        endpointConfiguration={'types': ['REGIONAL']}
    )
    api_id = api['id']
    print("   [OK] API Gateway creado")

    resources = apigw.get_resources(restApiId=api_id)
    root_id = None
    for res in resources.get('items', []):
        if res.get('path') == '/':
            root_id = res['id']
            break

    if not root_id:
        root_id = api.get('rootResourceId', 'root')

    resource_id = apigw.create_resource(
        restApiId=api_id,
        parentId=root_id,
        pathPart='productos'
    )['id']
    print("   [OK] Recurso /productos creado")

    apigw.put_method(
        restApiId=api_id,
        resourceId=resource_id,
        httpMethod='POST',
        authorizationType='NONE'
    )

    apigw.put_integration(
        restApiId=api_id,
        resourceId=resource_id,
        httpMethod='POST',
        type='AWS',
        uri=f'arn:aws:apigateway:{REGION}:lambda:path/2015-03-31/functions/arn:aws:lambda:{REGION}:{ACCOUNT_ID}:function:gestionar-productos/invocations',
        integrationHttpMethod='POST'
    )

    apigw.create_deployment(
        restApiId=api_id,
        stageName='default'
    )
    print("   [OK] Metodo y integracion configurados")

except Exception as e:
    print(f"   [ERROR] Error creando API: {e}")
    import traceback
    traceback.print_exc()
    api_id = "unknown"

api_url = f"http://localhost:4566/_aws/execute-api/{api_id}/default"

print(f"\n{'='*60}")
print(f"Infraestructura lista!")
print(f"{'='*60}")
print(f"   S3 Bucket:    logs-serverless")
print(f"   DynamoDB:     productos")
print(f"   Lambda:       gestionar-productos")
print(f"   API URL:      {api_url}")
print(f"{'='*60}\n")

with open("api_url.txt", "w") as f:
    f.write(api_url)

print("[INFO] URL guardada en api_url.txt")

if os.path.exists("lambda.zip"):
    os.remove("lambda.zip")