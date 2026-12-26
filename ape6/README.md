# APE 06 · Microservicios de monitoreo de flota

[← Volver al portafolio](../README.md) · [Informe PDF](APE6_C_Marco.pdf) · [Proyecto y ejecución](ape6/README.md)

Segunda parte del trabajo colaborativo de mensajería: los consumidores Spring
Boot procesan mensajes de RabbitMQ y exponen una API REST. El proyecto incluye
una capa IoT propia para producir los mensajes; no es necesario asumir que usa
la misma configuración que el APE 05.

## Compilación y ejecución

### 1. Requisitos y preparación

Use Linux/WSL2 con Python 3.10+ (`venv` y pip), JDK 17 o superior, Maven 3.9+,
Docker y Compose v2.20+. Compruebe los puertos 1883, 9001, 5672, 15672 y 8080;
no ejecute a la vez el APE 05, que usa los mismos puertos de los brokers.
Los comandos de cada terminal parten de la **raíz del portafolio**.
Realice la preparación en una terminal aparte y abra las terminales 1 a 4
nuevamente en la raíz; no encadene sus `cd` desde la carpeta del paso anterior.

```bash
cd ape6/ape6/parte1-iot
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
docker compose up -d --wait --wait-timeout 90
docker compose ps
```

Espere a que Mosquitto y RabbitMQ estén saludables. No es necesario instalar
Spring Boot, RabbitMQ o Mosquitto directamente en el sistema.

### 2. Compilar y arrancar la API (terminal 1)

```bash
cd ape6/ape6/parte2-springboot/fleet-monitor
mvn clean package
java -jar target/fleet-monitor-0.0.1-SNAPSHOT.jar
```

Espere el mensaje de inicio de Spring Boot. La API se publica en el puerto
8080; sus consumidores deben poder conectarse a RabbitMQ antes de publicar.

### 3. Arrancar los dos consumidores Python

```bash
# Terminal 2: almacenamiento SQLite
cd ape6/ape6/parte1-iot
.venv/bin/python -u suscriptor_sqlite.py
```

```bash
# Terminal 3: puente MQTT → RabbitMQ
cd ape6/ape6/parte1-iot
.venv/bin/python -u mqtt_rabbitmq_bridge.py
```

Espere `Suscriptor activo` y `Bridge MQTT-RabbitMQ iniciado` antes de continuar.
El entorno `.venv` se creó en la preparación y lo comparten estas terminales.

### 4. Publicar y comprobar (terminal 4)

```bash
cd ape6/ape6/parte1-iot
.venv/bin/python prueba_alertas.py
.venv/bin/python verificar_resultados.py
curl http://localhost:8080/api/fleet/status
curl http://localhost:8080/api/fleet/alerts
```

El publicador de prueba genera GPS, temperatura alta y combustible bajo. Tras
unos segundos la API debería reflejar al menos un GPS y dos alertas; SQLite
debería contener los tres tipos de lectura. Las bases pueden tener registros
anteriores. Si la consulta es inmediata, repítala tras unos segundos.
Para generar más telemetría desde esa misma terminal:

```bash
.venv/bin/python simulador_sensores.py --rondas 2
```

### 5. Detener y consultar variantes

Detenga la API, el suscriptor y el puente con `Ctrl+C`. Desde una terminal
nueva en la raíz, detenga los brokers:

```bash
cd ape6/ape6/parte1-iot
docker compose down
```

La API usa H2 en memoria: sus registros desaparecen al terminar Java. SQLite
permanece en `telemetria.db`. La
[guía técnica](ape6/README.md#5-ejecución) explica las variables para puertos
alternativos y los endpoints adicionales. Si cambia los puertos, aplique las
mismas variables en todas las terminales Python y ajuste el puerto RabbitMQ de
la API; no mezcle configuraciones predeterminadas y alternativas.

## Verificación realizada

Se comprobó en un entorno aislado el recorrido MQTT → SQLite y RabbitMQ → Spring
Boot: la API recibió una lectura GPS y dos alertas. También se ejecutó `mvn test`
para compilar el módulo Java, aunque este no contiene pruebas automatizadas en
esta copia. Conviene repetir la demostración en el entorno de presentación.
