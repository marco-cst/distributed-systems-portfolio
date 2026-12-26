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

## Clonar y preparar el entorno

```bash
git clone https://github.com/marco-cst/distributed-systems-portfolio.git
cd distributed-systems-portfolio
```

Esta carpeta es la **raíz del repositorio**. Abra cada terminal nueva en ella
antes de copiar los comandos que comienzan con `cd ape...`. No se necesitan
submódulos: el código de las actividades está incluido. Se requiere conexión a
Internet para descargar dependencias e imágenes en la primera compilación.

Las instrucciones usan Bash en **Linux o WSL2**. Para los APE con Python y
paquetes externos se crea un entorno virtual nuevo: no se reutiliza uno del
autor. Según la actividad, instale y compruebe únicamente las herramientas que
necesite:

| Herramienta | Comprobación | Actividades |
|---|---|---|
| Python 3.10+ con `venv` y pip | `python3 --version` | 02, 04, 05, 06, 08, 09; 03, ejercicio 3 sin Docker |
| JDK 21+ (incluye `javac`) y Maven 3.9+ | `java -version`, `javac -version`, `mvn -version` | Java sin Docker; el puente del APE 03 exige **JDK 17** específicamente |
| Node.js 22 LTS y npm | `node --version`, `npm --version` | Interfaces React sin Docker |
| Docker con Compose v2.20+ | `docker info`, `docker compose version` | 05 y 06; despliegue integrado de 11; alternativas de 03 y 10 |
| curl | `curl --version` | Comprobaciones de las API REST |

En Debian/Ubuntu, Python puede necesitar los paquetes `python3-venv` y
`python3-pip` para crear el entorno. Si Maven usa otro Java, configure `JAVA_HOME`
con la ruta de su JDK y compruebe `mvn -version`. Gradle se descarga mediante el
wrapper incluido: no hace falta instalarlo globalmente. En WSL2 configure la
integración de Docker Desktop o un motor Docker accesible desde WSL.

Si `docker info` no responde, inicie el motor y revise los permisos de su
usuario antes de seguir. Si un puerto está ocupado, no detenga procesos ajenos:
libérelo de forma acordada o siga la variante de puertos de la guía. Si un
comando de instalación o compilación falla, resuelva ese error antes de arrancar
el siguiente componente; una página abierta no demuestra que su API esté lista.

## Accesos directos a compilación y ejecución

No es necesario buscar dentro del código: estas son las guías operativas.
Los programas Python no necesitan compilación previa; sus guías indican cómo
instalar dependencias y arrancarlos. Docker compila los proyectos dentro de las
imágenes cuando se utiliza `--build`.

| APE con código | Instrucciones completas |
|:---:|---|
| 02 | [Cliente y servidor por archivos](ape2/README.md#ejecución) |
| 03 | [Índice de los cinco ejercicios](ape3/README.md#guías-de-compilación-y-ejecución) |
| 04 | [Preparación y cuatro terminales IPC/TCP](ape4/ape4/README.md#demostración-local-sin-servidor-de-ia) |
| 05 | [Dependencias, brokers, suscriptores y emisor](ape5/APE5/README.md#requisitos-y-preparación) |
| 06 | [Brokers, compilación Java y flujo completo](ape6/README.md#compilación-y-ejecución) |
| 08 | [Los cuatro algoritmos de relojes](ape8/README.md#requisitos-y-seguridad) |
| 09 | [Menú y ejecución directa de los tres algoritmos](ape9/README.md#ejecutar) |
| 10 | [Compilar y ejecutar Java](ape10/README.md#ejecución-local) · [Docker](ape10/ape10/README-DOCKER.md) |
| 11 | [Configuración y despliegue integrado](ape11/README.md#requisitos-y-despliegue-integrado) · [Guía de las rondas](ape11/ape11/kds-microservicios/README_2.md) |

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
