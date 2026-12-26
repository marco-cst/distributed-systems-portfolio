# APE 04 · Pedidos distribuidos con IPC y TCP

[← Actividad](../README.md) · [Portafolio](../../README.md) · [Informe](../APE4_C_Marco.docx.pdf)

## Arquitectura

```text
productor ── Queue IPC ──> procesador ── Queue IPC ──> main
                                                        │ JSON/TCP
                                                        ▼
                                  selector de nodos <── gateway
                                                        │ JSON/TCP
                                                 trabajador 1 o 2
```

El productor genera pedidos; el procesador añade su estado y el programa
principal los envía al gateway. Este selecciona un trabajador considerando la
distancia y la cantidad de pedidos en curso. La regla local minimiza
`2 × carga + distancia`. La implementación permite consultar Ollama y vuelve a
la regla local ante errores o respuestas inválidas.

## Requisitos

- Python 3.10 o superior y el paquete `requests`.
- Puertos TCP 6000, 7001 y 7002 libres para la demostración local.
- Ollama es **opcional**: la práctica original utilizó un servidor de IA del
  laboratorio universitario; su disponibilidad y credenciales no se incluyen.

Los comandos usan Bash en Linux/WSL2. No necesita compilar los scripts Python;
la preparación instala todas las dependencias en un entorno virtual nuevo.

## Demostración local sin servidor de IA

Desde la raíz del repositorio prepare el entorno:

```bash
cd ape4/ape4
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

En cuatro terminales, todas situadas en `ape4/ape4`:

En cada terminal nueva, partiendo de la raíz del portafolio, ejecute primero
`cd ape4/ape4`. Inicie los dos trabajadores antes del gateway y deje `main.py`
para el final.

```bash
# Terminal 1
.venv/bin/python nodo_trabajador.py 7001
```

```bash
# Terminal 2
.venv/bin/python nodo_trabajador.py 7002
```

```bash
# Terminal 3: la variable debe aplicarse al gateway, que toma la decisión
USE_OLLAMA=0 .venv/bin/python gateway-system/gateway.py
```

```bash
# Terminal 4
.venv/bin/python main.py
```

Observe los pedidos enviados por `main`, la selección `reglas-fijas` en el
gateway y la recepción en alguno de los trabajadores. Detenga cada proceso con
`Ctrl+C`. `worker.py` y `agente_ia.py` conservan compatibilidad con los nombres
anteriores; los componentes principales son `nodo_trabajador.py` y
`selector_nodos.py`.

## IA y configuración de red

Para un servidor compatible con la API nativa de Ollama (`/api/generate`),
inicie el gateway sin `USE_OLLAMA=0` y configure, si es necesario:

```bash
OLLAMA_URL=http://127.0.0.1:11434/api/generate OLLAMA_MODEL=codegeex4 \
  .venv/bin/python gateway-system/gateway.py
```

También admite `OLLAMA_TIMEOUT`, `WORKERS=host:puerto,host:puerto`,
`GATEWAY_BIND` y `GATEWAY_PORT` en el gateway; `main.py` usa `GATEWAY_HOST` y
`GATEWAY_PORT`. Una API exclusivamente compatible con OpenAI o que exija
autenticación requiere adaptación: no se debe asumir que sea la API de Ollama.
Use únicamente redes de confianza; los sockets de esta práctica no tienen TLS.

## Comprobación

```bash
.venv/bin/python -m unittest -v test_sistema
```

Las pruebas cubren la regla, el respaldo ante una respuesta inválida, el envío
TCP fragmentado y el flujo local completo desde IPC hasta un trabajador. No
verifican el servidor de IA universitario ni un despliegue entre equipos físicos.
