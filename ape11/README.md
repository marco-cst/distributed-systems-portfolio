# APE 11 · Tolerancia a fallas bizantinas

[← Volver al portafolio](../README.md) · [Informe PDF](APE11_SD_Castillo_Marco-1.pdf) · [Proyecto KDS](ape11/kds-microservicios/README.md)

La práctica utiliza el sistema distribuido KDS y su módulo `ms-coordinador`
para explorar elección de coordinador, votación y escenarios con nodos
bizantinos. La disponibilidad de nodos se comprueba por TCP; las elecciones y
votaciones son simulaciones del módulo, no una implementación de PBFT de producción.

## Requisitos y despliegue integrado

Docker y Compose, puertos libres y recursos suficientes para las bases de datos,
RabbitMQ, microservicios y frontends. Desde la raíz del repositorio:

```bash
cd ape11/ape11/kds-microservicios
cp .env.example .env
# Revise .env y configure valores exclusivos de su entorno local.
docker compose -f compose.integration.yaml up --build -d
docker compose -f compose.integration.yaml ps
```

El coordinador se encuentra en <http://localhost:8086>; el panel de rondas
bizantinas, en <http://localhost:8086/bizantino>; y la comparación, en
<http://localhost:8086/comparacion>. Se detallan las demás rutas y servicios en
el [README del KDS](ape11/kds-microservicios/README.md). Para detenerlo:

```bash
docker compose -f compose.integration.yaml down
```

Los volúmenes no se eliminan con ese comando. `.env` es local y no debe
publicarse; las credenciales de ejemplo no son aptas para producción.

## Pruebas del coordinador

Con JDK y Maven, desde `ape11/ape11/kds-microservicios/ms-coordinador`:

```bash
mvn test
```

Se ejecutaron 23 pruebas unitarias de elección, consenso y escenarios
bizantinos sin fallos. También se comprobó la API con cuatro puntos TCP
**simulados**: se eligió P4 y se ejecutaron rondas con 0, 1 y 2 nodos
bizantinos. Se validó la configuración de Compose, pero el despliegue integral
de todos los servicios y frontends no se ha comprobado en esta revisión.
