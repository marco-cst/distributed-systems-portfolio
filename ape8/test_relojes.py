"""Pruebas locales sin modificar el reloj del sistema (Linux/loopback)."""

import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parent / "ape8_"
ENV = dict(os.environ, NODO_A_IP="127.0.0.1", NODO_B_IP="127.0.0.2", NODO_C_IP="127.0.0.3")


def esperar_tcp(host, puerto):
    limite = time.monotonic() + 5
    while time.monotonic() < limite:
        try:
            with socket.create_connection((host, puerto), timeout=0.2):
                return
        except OSError:
            time.sleep(0.05)
    raise TimeoutError(f"No se inició {host}:{puerto}")


class TestRelojes(unittest.TestCase):
    def setUp(self):
        self.procesos = []
        self.temporal = tempfile.TemporaryDirectory()
        self.archivos = []

    def iniciar(self, nombre, *args):
        archivo = open(Path(self.temporal.name) / f"{len(self.archivos)}.log", "w+", encoding="utf-8")
        self.archivos.append(archivo)
        proceso = subprocess.Popen([sys.executable, "-u", str(ROOT / nombre), *args],
                                   stdin=subprocess.PIPE, stdout=archivo,
                                   stderr=subprocess.STDOUT, text=True, env=ENV)
        self.procesos.append(proceso)
        return proceso, archivo

    def tearDown(self):
        for proceso in self.procesos:
            if proceso.poll() is None:
                proceso.terminate()
            proceso.communicate(timeout=5)
        for archivo in self.archivos:
            archivo.close()
        self.temporal.cleanup()

    def test_cristian_sin_cambiar_el_reloj(self):
        self.iniciar("cristian/servidor.py")
        esperar_tcp("127.0.0.1", 5001)
        resultado = subprocess.run([sys.executable, str(ROOT / "cristian/cliente.py"), "Nodo-B", "--servidor", "127.0.0.1"],
                                   capture_output=True, text=True, timeout=10, env=ENV)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("RTT:", resultado.stdout)
        self.assertIn("no se ha modificado el reloj", resultado.stdout)

    def test_berkeley_con_relojes_simulados(self):
        self.iniciar("berkeley/participante.py", "Nodo-B", "--escuchar", "127.0.0.2", "--desfase", "-60")
        self.iniciar("berkeley/participante.py", "Nodo-C", "--escuchar", "127.0.0.3", "--desfase", "60")
        esperar_tcp("127.0.0.2", 5002)
        esperar_tcp("127.0.0.3", 5002)
        resultado = subprocess.run([sys.executable, str(ROOT / "berkeley/coordinador.py")], input="\n",
                                   capture_output=True, text=True, timeout=10, env=ENV)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertIn("Sincronización Berkeley completada", resultado.stdout)
        self.assertIn("Nodo-B", resultado.stdout)
        self.assertIn("Nodo-C", resultado.stdout)

    def test_mensajes_con_relojes_logicos(self):
        for nombre, esperado in (("lamport/nodo.py", "Nuevo contador: max(0, 1) + 1 = 2"),
                                 ("vectores/nodo.py", "Vector actualizado: [1, 1, 0]")):
            with self.subTest(algoritmo=nombre):
                origen, _ = self.iniciar(nombre, "Nodo-A")
                destino, log = self.iniciar(nombre, "Nodo-B")
                time.sleep(0.3)
                origen.stdin.write("1\nNodo-B\nhola\n")
                origen.stdin.flush()
                limite = time.monotonic() + 5
                while time.monotonic() < limite:
                    if esperado in Path(log.name).read_text(encoding="utf-8"):
                        break
                    time.sleep(0.05)
                else:
                    self.fail(f"No se observó {esperado}: {Path(log.name).read_text(encoding='utf-8')}")
                for proceso in (origen, destino):
                    proceso.stdin.write("0\n")
                    proceso.stdin.flush()
                    proceso.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
