# Monitoreo de flota logística con MQTT, SQLite y RabbitMQ

Implementación de la práctica de Sistemas Distribuidos: capa IoT con Mosquitto,
suscriptor con almacenamiento SQLite, puente MQTT → AMQP y procesador de
alertas de cadena de frío.

## Arquitectura

```
┌─────────────────────┐        MQTT QoS 1        ┌──────────────────────┐
│ emisor_vehiculo.py  │ ───────────────────────> │ Mosquitto (Docker)   │
│ VH-001/002/003      │  flota/<region>/<vh>/... │ :1883 / :9001        │
└─────────────────────┘                          └──────────┬───────────┘
                                                            │
                        ┌───────────────────────────────────┴──────────────────┐
                        │                                                      │
              ┌─────────▼──────────┐                              ┌────────────▼──────────┐
              │ suscriptor_        │                              │ adaptador_puente.py   │
              │ telemetria.py      │                              │ filtra temp > 5 °C    │
              │ SQLite + alertas   │                              └────────────┬──────────┘
              └────────────────────┘                                           │ AMQP
                                                                               ▼
                                                                    ┌─────────────────────┐
                                                                    │ RabbitMQ (Docker)   │
                                                                    │ flota.alertas       │
                                                                    │ :5672 / :15672      │
                                                                    └──────────┬──────────┘
                                                                               │
                                                                    ┌──────────▼──────────┐
                                                                    │ procesador_alertas  │
                                                                    │ SQLite + DLQ        │
                                                                    └─────────────────────┘
```

## Estructura del proyecto

| Archivo | Fase | Función |
|---|---|---|
| `docker-compose.yml` | 1 | Mosquitto + RabbitMQ con consola de administración. |
| `mosquitto/config/mosquitto.conf` | 1 | Persistencia, MQTT y WebSockets. |
| `esquema_telemetria.json` | 2 | Contrato JSON de telemetría. |
| `esquema_alerta.json` | 2 | Contrato JSON de alertas. |
| `docs/taxonomia_topicos.md` | 2 | Jerarquía de tópicos y topología RabbitMQ. |
| `config.py` | 2 | Constantes compartidas, regiones y tópicos. |
| `emisor_vehiculo.py` | 3 | Simulador de sensores con QoS 1. |
| `simulador_sensores.py` | 3 | Alias compatible del emisor. |
| `suscriptor_telemetria.py` | 3 | Suscriptor con SQLite y detección local. |
| `adaptador_puente.py` | 4 | Puente MQTT → RabbitMQ. |
| `procesador_alertas.py` | 5 | Consumidor de alertas y regla de negocio. |
| `rabbit_topology.py` | 4-5 | Declaración de exchanges, colas y DLQ. |
| `db.py` | 3-5 | Esquema y acceso a SQLite. |
| `verificar_sistema.py` | 6 | Health check de Docker, MQTT, RabbitMQ y SQLite. |
| `consultar_db.py` | 3-5 | Consulta rápida de las tablas SQLite. |
| `capturas/` | 1-6 | Evidencias generadas durante la ejecución. |
| `logs/` | 3-5 | Salida y PIDs de los servicios en segundo plano. |

## Requisitos

- Docker y Docker Compose.
- Python 3.10+.
- Puertos libres: `1883`, `9001`, `5672`, `15672`.

## Preparación

```bash
cd /home/marcou/Documents/SistemasDistribuidos/brockerMQTTdocker

# Si hay un Mosquitto local ocupando el 1883:
sudo systemctl stop mosquitto

# Entorno Python
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Infraestructura
docker compose up -d
docker compose ps
```

RabbitMQ Management: <http://localhost:15672>  
Usuario: `flota` · Contraseña: `flota123`

## Fase 1: infraestructura

```bash
docker compose up -d
docker compose ps
docker compose logs --tail=30
```

Evidencia: `capturas/contenedores_activos.txt`.

## Fase 2: contrato de datos y tópicos

- Esquema: `esquema_telemetria.json` y `esquema_alerta.json`.
- Taxonomía: `flota/<region>/<vehicle_id>/<sensor>`.
- Regiones: `guayaquil`, `quito`, `cuenca`.
- Vehículos: `VH-001`, `VH-002`, `VH-003`.

Ejemplo:

```bash
mosquitto_sub -h localhost -p 1883 -t 'flota/#' -v
```

Documentación completa: `docs/taxonomia_topicos.md`.

## Fase 3: emisión y almacenamiento

Terminal A — suscriptor con SQLite:

```bash
.venv/bin/python -u suscriptor_telemetria.py
```

Terminal B — emisor:

```bash
# Prueba controlada: 2 rondas, 2 s entre vehículos, fuerza una alerta
.venv/bin/python -u emisor_vehiculo.py --iteraciones 2 --intervalo 2 --forzar-alerta

# Ejecución continua (5 s entre vehículos por defecto)
.venv/bin/python -u emisor_vehiculo.py
```

La base de datos se crea en `datos/flota.db` con las tablas `gps`,
`temperatura`, `combustible`, `alertas` y `alertas_procesadas`.

## Fase 4: puente MQTT → AMQP

Terminal C:

```bash
.venv/bin/python -u adaptador_puente.py
```

El puente se suscribe a `flota/+/+/temperatura`, valida el contrato y publica
en el exchange `flota.alertas` solo las lecturas mayores a `5.0 °C`.

## Fase 5: procesamiento de alertas

Terminal D:

```bash
.venv/bin/python -u procesador_alertas.py
```

Consume `flota.alertas.procesamiento`, revalida la regla, guarda en
`alertas_procesadas` y envía mensajes inválidos a `flota.alertas.fallidas`.

## Fase 6: verificación

```bash
.venv/bin/python verificar_sistema.py
.venv/bin/python verificar_sistema.py --json
```

También se pueden inspeccionar las colas desde la consola web o con:

```bash
docker exec rabbitmq_broker rabbitmqctl list_queues name messages consumers
```

## Prueba integral

Con los cuatro procesos anteriores activos, ejecutar:

```bash
.venv/bin/python -u emisor_vehiculo.py --iteraciones 2 --intervalo 2 --forzar-alerta
.venv/bin/python verificar_sistema.py
```

Consultas rápidas a SQLite con el script incluido:

```bash
.venv/bin/python consultar_db.py
.venv/bin/python consultar_db.py --tabla temperatura --limite 3
.venv/bin/python consultar_db.py --tabla alertas
.venv/bin/python consultar_db.py --tabla alertas_procesadas
```

También se puede usar el módulo `sqlite3` de Python 3.12+:

```bash
.venv/bin/python -m sqlite3 datos/flota.db \
  "SELECT * FROM temperatura ORDER BY id DESC LIMIT 5;"
```

Si está instalado el cliente `sqlite3`, también sirve:

```bash
sqlite3 datos/flota.db "SELECT * FROM temperatura ORDER BY id DESC LIMIT 5;"
```

## Detener todo

```bash
# Ctrl+C en cada proceso Python y luego:
docker compose down
```

## Notas

- El broker Mosquitto usa `allow_anonymous true` para simplificar la práctica.
- La configuración se monta en solo lectura para evitar que el contenedor
  cambie los permisos del archivo en el host.
- RabbitMQ usa un volumen nombrado (`rabbitmq_data`) para conservar colas y
  mensajes entre reinicios.
- Si el puerto `1883` está ocupado, detener el servicio local de Mosquitto o
  cambiar el mapeo en `docker-compose.yml`.
