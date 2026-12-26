"""Comprobaciones locales de selección y comunicación TCP."""

import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from selector_nodos import decidir


ROOT = Path(__file__).resolve().parent


def puerto_libre():
    with socket.socket() as conexion:
        conexion.bind(("127.0.0.1", 0))
        return conexion.getsockname()[1]


class TestAsignacion(unittest.TestCase):
    def test_reglas_ponderan_carga_y_distancia(self):
        with patch.dict(os.environ, {"USE_OLLAMA": "0"}):
            indice, origen = decidir({}, [{"carga": 3, "distancia": 1}, {"carga": 1, "distancia": 2}])
        self.assertEqual((indice, origen), (1, "reglas-fijas"))

    def test_respuesta_invalida_usa_respaldo(self):
        with patch.dict(os.environ, {"USE_OLLAMA": "1"}), patch("selector_nodos.requests.post") as post:
            post.return_value.json.return_value = {"response": '{"worker": 99}'}
            self.assertEqual(decidir({}, [{"distancia": 1}, {"distancia": 3}]), (0, "reglas-fijas"))

    def test_gateway_y_trabajador_intercambian_pedido(self):
        worker_port = puerto_libre()
        gateway_port = puerto_libre()
        while gateway_port == worker_port:
            gateway_port = puerto_libre()
        entorno = dict(os.environ, USE_OLLAMA="0", GATEWAY_BIND="127.0.0.1",
                       GATEWAY_PORT=str(gateway_port), WORKERS=f"127.0.0.1:{worker_port}")
        procesos = []
        with tempfile.TemporaryDirectory() as temporal:
            salida = Path(temporal) / "gateway.log"
            with salida.open("w", encoding="utf-8") as log:
                try:
                    procesos.append(subprocess.Popen([sys.executable, str(ROOT / "nodo_trabajador.py"), str(worker_port)], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=entorno))
                    procesos.append(subprocess.Popen([sys.executable, str(ROOT / "gateway-system/gateway.py")], stdout=log, stderr=subprocess.PIPE, env=entorno))
                    limite = time.monotonic() + 8
                    while time.monotonic() < limite:
                        try:
                            conexion = socket.create_connection(("127.0.0.1", gateway_port), timeout=0.2)
                            break
                        except OSError:
                            time.sleep(0.05)
                    else:
                        self.fail("El gateway no inició")
                    with conexion:
                        datos = json.dumps({"id": 123, "tiempo_procesamiento": 0.01}).encode()
                        mitad = len(datos) // 2
                        conexion.sendall(datos[:mitad])
                        time.sleep(0.05)  # fuerza la llegada del JSON en dos partes
                        conexion.sendall(datos[mitad:] + b"\n")
                    while time.monotonic() < limite:
                        if "'pedido_id': 123" in salida.read_text(encoding="utf-8"):
                            break
                        time.sleep(0.05)
                    else:
                        self.fail("El pedido no llegó al trabajador: " + salida.read_text(encoding="utf-8"))
                finally:
                    for proceso in procesos:
                        proceso.terminate()
                    for proceso in procesos:
                        proceso.communicate(timeout=5)

    def test_flujo_completo_ipc_y_tcp(self):
        worker_port = puerto_libre()
        gateway_port = puerto_libre()
        while gateway_port == worker_port:
            gateway_port = puerto_libre()
        entorno = dict(os.environ, USE_OLLAMA="0", PYTHONUNBUFFERED="1",
                       GATEWAY_BIND="127.0.0.1", GATEWAY_PORT=str(gateway_port),
                       WORKERS=f"127.0.0.1:{worker_port}")
        procesos = []
        with tempfile.TemporaryDirectory() as temporal:
            logs = [Path(temporal) / nombre for nombre in ("worker.log", "gateway.log", "main.log")]
            archivos = [ruta.open("w", encoding="utf-8") for ruta in logs]
            try:
                for comando, archivo in zip(
                    ([sys.executable, str(ROOT / "nodo_trabajador.py"), str(worker_port)],
                     [sys.executable, str(ROOT / "gateway-system/gateway.py")]), archivos,
                ):
                    procesos.append(subprocess.Popen(comando, stdout=archivo, stderr=subprocess.STDOUT, env=entorno))
                limite = time.monotonic() + 8
                while time.monotonic() < limite:
                    if "activo" in logs[0].read_text() and "activo" in logs[1].read_text():
                        break
                    time.sleep(0.05)
                else:
                    self.fail("No iniciaron el gateway y el trabajador")
                procesos.append(subprocess.Popen([sys.executable, str(ROOT / "main.py")],
                                                 stdout=archivos[2], stderr=subprocess.STDOUT, env=entorno))
                limite = time.monotonic() + 8
                while time.monotonic() < limite:
                    if "pedido_id" in logs[1].read_text() and "[MAIN] Pedido" in logs[2].read_text():
                        break
                    time.sleep(0.05)
                else:
                    self.fail("El flujo IPC → TCP no se completó: " + logs[1].read_text() + logs[2].read_text())
            finally:
                # main termina sus propios procesos IPC al recibir Ctrl+C.
                if len(procesos) == 3 and procesos[2].poll() is None:
                    procesos[2].send_signal(signal.SIGINT)
                    try:
                        procesos[2].wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        procesos[2].terminate()
                for proceso in procesos[:2]:
                    if proceso.poll() is None:
                        proceso.terminate()
                for proceso in procesos:
                    proceso.wait(timeout=5)
                for archivo in archivos:
                    archivo.close()


if __name__ == "__main__":
    unittest.main()
