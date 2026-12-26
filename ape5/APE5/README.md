# APE 05 · Telemetría de flota con MQTT y RabbitMQ

[← Actividad](../README.md) · [Informe](../APE5_C_Marco.pdf) · [Guía por fases](Guia_Ejecucion_MQTT_RabbitMQ.md)

## Flujo

```text
emisor ── MQTT ──> Mosquitto ──> suscriptor ──> SQLite
                       │
                       └──> puente ── AMQP ──> RabbitMQ ──> procesador ──> SQLite
```

Los tópicos siguen `flota/<región>/<vehículo>/<sensor>`. El puente publica
alertas de temperatura superiores a 5 °C; el procesador las valida y registra.

## Requisitos y preparación

Se necesitan Python 3.10+, Docker y Docker Compose; los puertos 1883, 9001,
5672 y 15672 deben estar libres. Si ya existe un servicio en alguno, coordine su
uso o ajuste la configuración; no detenga procesos ajenos automáticamente.

Desde la raíz del repositorio:

```bash
cd ape5/APE5
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
docker compose up -d --wait --wait-timeout 90
docker compose ps
```

RabbitMQ Management está en <http://localhost:15672> con las credenciales de
prueba `flota` / `flota123` definidas en el Compose. Mosquitto permite acceso
anónimo: use esta configuración únicamente en un entorno de laboratorio.

Espere a que `docker compose ps` indique los dos brokers saludables antes de
iniciar Python. En un clon nuevo no existe `.venv`: los comandos anteriores la
crean e instalan todas las dependencias. No se necesita compilar los scripts.

## Ejecución

Desde `ape5/APE5`, abra una terminal por proceso y espere a que los tres
primeros estén conectados antes de publicar:

```bash
# Terminal 1: almacena las lecturas
.venv/bin/python -u suscriptor_telemetria.py
```

```bash
# Terminal 2: MQTT → RabbitMQ
.venv/bin/python -u adaptador_puente.py
```

```bash
# Terminal 3: consume y valida alertas
.venv/bin/python -u procesador_alertas.py
```

```bash
# Terminal 4: una ronda de tres vehículos y una alerta garantizada
.venv/bin/python -u emisor_vehiculo.py --iteraciones 1 --intervalo 2 --forzar-alerta
.venv/bin/python consultar_db.py --tabla alertas_procesadas --limite 5
.venv/bin/python verificar_sistema.py
```

Deberían observarse lecturas de GPS, temperatura y combustible, además de una
alerta procesada. La base predeterminada es `datos/flota.db` y conserva datos
entre ejecuciones; `FLOTA_DB` permite seleccionar otra ruta si se define en
**todos** los procesos. Las variables MQTT y RabbitMQ están en `config.py`.

Para terminar, use `Ctrl+C` en las tres terminales y `docker compose down` en la
carpeta del proyecto. No use `down -v` si desea conservar el volumen de RabbitMQ.

## Verificación realizada

En una copia temporal con puertos y contenedores aislados se ejecutó una ronda:
se registraron 3 lecturas de cada tipo y al menos una alerta local y una alerta
procesada. Los valores aleatorios y el número de alertas pueden variar.
