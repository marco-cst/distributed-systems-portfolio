"""Simulaciones de exclusión mutua de la guía APE 9.

Cada nodo es un proceso y los mensajes se intercambian mediante colas. Es una
simulación local: no implementa recuperación de fallos ni transporte de red.
"""

import argparse
from collections import deque
import multiprocessing as mp
import queue
import sys
import time


def mostrar(texto):
    print(texto, flush=True)


def seccion_critica(nombre, nodo, activos, violaciones, entradas, demora):
    # El contador solo observa el solapamiento; no protege la sección crítica.
    with activos.get_lock():
        activos.value += 1
        if activos.value > 1:
            violaciones.value += 1
    mostrar(f"[{nombre}] Nodo {nodo} ENTRA a la sección crítica")
    time.sleep(demora)
    mostrar(f"[{nombre}] Nodo {nodo} SALE de la sección crítica")
    with activos.get_lock():
        entradas[nodo] += 1
        activos.value -= 1


def servidor_central(mensajes, permisos):
    pendientes = deque()
    propietario = None
    while True:
        tipo, nodo = mensajes.get()
        if tipo == "FIN":
            return
        if tipo == "REQUEST":
            pendientes.append(nodo)
            mostrar(f"[Centralizado] Nodo {nodo} envía REQUEST")
        elif tipo == "RELEASE":
            if nodo != propietario:
                raise RuntimeError("Liberación de un nodo que no posee el permiso")
            propietario = None
            mostrar(f"[Centralizado] Nodo {nodo} envía RELEASE")
        if propietario is None and pendientes:
            propietario = pendientes.popleft()
            mostrar(f"[Centralizado] Servidor concede GRANT a nodo {propietario}")
            permisos[propietario].put("GRANT")


def nodo_central(nodo, mensajes, permisos, terminados, veces, demora, activos, violaciones, entradas):
    for _ in range(veces):
        time.sleep(demora * (nodo + 1))
        mensajes.put(("REQUEST", nodo))
        if permisos[nodo].get() != "GRANT":
            raise RuntimeError("Permiso inesperado")
        seccion_critica("Centralizado", nodo, activos, violaciones, entradas, demora)
        mensajes.put(("RELEASE", nodo))
    terminados.put(nodo)


def nodo_ricart(nodo, buzones, terminados, detener, veces, demora, activos, violaciones, entradas):
    reloj = 0
    estado = "RELEASED"
    solicitud = None
    respuestas = set()
    diferidos = set()
    completadas = 0
    proxima = time.monotonic() + demora * (nodo + 1)

    def responder(destino):
        nonlocal reloj
        reloj += 1
        buzones[destino].put(("REPLY", nodo, reloj))
        mostrar(f"[Ricart-Agrawala] Nodo {nodo} envía REPLY a {destino}")

    while not detener.is_set():
        if estado == "RELEASED" and completadas < veces and time.monotonic() >= proxima:
            reloj += 1
            solicitud = (reloj, nodo)
            respuestas.clear()
            estado = "WANTED"
            mostrar(f"[Ricart-Agrawala] Nodo {nodo} envía REQUEST {solicitud}")
            for destino, buzon in enumerate(buzones):
                if destino != nodo:
                    buzon.put(("REQUEST", nodo, reloj))

        try:
            tipo, origen, marca = buzones[nodo].get(timeout=0.02)
        except queue.Empty:
            continue
        reloj = max(reloj, marca) + 1
        if tipo == "REQUEST":
            prioridad_propia = estado == "WANTED" and solicitud < (marca, origen)
            if estado == "HELD" or prioridad_propia:
                diferidos.add(origen)
                mostrar(f"[Ricart-Agrawala] Nodo {nodo} difiere REPLY a {origen}")
            else:
                responder(origen)
        elif tipo == "REPLY" and estado == "WANTED":
            respuestas.add(origen)

        if estado == "WANTED" and len(respuestas) == len(buzones) - 1:
            estado = "HELD"
            seccion_critica("Ricart-Agrawala", nodo, activos, violaciones, entradas, demora)
            estado = "RELEASED"
            completadas += 1
            for destino in sorted(diferidos):
                responder(destino)
            diferidos.clear()
            proxima = time.monotonic() + demora * (nodo + 1)
            if completadas == veces:
                # El proceso permanece atendiendo REQUEST de sus compañeros.
                terminados.put(nodo)


def nodo_anillo(nodo, buzones, terminados, detener, veces, demora, experimento, activos, violaciones, entradas):
    completadas = 0
    proxima = time.monotonic()
    while not detener.is_set():
        try:
            token = buzones[nodo].get(timeout=0.05)
        except queue.Empty:
            continue
        if token != "TOKEN":
            raise RuntimeError("Mensaje inesperado en el anillo")
        if completadas < veces and time.monotonic() >= proxima:
            seccion_critica("Anillo", nodo, activos, violaciones, entradas, demora)
            completadas += 1
            # En el experimento, el nodo 0 vuelve a pedir inmediatamente.
            espera = 0 if experimento and nodo == 0 else demora * 2
            proxima = time.monotonic() + espera
            if completadas == veces:
                terminados.put(nodo)
        destino = (nodo + 1) % len(buzones)
        mostrar(f"[Anillo] Nodo {nodo} pasa TOKEN a nodo {destino}")
        buzones[destino].put("TOKEN")
        time.sleep(min(demora, 0.05))


