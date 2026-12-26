# APE 03 · Sincronización de procesos

[← Volver al portafolio](../README.md) · [Informe PDF](Ape3_C_Marco.pdf) · [Proyecto](APE_03_Sistemas_Distribuidos/)

Trabajo colaborativo sobre semáforos, exclusión mutua y coordinación de tareas.

## Guías de compilación y ejecución

Cada ejercicio tiene su propio README con requisitos, comandos desde la raíz
del repositorio, compilación, arranque y verificación. **Son aplicaciones
independientes**; no es necesario iniciarlas todas a la vez.

| Ejercicio | Problema | Guía |
|:---:|---|---|
| 1 | Estacionamiento con semáforo contador | [Abrir](APE_03_Sistemas_Distribuidos/ejercicio1/README.md) |
| 2 | Cajero y saldo compartido con mutex | [Abrir](APE_03_Sistemas_Distribuidos/ejercicio2/README.md) |
| 3 | Fábrica y productor-consumidor | [Abrir](APE_03_Sistemas_Distribuidos/ejercicio3/README.md) |
| 4 | Puente de un carril y alternancia | [Abrir](APE_03_Sistemas_Distribuidos/ejercicio4/README.md) |
| 5 | Centro de impresión y semáforos | [Abrir](APE_03_Sistemas_Distribuidos/ejercicio5/README.md) |

## Preparación y verificación

Según el ejercicio se requieren Java/JDK, Maven o Gradle, Node.js/npm, Python o
Docker. Ejecute cada comando desde la carpeta que indica su guía; varios
backends comparten el puerto 8080. Por ejemplo:

- Ejercicios 1, 3 y 5: JDK 17 o superior; ejercicio 2: JDK 21 o superior.
- Ejercicio 4: Gradle exige JDK **17**; como alternativa use Docker, que lo incluye.
- Para las interfaces React se recomienda Node.js 22 LTS con npm. Las guías
  usan `npm ci` para respetar el `package-lock.json` incluido.
- Los proyectos Maven requieren Maven; los wrappers de Gradle se incluyen en
  el puente. No necesita una base de datos ni instalar Spring Boot por separado.

```bash
cd ape3/APE_03_Sistemas_Distribuidos/ejercicio1/backend
mvn test
```

Se ejecutaron las pruebas Maven de los ejercicios 1 y 5, la compilación/test
del ejercicio 2 y los módulos Maven del ejercicio 3. En el ejercicio 4 se
compilaron el backend y el frontend, pasó la prueba de contexto de Spring y
ambos contenedores respondieron por HTTP en un despliegue aislado. La prueba
local del backend usó JDK 23 mediante una configuración temporal; Docker lo
compiló con JDK 17. Esto no verifica el despliegue completo de las cinco
interfaces. El código original procede del trabajo colaborativo
identificado en el informe y en el [README del proyecto](APE_03_Sistemas_Distribuidos/README.md).
