# APE 11 · Tolerancia a fallas bizantinas

[← Volver al portafolio](../README.md) · [Informe PDF](APE11_SD_Castillo_Marco-1.pdf) · [Proyecto KDS](ape11/kds-microservicios/README.md)

La práctica utiliza el sistema distribuido KDS y su módulo `ms-coordinador`
para explorar elección de coordinador, votación y escenarios con nodos
bizantinos. La disponibilidad de nodos se comprueba por TCP; las elecciones y
votaciones son simulaciones del módulo, no una implementación de PBFT de producción.

## Requisitos y despliegue integrado

La ruta recomendada para un clon nuevo es **Docker con Compose v2.20+**. No
requiere Java, Maven, Node.js ni PostgreSQL instalados en el host: las imágenes
compilan el código y levantan las dependencias. Se requiere Internet y recursos
suficientes para el conjunto de bases de datos, RabbitMQ, servicios y frontends.

Compruebe que estén libres los puertos 5434–5436, 5673, 15673, 8080, 8081,
8084–8086 y 5174–5176. No levante simultáneamente otras actividades que utilicen
esos puertos. Desde la **raíz del portafolio**:

```bash
cd ape11/ape11/kds-microservicios
cp -n .env.example .env
```

`cp -n` no sobrescribe un `.env` existente. Antes de continuar, abra `.env` con
su editor y revise `POSTGRES_PASSWORD`, `RABBITMQ_PASSWORD` y `JWT_SECRET`
(al menos 32 bytes). Si desea utilizar las interfaces autenticadas, complete
**antes del primer arranque** `ADMIN_EMAIL`, `ADMIN_PASSWORD` y `ADMIN_NAME`
con valores propios de la demostración. Si la contraseña queda vacía no se
crea la cuenta inicial; registrar una cuenta desde la interfaz no la convierte
en administrador.

Desde la misma carpeta `ape11/ape11/kds-microservicios`:

```bash
docker compose -f compose.integration.yaml config -q
docker compose -f compose.integration.yaml up --build -d --wait --wait-timeout 240
docker compose -f compose.integration.yaml ps
```

El primer build puede tardar varios minutos. Si hay un error o un servicio no
está listo, revise `docker compose -f compose.integration.yaml logs --tail=100`;
no continúe suponiendo que el despliegue ya terminó. Las contraseñas de bases
existentes no cambian solo por editar `.env`: conserve valores compatibles con
sus volúmenes y no los borre sin respaldar los datos.

El coordinador se encuentra en <http://localhost:8086>; el panel de rondas
bizantinas, en <http://localhost:8086/bizantino>; y la comparación, en
<http://localhost:8086/comparacion>. Se detallan las demás rutas y servicios en
el [README del KDS](ape11/kds-microservicios/README.md). Para detenerlo:

```bash
docker compose -f compose.integration.yaml down
```

Los volúmenes no se eliminan con ese comando. `.env` es local y no debe
publicarse; las credenciales de ejemplo no son aptas para producción.

## Comprobar la actividad y encontrar las demás guías

Desde cualquier terminal, con el despliegue activo:

```bash
curl http://localhost:8086/coordinador/estado
curl -X POST http://localhost:8086/bizantino/ronda \
  -H 'Content-Type: application/json' -d '{"bizantinos":1}'
curl http://localhost:8086/bizantino/comparacion
```

Espere a que `/coordinador/estado` indique los cuatro nodos activos antes de
abrir la ronda. Con todos activos, el coordinador esperado es P4 (`api-gateway`).
Los pasos para las cuatro fases y los paneles están en la
[guía específica del APE 11](ape11/kds-microservicios/README_2.md); no necesita
buscarlos entre los servicios. La
[herramienta opcional de métricas](ape11/kds-microservicios/tools/metricas-kds/README.md)
requiere el KDS ya desplegado, una cuenta ADMIN y productos disponibles.

## Compilación local y pruebas del coordinador

Para comprobar el módulo sin compilar todo el KDS necesita **JDK 21+** y
Maven 3.9+. Desde una terminal nueva en la raíz del portafolio:

```bash
cd ape11/ape11/kds-microservicios/ms-coordinador
mvn clean package
java -jar target/ms-coordinador-0.0.1-SNAPSHOT.jar
```

`mvn clean package` ejecuta también las 23 pruebas unitarias; puede repetirlas
con `mvn test` en esa misma carpeta. Para detener Java use `Ctrl+C`. No inicie
este JAR si el coordinador Docker ya ocupa el puerto 8086. El JAR por sí solo
**no levanta los demás nodos**: consulta los servicios KDS en `localhost` y no
podrá ejecutar rondas completas hasta que esos servicios estén activos.

Se ejecutaron 23 pruebas unitarias de elección, consenso y escenarios
bizantinos sin fallos. También se comprobó la API con cuatro puntos TCP
**simulados**: se eligió P4 y se ejecutaron rondas con 0, 1 y 2 nodos
bizantinos. Se validó la configuración de Compose, pero el despliegue integral
de todos los servicios y frontends no se ha comprobado en esta revisión.
