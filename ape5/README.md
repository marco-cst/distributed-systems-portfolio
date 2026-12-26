# APE 05 · Mensajería IoT con MQTT y RabbitMQ

[← Volver al portafolio](../README.md) · [Informe PDF](APE5_C_Marco.pdf) · [Ejecución](APE5/README.md)

Simulación colaborativa de telemetría de flota: sensores, Mosquitto, SQLite,
puente MQTT–AMQP y procesamiento de alertas. El informe contiene un título de
portada que menciona REST, pero su objetivo y desarrollo describen la capa IoT.

## Compilación y ejecución

Abra la [guía operativa](APE5/README.md#requisitos-y-preparación): contiene los
requisitos, creación del entorno Python, arranque de Docker y las cuatro
terminales del flujo completo. Python no necesita compilación previa; Docker
descarga las imágenes de Mosquitto y RabbitMQ. La
[guía por fases](APE5/Guia_Ejecucion_MQTT_RabbitMQ.md) es material complementario.

El flujo completo se comprobó en un entorno Docker aislado con una alerta
forzada, sin reutilizar ni detener servicios preexistentes.
