# Dockerización — Práctica Bully

El proyecto no se ha modificado: solo se añadieron los archivos de Docker.
La imagen compila `Proceso.java` y `SimuladorBully.java` desde cero y ejecuta
`SimuladorBully` sobre un JRE.

Necesita Docker y Compose v2; no requiere Java en el host. Antes de los comandos
de esta guía, desde la raíz del portafolio:

```bash
cd ape10/ape10
```

También puede volver a la [ejecución local del APE 10](../README.md#ejecución-local).

## Construir la imagen

```bash
docker build -t practica-bully:latest .
```

## Ejecutar

El programa usa un menú interactivo (`Scanner`), así que hace falta `-it`
(consola interactiva):

```bash
docker run --rm -it practica-bully:latest
```

Con Docker Compose:

```bash
docker compose run --build --rm bully
# o, tras `docker compose up -d`, entrar a la consola con:
docker compose exec bully java -Dfile.encoding=UTF-8 SimuladorBully
```

## Prueba rápida no interactiva

Se puede alimentar el menú por entrada estándar. Por ejemplo, ejecutar el
escenario de la guía (opción `1`) y luego salir (opción `0`):

```bash
printf '1\n0\n' | docker run --rm -i practica-bully:latest
```

## Archivos añadidos

| Archivo | Función |
| --- | --- |
| `Dockerfile` | Build multi-etapa: compila con JDK 21 y ejecuta con JRE 21. |
| `.dockerignore` | Excluye `*.class` y archivos locales del contexto de build. |
| `docker-compose.yml` | Servicio `bully` con `stdin_open` y `tty` para el menú. |
| `README-DOCKER.md` | Esta guía de uso. |
