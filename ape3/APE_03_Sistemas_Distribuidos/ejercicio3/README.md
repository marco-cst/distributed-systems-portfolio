# Ejercicio 3 · Fábrica de ensamblaje

[← Guías del APE 03](../../README.md)

Productores y consumidores comparten un almacén limitado. Dos servicios Spring
Boot realizan la simulación y registran métricas; Flask presenta la interfaz.

## Requisitos

- Sin Docker: JDK 17+, Maven 3.9+, Python 3.10+ con `venv` y pip.
- Con Docker: motor Docker y Compose v2; no necesita Java o Python en el host.
- Puertos 8080 (simulación), 8081 (métricas) y 5000 (interfaz) libres.
- Internet para descargar dependencias o construir las imágenes.

## Compilar y ejecutar sin Docker

Abra tres terminales, **cada una desde la raíz del portafolio**:

```bash
# Terminal 1: métricas
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio3/metricas-service
mvn clean package
java -jar target/metricas-service-1.0.0.jar
```

```bash
# Terminal 2: simulación; espere a que el primer servicio esté iniciado
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio3/simulacion-service
mvn clean package
java -jar target/simulacion-service-1.0.0.jar
```

```bash
# Terminal 3: interfaz Flask (no necesita compilación previa)
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio3/frontend-flask
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Abra <http://localhost:5000> cuando los tres servicios estén activos. Configure
e inicie la simulación; observe las piezas producidas y consumidas. El almacén
no debe superar su capacidad. Detenga cada proceso con `Ctrl+C`.

## Alternativa con Docker

No la ejecute simultáneamente con la versión local. La configuración original
usa `metricas.url=http://localhost:8081` en el servicio de simulación. Dentro
de Docker, esa dirección debe cambiar al nombre del servicio de métricas. Cree
este override local **desde la raíz del portafolio** para incluir el ajuste:

```bash
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio3
cat > compose.local.yaml <<'YAML'
services:
  simulacion-service:
    environment:
      METRICAS_URL: http://metricas-service:8081
YAML
docker compose -f docker-compose.yml -f compose.local.yaml up --build
```

Espere el arranque de los servicios y abra <http://localhost:5000>. Para
terminar, pulse `Ctrl+C` y use también ambos `-f` en la misma carpeta:

```bash
docker compose -f docker-compose.yml -f compose.local.yaml down
```

El archivo `compose.local.yaml` es de configuración local; no es necesario
para la ejecución sin Docker.
