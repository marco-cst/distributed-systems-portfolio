# Guía de ejecución — MQTT + RabbitMQ + SQLite

## Paso 0. Preparar el entorno

Acceder al proyecto:

```bash
cd /home/marcou/Documents/SistemasDistribuidos/brockerMQTTdocker
```

Detener procesos anteriores, si existen:

```bash
kill $(cat logs/*.pid) 2>/dev/null || true
```

Levantar Docker:

```bash
docker compose up -d
docker compose ps
```

Verificar dependencias:

```bash
.venv/bin/python -c "import paho.mqtt, pika, jsonschema; print('Dependencias OK')"
```

Si no existe el entorno virtual:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Fase 1. Infraestructura Docker

Iniciar Mosquitto y RabbitMQ:

```bash
docker compose up -d
docker compose ps
```

Comprobar los servicios:

```bash
docker compose logs --tail=20 mosquitto
docker compose logs --tail=20 rabbitmq
```

Acceder a la consola de RabbitMQ en http://localhost:15672 con usuario `flota` y contraseña `flota123`.

## Fase 2. Esquemas JSON y tópicos MQTT

Revisar esquemas:

```bash
cat esquema_telemetria.json
cat esquema_alerta.json
```

Validar un mensaje de ejemplo:

```bash
.venv/bin/python -c "import json; from jsonschema import Draft202012Validator as V; V(json.load(open('esquema_telemetria.json'))).validate(json.load(open('capturas/fase2_esquema_ejemplo.json'))); print('Esquema de telemetria valido: OK')"
```

Revisar taxonomía de tópicos:

```bash
cat docs/taxonomia_topicos.md
```

## Fase 3. Emisor IoT y suscriptor SQLite

### Terminal 1 — Suscriptor

```bash
cd /home/marcou/Documents/SistemasDistribuidos/brockerMQTTdocker
.venv/bin/python -u suscriptor_telemetria.py
```

Mantener abierta esta terminal.

### Terminal 2 — Emisor

```bash
cd /home/marcou/Documents/SistemasDistribuidos/brockerMQTTdocker
.venv/bin/python -u emisor_vehiculo.py --iteraciones 1 --intervalo 2 --forzar-alerta
```

El emisor termina automáticamente.

Consultar SQLite desde la Terminal 2:

```bash
.venv/bin/python consultar_db.py --tabla temperatura --limite 5
.venv/bin/python consultar_db.py --tabla alertas --limite 5
```

## Fase 4. Puente MQTT → RabbitMQ

### Terminal 3 — Adaptador

```bash
cd /home/marcou/Documents/SistemasDistribuidos/brockerMQTTdocker
.venv/bin/python -u adaptador_puente.py
```

Mantener abierta esta terminal. Todavía no iniciar el procesador de la Fase 5 para comprobar que el mensaje queda pendiente.

### Terminal 2 — Generar telemetría

```bash
.venv/bin/python -u emisor_vehiculo.py --iteraciones 1 --intervalo 2 --forzar-alerta
```

En RabbitMQ Management (http://localhost:15672), revisar **Queues and Streams** → `flota.alertas.procesamiento` y comprobar los mensajes pendientes.

En **Exchanges** → `flota.alertas` → **Bindings**, comprobar que `alerta.#` apunta a `flota.alertas.procesamiento`.

## Fase 5. Procesamiento de alertas

### Terminal 4 — Procesador

```bash
cd /home/marcou/Documents/SistemasDistribuidos/brockerMQTTdocker
.venv/bin/python -u procesador_alertas.py
```

Mantener abierta esta terminal. El procesador consumirá las alertas pendientes.

### Terminal 2 — Generar otra alerta

```bash
.venv/bin/python -u emisor_vehiculo.py --iteraciones 1 --intervalo 2 --forzar-alerta
```

Consultar alertas procesadas:

```bash
.venv/bin/python consultar_db.py --tabla alertas_procesadas --limite 5
```

Comprobar en RabbitMQ que la cola `flota.alertas.procesamiento` tenga `Ready: 0` y `Consumers: 1`.

## Fase 6. Verificación y resiliencia

### Terminal 5 — Verificación general

```bash
cd /home/marcou/Documents/SistemasDistribuidos/brockerMQTTdocker
.venv/bin/python verificar_sistema.py
```

Resultado esperado: `Estado general: SISTEMA OPERATIVO`.

Inspeccionar contenedores y colas:

```bash
docker compose ps
docker exec rabbitmq_broker rabbitmqctl list_queues name messages consumers durable
```

### Prueba de resiliencia

Con el procesador de la Terminal 4 activo, publicar un mensaje inválido:

```bash
.venv/bin/python - <<'PY'
import pika
from config import EXCHANGE_ALERTAS, RABBITMQ_URL

conexion = pika.BlockingConnection(pika.URLParameters(RABBITMQ_URL))
canal = conexion.channel()
canal.basic_publish(
    exchange=EXCHANGE_ALERTAS,
    routing_key="alerta.quito.VH-999",
    body=b'{"schema_version":"1.0","alerta":"invalida"}',
    properties=pika.BasicProperties(content_type="application/json", delivery_mode=2),
)
conexion.close()
print("Mensaje inválido publicado")
PY
```

Esperar aproximadamente dos segundos y comprobar que el mensaje llegó a la cola de fallidas:

```bash
docker exec rabbitmq_broker rabbitmqctl list_queues name messages consumers durable
```

Limpiar la cola de fallidas:

```bash
docker exec rabbitmq_broker rabbitmqctl purge_queue flota.alertas.fallidas
```

## Finalizar la ejecución

En cada terminal que tenga un script Python activo, presionar **Ctrl+C**.

Detener contenedores:

```bash
docker compose down
```

Si quedaron procesos en segundo plano:

```bash
kill $(cat logs/*.pid) 2>/dev/null || true
```

> **Importante:** Mantener abiertos los servicios de las terminales 1, 3 y 4 hasta terminar la Fase 6.