def ejecutar(algoritmo, nodos=3, veces=2, rapido=False, experimento=False, timeout=30):
    """Ejecuta procesos independientes y devuelve los accesos y violaciones."""
    if algoritmo not in (1, 2, 3) or nodos < 2 or veces < 1 or timeout <= 0:
        raise ValueError("Se requieren algoritmo 1-3, al menos 2 nodos, 1 acceso y timeout positivo")
    if experimento and algoritmo != 3:
        raise ValueError("El experimento de inanición corresponde al anillo de token")

    ctx = mp.get_context("spawn")
    demora = 0.025 if rapido else 0.3
    activos = ctx.Value("i", 0)
    violaciones = ctx.Value("i", 0)
    entradas = ctx.Array("i", nodos)
    terminados = ctx.Queue()
    detener = ctx.Event()
    buzones = [ctx.Queue() for _ in range(nodos)]
    procesos = []
    servidor = None
    mensajes = None
    comun = (activos, violaciones, entradas)

    if algoritmo == 1:
        mensajes = ctx.Queue()
        servidor = ctx.Process(target=servidor_central, args=(mensajes, buzones))
        procesos.append(servidor)
        for nodo in range(nodos):
            procesos.append(ctx.Process(target=nodo_central, args=(nodo, mensajes, buzones, terminados, veces, demora, *comun)))
    else:
        funcion = nodo_ricart if algoritmo == 2 else nodo_anillo
        for nodo in range(nodos):
            args = (nodo, buzones, terminados, detener, veces, demora)
            if algoritmo == 3:
                args += (experimento,)
            procesos.append(ctx.Process(target=funcion, args=(*args, *comun)))

    try:
        for proceso in procesos:
            proceso.start()
        if algoritmo == 3:
            buzones[0].put("TOKEN")
        fin = time.monotonic() + timeout
        completados = set()
        while len(completados) < nodos:
            restantes = fin - time.monotonic()
            if restantes <= 0:
                raise TimeoutError("La simulación no terminó dentro del tiempo permitido")
            try:
                completados.add(terminados.get(timeout=min(restantes, 0.1)))
            except queue.Empty:
                fallidos = [p for p in procesos if p.exitcode not in (None, 0)]
                if fallidos:
                    raise RuntimeError(f"Un proceso terminó con código {fallidos[0].exitcode}")
        # El servidor recibe FIN después de los RELEASE de todos los nodos.
        for proceso in procesos:
            if proceso is not servidor and algoritmo == 1:
                proceso.join(timeout=2)
        if mensajes is not None:
            mensajes.put(("FIN", -1))
        detener.set()
        for proceso in procesos:
            proceso.join(timeout=2)
        if any(p.is_alive() or p.exitcode != 0 for p in procesos):
            raise RuntimeError("Algún proceso no terminó correctamente")
        return list(entradas), violaciones.value
    finally:
        detener.set()
        for proceso in procesos:
            if proceso.pid is not None and proceso.is_alive():
                proceso.terminate()
                proceso.join()
        for buzon in [*buzones, terminados, *([mensajes] if mensajes is not None else [])]:
            buzon.close()
            buzon.join_thread()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--algoritmo", type=int, choices=(1, 2, 3), help="1: centralizado; 2: Ricart-Agrawala; 3: anillo")
    parser.add_argument("--nodos", type=int, default=3)
    parser.add_argument("--veces", type=int, default=2, help="accesos por nodo")
    parser.add_argument("--rapido", action="store_true", help="reduce las pausas para pruebas")
    parser.add_argument("--experimento", action="store_true", help="nodo 0 solicita continuamente en el anillo")
    parser.add_argument("--timeout", type=float, default=30)
    args = parser.parse_args()
    if args.algoritmo is None:
        print("1. Servidor centralizado\n2. Ricart y Agrawala\n3. Anillo de token")
        try:
            args.algoritmo = int(input("Seleccione el algoritmo (1-3): "))
        except (EOFError, ValueError):
            parser.error("seleccione 1, 2 o 3")
    try:
        entradas, violaciones = ejecutar(args.algoritmo, args.nodos, args.veces, args.rapido, args.experimento, args.timeout)
    except (ValueError, RuntimeError, TimeoutError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"\nAccesos por nodo: {entradas}")
    print(f"Solapamientos observados: {violaciones}")
    return int(violaciones != 0 or any(total != args.veces for total in entradas))


if __name__ == "__main__":
    sys.exit(main())
