# APE 10 · Elección de coordinador con Bully

[← Volver al portafolio](../README.md) · [Informe PDF](Castillo_Marco_APE10_SD.docx-2-1.pdf) · [Código](ape10/)

Simulador Java de elecciones de coordinador: ante una falla, los procesos
intercambian mensajes simulados `ELECTION`, `OK` y `COORDINATOR`. Incluye el
escenario de la guía, un caso configurable y una comparación de tamaños.

## Ejecución local

Se recomienda JDK 17 o superior con `javac` y `java` (no basta con un JRE).
No requiere Maven ni librerías adicionales. Desde la raíz del repositorio:

```bash
cd ape10/ape10
javac -encoding UTF-8 Proceso.java SimuladorBully.java
java SimuladorBully
```

Elija `1` para simular la caída de P5 detectada por P2: el coordinador esperado
es P4, el proceso activo de mayor ID. Elija `0` para salir. Los mensajes y
tiempos son de una simulación en memoria, no tráfico real de red.

También está disponible la [guía de Docker](ape10/README-DOCKER.md). La
compilación y el escenario principal se verificaron localmente; los archivos
`.class` se generan al compilar y no son necesarios en el repositorio.
