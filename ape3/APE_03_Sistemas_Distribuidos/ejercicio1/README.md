# Ejercicio 1 — Estacionamiento con semáforo contador

Spring Boot 3 (Java 17) + React (Vite).

## Requisitos

JDK 17 o superior, Maven 3.9+, Node.js 22 LTS y npm. Los puertos 8080 y 5173
deben estar libres. Los siguientes comandos parten de la **raíz del portafolio**,
en terminales independientes. Maven y npm descargan las dependencias.

## Compilar y ejecutar

```bash
# Terminal 1 - backend (puerto 8080)
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio1/backend
mvn clean package
java -jar target/parking-1.0.0.jar
```

```bash
# Terminal 2 - frontend (puerto 5173)
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio1/frontend
npm ci
npm run build
npm run dev -- --host 127.0.0.1 --strictPort
```

Abra <http://localhost:5173>. `npm run build` comprueba la compilación; para
esta demostración se usa el servidor Vite, que reenvía `/api` al backend.
Inicie la simulación y compruebe que nunca haya más vehículos dentro que la
capacidad configurada. Detenga ambos procesos con `Ctrl+C`.

## Pruebas (criterio de verificación: nunca más de 4 dentro)
```bash
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio1/backend
mvn test
```

## Estructura
- `ParkingSimulation`: semáforo `Semaphore(capacidad, true)`; un hilo por vehículo (`acquire` = wait, `release` = signal).
- `ParkingController`: `POST /api/parking/start?capacity=4&vehicles=10`, `GET /api/parking/state`, `POST /api/parking/reset`.
- `frontend/src/App.jsx`: consulta el estado cada 300 ms y dibuja estacionamiento, cola y registro.
