# APE 06 · Microservicios de monitoreo de flota

[← Volver al portafolio](../README.md) · [Informe PDF](APE6_C_Marco.pdf) · [Proyecto y ejecución](ape6/README.md)

Segunda parte del trabajo colaborativo de mensajería: los consumidores Spring
Boot procesan mensajes de RabbitMQ y exponen una API REST. El proyecto incluye
una capa IoT propia para producir los mensajes; no es necesario asumir que usa
la misma configuración que el APE 05.

Se comprobó en un entorno aislado el recorrido MQTT → SQLite y RabbitMQ → Spring
Boot: la API recibió una lectura GPS y dos alertas. También se ejecutó `mvn test`
para compilar el módulo Java, aunque este no contiene pruebas automatizadas en
esta copia. Conviene repetir la demostración en el entorno de presentación.
