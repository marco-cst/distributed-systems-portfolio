# Monitoreo de Flota Logística con MQTT, RabbitMQ y Spring Boot

> **Primera ejecución desde un clon:** siga la
> [guía completa y ordenada del APE 06](../README.md#compilación-y-ejecución).
> Incluye las rutas desde la raíz, compilación del JAR, cuatro terminales y cierre.

**Asignatura:** Sistemas Distribuidos – 6to ciclo, Carrera de Computación (FEIRNNR, UNL)
**Docente:** José O. Guamán Q.
**Prácticas:** Nro. 5 (Parte 1: capa IoT) y Nro. 6 (Parte 2: microservicios)

**Integrantes:**
- Marco Castillo
- Viviana Córdova
- Isauro Rivera
- Ariel Tandazo

## 1. Descripción

Sistema de mensajería distribuida para monitorear en tiempo real una flota de vehículos de reparto. Cada vehículo envía telemetría (GPS, temperatura de la carga y nivel de combustible) por **MQTT**. Los datos se almacenan, se detectan alertas por umbral y se reenvían a **RabbitMQ**, donde microservicios en **Spring Boot** los procesan y los exponen mediante una **API REST**.

## 2. Arquitectura

```
Simulador (3 vehículos x 3 sensores)
        │  MQTT (1883)
        ▼
Mosquitto ──► Suscriptor Python ──► SQLite (telemetria.db) + alertas
        │
        ▼  flota/#
Puente Python (MQTT → RabbitMQ)
        │  AMQP (5672)
        ▼
RabbitMQ: cola.gps.telemetria | cola.alertas.temperatura
          cola.combustible.nivel | cola.notificaciones
        │
        ▼
Spring Boot (fleet-monitor): consumidores + H2 + API REST (8080)
```

- **Topics MQTT:** `flota/{vehiculo_id}/{gps|temperatura|combustible}`
- **Umbrales de alerta:** temperatura > 4 °C y combustible < 20 %
- **Puente:** reenvía todo el GPS y solo las alertas de temperatura y combustible, con colas duraderas y mensajes persistentes.
- **Spring Boot:** el servicio de alertas reenvía cada alerta a `cola.notificaciones`.

## 3. Estructura del repositorio

```
├── README.md
├── parte1-iot/
│   ├── docker-compose.yml          # Mosquitto + RabbitMQ
│   ├── mosquitto/config/mosquitto.conf
│   ├── simulador_sensores.py
│   ├── suscriptor_sqlite.py
│   ├── mqtt_rabbitmq_bridge.py
│   ├── prueba_alertas.py
│   ├── verificar_resultados.py
│   └── requirements.txt
├── parte2-springboot/
│   └── fleet-monitor/              # Proyecto Maven (Spring Boot 3.5, Java 17)
```

Las evidencias disponibles de la práctica se encuentran en el
[informe PDF](../APE6_C_Marco.pdf).

## 4. Requisitos

- Docker y Docker Compose
- Python 3.10 o superior (paho-mqtt y pika)
- Java JDK 17 y Maven 3.9 o superior

## 5. Ejecución

**Importante:** los puertos predeterminados 1883, 9001, 5672 y 15672 deben
estar libres para levantar los servicios con la configuración original.

Si hay servicios existentes, también puede usar otros puertos sin detenerlos.
Defina en **todas** las terminales de la Parte 1 las mismas variables, antes de
arrancar Compose o los scripts:

```bash
export MQTT_PUERTO=18883 MQTT_WS_PUERTO=19001
export RABBITMQ_PORT=15678 RABBITMQ_MGMT_PORT=15682
```

Con esos valores, inicie Spring Boot indicando el puerto AMQP alternativo:
`mvn spring-boot:run -Dspring-boot.run.arguments=--spring.rabbitmq.port=15678`.
Si utiliza el JAR de la guía principal, el equivalente en la carpeta del backend
es `java -jar target/fleet-monitor-0.0.1-SNAPSHOT.jar --spring.rabbitmq.port=15678`.
Los ejemplos de abajo usan los puertos predeterminados. Los datos SQLite pueden
guardarse en otra ruta con `FLOTA_DB` en el suscriptor.

### Parte 1: capa IoT

Este bloque parte de la raíz del **portafolio**, no de la carpeta del README:

```bash
cd ape6/ape6/parte1-iot
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
docker compose up -d --wait --wait-timeout 90  # espera a Mosquitto y RabbitMQ
```

Luego, cada uno en su terminal y en este orden:

```bash
.venv/bin/python suscriptor_sqlite.py               # guarda en SQLite y muestra alertas
.venv/bin/python mqtt_rabbitmq_bridge.py            # puente MQTT -> RabbitMQ
.venv/bin/python simulador_sensores.py --rondas 2   # publica la telemetría
.venv/bin/python verificar_resultados.py            # al terminar: conteo y alertas
```

Cada comando anterior parte de `parte1-iot/`, en una terminal independiente.
Para forzar alertas: `.venv/bin/python prueba_alertas.py`.

### Parte 2: microservicios Spring Boot

Desde otra terminal nueva en la raíz del portafolio; arranque la API antes de
publicar telemetría. No use esta ruta relativa desde `parte1-iot/`:

```bash
cd ape6/ape6/parte2-springboot/fleet-monitor
mvn clean package
java -jar target/fleet-monitor-0.0.1-SNAPSHOT.jar
```

### API REST (puerto 8080)

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/api/fleet/status` | Resumen: vehículos, registros GPS y alertas |
| GET | `/api/fleet/vehicle/{id}/telemetria` | Últimos 20 registros GPS del vehículo |
| GET | `/api/fleet/alerts` | Últimas 20 alertas |

```bash
curl http://localhost:8080/api/fleet/status
curl http://localhost:8080/api/fleet/vehicle/VH-001/telemetria
curl http://localhost:8080/api/fleet/alerts
```

## 6. Credenciales y puertos

| Servicio | Puerto | Acceso |
|---|---|---|
| Mosquitto (MQTT) | 1883 | anónimo (solo laboratorio local) |
| Mosquitto (WebSocket) | 9001 | anónimo |
| RabbitMQ (AMQP) | 5672 | usuario `flota` / contraseña `flota123` |
| RabbitMQ (panel web) | 15672 | `http://localhost:15672` (`flota` / `flota123`) |
| Spring Boot | 8080 | API REST |
| Consola H2 | 8080 | `/h2-console`, JDBC `jdbc:h2:mem:fleetdb`, usuario `sa` |

Se usó el usuario `flota` en lugar de `guest` o `admin` para evitar conflictos con otros proyectos que usan RabbitMQ en el mismo equipo. Estas credenciales son solo para el laboratorio local.

## 7. Decisiones técnicas

- **Content-type:** el puente en Python publica sin content-type. Por eso los consumidores de Spring reciben el `Message` completo y leen el cuerpo como UTF-8.
- **Nombres de campos:** el simulador usa `vehicle_id` (snake_case), así que el modelo Java lo mapea con `@JsonProperty`.
- **Persistencia:** la Parte 1 guarda en SQLite y la Parte 2 en H2 en memoria, que se pierde al reiniciar Spring.
- **Exchange:** `exchange.fleet` y sus bindings están declarados, pero el puente publica por el exchange por defecto con la routing key igual al nombre de la cola, así que los consumidores leen directamente de las colas.
- **Manejo de errores:** los consumidores capturan las excepciones para que un mensaje malformado no se reencole indefinidamente.

## 8. Problemas encontrados y solución

| Problema | Causa | Solución |
|---|---|---|
| `address already in use` en 1883 | Otro servicio ocupa el puerto | Identificar el proceso y acordar si se detiene o se configura otro puerto |
| `ACCESS_REFUSED` (403) en RabbitMQ | Puerto 5672 ocupado por otra instancia o usuario `guest` rechazado | Detener la otra instancia y definir el usuario `flota` en el compose |
| Puertos ocupados sin contenedores de esta práctica | Otro servicio o proceso | Investigar qué lo usa; no finalizar procesos ajenos de forma indiscriminada |

## 10. Bibliografía

- J. Guamán, _Guía de Actividades Práctico-Experimentales Nro. 005 y 006_, Universidad Nacional de Loja, 2026.
