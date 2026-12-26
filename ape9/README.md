# APE 09 · Exclusión mutua distribuida

[← Volver al portafolio](../README.md) · [Informe PDF](Marco_Castillo_APE9_SD.pdf) · [Código](algoritmos_exclusion.py)

Tres simulaciones con procesos independientes y colas de mensajes:

| Opción | Mecanismo | Mensajes por acceso, sin contar esperas |
|:---:|---|---|
| 1 | Servidor centralizado: `REQUEST`, `GRANT`, `RELEASE` | 3 |
| 2 | Ricart–Agrawala: `REQUEST` y `REPLY`, ordenados por `(reloj, ID)` | `2(N−1)` |
| 3 | Anillo: solo quien posee el token puede entrar | Depende de la posición y circulación del token |

## Ejecutar

Se necesita Python 3.8 o posterior, sin dependencias externas ni compilación
previa. Desde la raíz del portafolio:

```bash
cd ape9
python3 algoritmos_exclusion.py
```

El menú permite elegir `1`, `2` o `3`. Por defecto participan tres nodos y cada
uno entra dos veces. También puede seleccionar un escenario directamente:

```bash
python3 algoritmos_exclusion.py --algoritmo 1
python3 algoritmos_exclusion.py --algoritmo 2
python3 algoritmos_exclusion.py --algoritmo 3 --experimento
```

El experimento hace que el nodo 0 vuelva a solicitar inmediatamente, mientras
los demás esperan entre solicitudes. En condiciones normales el token sigue
circulando; una ejecución finita sin inanición no demuestra ausencia de
inanición ante cualquier fallo. `--nodos`, `--veces`, `--rapido` y `--timeout`
permiten variar la prueba. La salida informa accesos por nodo y solapamientos
observados; el resultado esperado es cero solapamientos.

## Pruebas y limitaciones

Desde la carpeta `ape9` del paso anterior:

```bash
python3 -m unittest -v test_algoritmos_exclusion
```

Las pruebas ejecutan los tres algoritmos con cuatro nodos, comprueban los
accesos y el contador de solapamientos, y prueban el solicitante frecuente.
Son simulaciones locales: no implementan pérdida de mensajes, detección de
fallos ni recuperación de token. Un coordinador caído, un nodo de
Ricart–Agrawala que no responda o la pérdida del token pueden bloquear el sistema.

El archivo Python se reconstruyó a partir de la guía del PDF porque faltaba el
original. Se corrigieron el formato, el cierre de procesos y la atención de
solicitudes pendientes; por ello no es una transcripción literal del código
impreso. Las capturas del PDF corresponden a la práctica documentada allí.
