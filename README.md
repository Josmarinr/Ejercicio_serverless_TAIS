# Ejercicio AWS Serverless con LocalStack

**Curso**: Tendencias Avanzadas de Ingenieria de Software (TAIS)
**Duracion estimada**: 45-60 minutos
**Requisitos**: Docker Desktop instalado y corriendo

---

## Tareas que DEBES hacer (antes de ejecutar)

### 1. Modificar lambda_function.py

Cambia la entidad a gestionar (estudiantes, pedidos, inventario, etc.) y los campos correspondientes.

### 2. Modificar crear_infraestructura.py

Cambia el nombre de la tabla DynamoDB y el bucket S3.

### 3. Modificar probar_api.py

Cambia los datos de prueba para tu nueva entidad.

---

## Instrucciones para ejecutar

### Paso 1: Ejecutar el entorno

Desde la carpeta `ejercicio-serverless`:

```bash
docker-compose up -d
```

### Paso 2: Ejecutar las pruebas

Despues de ~30 segundos:

```bash
docker exec -w /workspace ejercicio-aws bash scripts/iniciar.sh
```

---

## Que hace este ejercicio?

1. **Levanta LocalStack** con servicios: Lambda, S3, DynamoDB, API Gateway
2. **Crea la infraestructura** automaticamente
3. **Ejecuta las pruebas** para verificar que todo funciona

---

## Verificacion

- Tu entidad guardada en DynamoDB (minimo 3 registros)
- Tus logs guardados en S3 (minimo 3 archivos)

---

## Comandos utiles

```bash
# Verificar que LocalStack responde
curl http://localhost:4566/_localstack/health

# Entrar al contenedor
docker exec -it ejercicio-aws bash

# Ver archivos del proyecto
docker exec ejercicio-aws ls -la /workspace

# Ver logs
docker logs ejercicio-aws

# Detener
docker-compose down
```

---

## Entregables

1. Archivos modificados (lambda_function.py, crear_infraestructura.py, probar_api.py)
2. Evidencia (capturas de DynamoDB y S3)
3. Informe (contestar 5 preguntas sobre serverless)

---

Estructura del proyecto:
- docker-compose.yml
- lambda_function.py
- crear_infraestructura.py
- probar_api.py
- scripts/iniciar.sh
- README.md
