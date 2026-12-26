# Ejercicio 4 · Puente de un solo carril

Simulación de vehículos en dos sentidos, con un backend Spring Boot y una
interfaz React. El recurso compartido es el puente: los vehículos de sentidos
opuestos no deben atravesarlo simultáneamente. El límite de vehículos
consecutivos favorece el cambio de turno cuando hay espera en ambos sentidos.

## Ejecutar con Docker

Desde la raíz del portafolio, con Docker y Compose instalados y los puertos
5173 y 8080 libres (no necesita JDK o Node.js instalados en el host):

```bash
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio4
docker compose up --build -d backend
docker compose run --build --rm --publish 127.0.0.1:5173:80 frontend
```

Espere a que la API arranque y abra **<http://localhost:5173>**. El backend
autoriza ese origen mediante CORS; abrir la interfaz en el puerto 80 del Compose
original puede mostrar la página pero bloquear sus peticiones a la API. Por eso
la orden anterior publica el frontend en 5173 sin cambiar archivos del proyecto.
Detenga el frontend con `Ctrl+C` y ejecute `docker compose down` en la misma
carpeta. El nombre `DockerFIle` se indica explícitamente en el Compose.

## Ejecutar sin Docker

Se necesitan JDK **17**, Node.js 22 LTS y npm; puertos 8080 y 5173 libres.
Cada bloque parte de la **raíz del portafolio**, en una terminal independiente:

```bash
# Terminal 1: backend Gradle
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio4/backend
./gradlew clean test bootJar
java -jar build/libs/bridge-backend-0.0.1-SNAPSHOT.jar
```

```bash
# Terminal 2: frontend
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio4/frontend
npm ci
npm run build
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Abra <http://localhost:5173> y mantenga la API en `localhost:8080`, dirección
que utiliza el frontend. `npm run build` comprueba la compilación; Vite sirve
la demostración. Detenga ambos procesos con `Ctrl+C`. Consulte también el
[README del frontend](frontend/README.md).

## Verificación

```bash
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio4/backend
./gradlew test
```

El proyecto solicita un JDK **17** en la configuración de Gradle. Durante la
revisión se verificaron la prueba de contexto y el JAR con JDK 23 usando un
ajuste temporal del toolchain. También se construyeron ambos contenedores con
Compose y respondieron el frontend y la API en un entorno aislado; la imagen del
backend utiliza JDK 17.
