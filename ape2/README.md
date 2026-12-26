# APE 02 · Cliente-servidor mediante archivos

[← Volver al portafolio](../README.md) · [Informe PDF](ape_2_C_Marco.pdf) · [Código](Practica_distribuida/)

El cliente escribe mensajes identificados en un archivo compartido; el servidor
los procesa y registra las respuestas en otro archivo. Ambos usan bloqueos de
archivo para coordinar el acceso. Es una simulación del canal, no una conexión TCP.

## Requisitos

Python 3 en Linux o WSL: el código utiliza `fcntl`, que no está disponible de
forma nativa en Windows. No necesita paquetes externos.
Los scripts se ejecutan directamente, sin compilación previa.

## Ejecución

Abra dos terminales desde la raíz del repositorio. Inicie primero el servidor:

```bash
cd ape2/Practica_distribuida
python3 servidor/servidor.py --estrategia mayusculas
```

En la segunda terminal:

```bash
cd ape2/Practica_distribuida
python3 cliente/cliente.py
```

Escriba `hola sistemas`: el cliente debe mostrar `HOLA SISTEMAS`. Escriba
`salir` para terminar el cliente y use `Ctrl+C` para detener el servidor. También
puede iniciar el servidor con `--estrategia invertir` o `--estrategia vocales`.

Los archivos de `comunicacion/` son el canal y conservan mensajes previos. El
servidor escucha solo los nuevos desde su inicio; no es necesario borrarlos.
La comunicación fue comprobada en una copia temporal para no modificar esos datos.
