# ============================================================================
#  Etapa 1: compilación del simulador (JDK)
# ============================================================================
FROM eclipse-temurin:21-jdk AS build

WORKDIR /app

# Solo se copian las fuentes; los .class existentes no se usan.
COPY Proceso.java SimuladorBully.java ./
RUN mkdir -p /app/clases \
    && javac -encoding UTF-8 -d /app/clases Proceso.java SimuladorBully.java

# ============================================================================
#  Etapa 2: imagen final de ejecución (JRE, más ligera)
# ============================================================================
FROM eclipse-temurin:21-jre

# Asegura que los acentos y símbolos se muestren correctamente en consola.
ENV LANG=C.UTF-8 \
    LC_ALL=C.UTF-8

WORKDIR /app
COPY --from=build /app/clases ./

# El programa es interactivo (menú por consola): ejecutar con "docker run -it".
ENTRYPOINT ["java", "-Dfile.encoding=UTF-8", "SimuladorBully"]
