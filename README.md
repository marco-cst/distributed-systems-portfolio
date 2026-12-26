# Portafolio de Sistemas Distribuidos

**Marco Castillo** · Carrera de Computación · Universidad Nacional de Loja

Este repositorio reúne las actividades práctico-experimentales (APE) de la
asignatura. Cada carpeta contiene su informe y, cuando corresponde, el código,
las instrucciones y las evidencias disponibles. Varios trabajos fueron
desarrollados en equipo; sus integrantes constan en los informes respectivos.

## Índice de actividades

| APE | Tema | Material |
|:---:|---|---|
| 01 | Arquitecturas de sistemas distribuidos | [Informe y descripción](ape1/README.md) |
| 02 | Cliente-servidor mediante archivos | [Código y guía](ape2/README.md) |
| 03 | Sincronización y problemas clásicos de concurrencia | [Cinco ejercicios](ape3/README.md) |
| 04 | IPC, sockets TCP y asignación con IA | [Código y guía](ape4/README.md) |
| 05 | Telemetría IoT con MQTT y RabbitMQ | [Código y guía](ape5/README.md) |
| 06 | Microservicios de monitoreo con Spring Boot | [Código y guía](ape6/README.md) |
| 07 | Análisis comparativo de algoritmos de sincronización | [Informe y descripción](ape7/README.md) |
| 08 | Relojes de Cristian, Berkeley, Lamport y vectores | [Código, capturas y guía](ape8/README.md) |
| 09 | Exclusión mutua distribuida | [Tres algoritmos y pruebas](ape9/README.md) |
| 10 | Elección de coordinador con Bully | [Simulador y guía](ape10/README.md) |
| 11 | Tolerancia a fallas bizantinas | [KDS, consenso y guía](ape11/README.md) |

## Cómo revisar el portafolio

1. Abra la actividad deseada en el índice: cada README enlaza su informe PDF.
2. Consulte los requisitos y ejecute los comandos **desde la carpeta indicada**.
3. Revise la salida esperada, las pruebas y las limitaciones de esa práctica.
   Los APE 01 y 07 son principalmente documentales; los demás incluyen código.
4. Para una demostración breve sin servicios externos, use el [APE 09](ape9/README.md)
   (Python) o el [APE 10](ape10/README.md) (Java).

Los ejemplos de Docker usan puertos que pueden coincidir entre actividades;
ejecute una práctica a la vez y compruebe que los puertos estén libres. Las
credenciales de los servicios de demostración son **solo locales**, no son una
configuración de producción. No incluya archivos `.env` ni claves reales.

## Validación y alcance

Se han comprobado el intercambio cliente-servidor del APE 02; pruebas de los
ejercicios 1 y 5 del APE 03; el flujo IPC y TCP local del APE 04; el flujo MQTT,
SQLite y RabbitMQ del APE 05 en un entorno aislado; el recorrido MQTT, SQLite,
RabbitMQ y Spring Boot del APE 06; los cuatro relojes del APE 08 en modo local;
los tres algoritmos del APE 09; el escenario principal
del APE 10; y las pruebas unitarias y la API del coordinador del APE 11 con
nodos TCP simulados. Las pruebas parciales no sustituyen una demostración
completa de todos los componentes.
Los requisitos y verificaciones pendientes se describen en cada actividad.

La [rúbrica y lista de verificación](contexto_eportafolio_apes.md) indican que
**el repositorio debe ser público** y que se comprobará la ejecución de un APE
seleccionado. Antes de la entrega deben publicarse los cambios revisados y
confirmarse tanto la visibilidad como la ausencia de secretos en el historial.
