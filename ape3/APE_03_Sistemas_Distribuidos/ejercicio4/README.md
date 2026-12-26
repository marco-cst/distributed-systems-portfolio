# Ejercicio 4 · Puente de un solo carril

Simulación de vehículos en dos sentidos, con un backend Spring Boot y una
interfaz React. El recurso compartido es el puente: los vehículos de sentidos
opuestos no deben atravesarlo simultáneamente. El límite de vehículos
consecutivos favorece el cambio de turno cuando hay espera en ambos sentidos.

## Ejecutar con Docker

Desde esta carpeta, con Docker y Compose instalados y los puertos 80 y 8080
libres:

```bash
docker compose up --build
```

Abra <http://localhost> y observe el tránsito en los dos sentidos. Detenga el
despliegue con `Ctrl+C` y `docker compose down`. El nombre `DockerFIle` de la
imagen del frontend se indica explícitamente en el Compose.

## Ejecutar sin Docker

Se necesitan JDK 17, Node.js y npm. En dos terminales independientes:

```bash
# Terminal 1: backend Gradle
cd backend
./gradlew bootRun
```

```bash
# Terminal 2: frontend
cd frontend
npm install
npm run dev
```

Abra la URL que muestra Vite. Consulte también el [README del frontend](frontend/README.md).

## Verificación

```bash
cd backend
./gradlew test
```

El proyecto solicita un JDK **17** en la configuración de Gradle. Durante la
revisión se verificaron la prueba de contexto y el JAR con JDK 23 usando un
ajuste temporal del toolchain. También se construyeron ambos contenedores con
Compose y respondieron el frontend y la API en un entorno aislado; la imagen del
backend utiliza JDK 17.
