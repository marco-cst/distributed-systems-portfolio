# Ejercicio 5 — Centro de impresión (semáforos)

Spring Boot 3 (Java 17) + React (Vite). Orden obligatorio por documento: DISEÑO → REVISIÓN → IMPRESIÓN.

## Requisitos

JDK 17 o superior, Maven 3.9+, Node.js 22 LTS y npm; puertos 8081 y 5174 libres.
Los bloques parten de la **raíz del portafolio**, en terminales independientes.

## Compilar y ejecutar

```bash
# Terminal 1 - backend (puerto 8081)
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio5/backend
mvn clean package
java -jar target/impresion-1.0.0.jar
```

```bash
# Terminal 2 - frontend (puerto 5174)
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio5/frontend
npm ci
npm run build
npm run dev -- --host 127.0.0.1 --strictPort
```

Abra <http://localhost:5174> e inicie una simulación: cada documento debe
completar DISEÑO → REVISIÓN → IMPRESIÓN. `npm run build` comprueba la
compilación; la demostración usa Vite para redirigir `/api` al backend.
Detenga ambos procesos con `Ctrl+C`.

## Pruebas
```bash
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio5/backend
mvn test
```

## Estructura
- `ImpresionSimulation`: tres `Semaphore` (`turnoDiseno=1`, `turnoRevision=0`, `turnoImpresion=0`) y tres hilos.
- `ImpresionController`: `POST /api/impresion/start?docs=3[&omitir=DISENO|REVISION|IMPRESION]`, `GET /state`, `POST /reset`.
- El parámetro `omitir` elimina un `signal()` para responder el punto 9 de la guía (la simulación se bloquea).
