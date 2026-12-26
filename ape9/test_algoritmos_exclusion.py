"""Pruebas de extremo a extremo de las tres simulaciones."""

from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).with_name("algoritmos_exclusion.py")


class TestExclusionMutua(unittest.TestCase):
    def ejecutar(self, *opciones):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *opciones],
            capture_output=True, text=True, timeout=25,
        )

    def test_los_tres_algoritmos(self):
        for algoritmo in ("1", "2", "3"):
            with self.subTest(algoritmo=algoritmo):
                resultado = self.ejecutar("--algoritmo", algoritmo, "--nodos", "4", "--veces", "3", "--rapido")
                self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
                self.assertIn("Accesos por nodo: [3, 3, 3, 3]", resultado.stdout)
                self.assertIn("Solapamientos observados: 0", resultado.stdout)
                self.assertEqual(resultado.stdout.count("ENTRA a la sección crítica"), 12)

    def test_anillo_con_solicitante_frecuente(self):
        resultado = self.ejecutar("--algoritmo", "3", "--rapido", "--experimento")
        self.assertEqual(resultado.returncode, 0, resultado.stdout + resultado.stderr)
        self.assertIn("Accesos por nodo: [2, 2, 2]", resultado.stdout)
        self.assertIn("Solapamientos observados: 0", resultado.stdout)

    def test_parametros_invalidos(self):
        resultado = self.ejecutar("--algoritmo", "1", "--nodos", "1")
        self.assertNotEqual(resultado.returncode, 0)
        self.assertIn("al menos 2 nodos", resultado.stderr)


if __name__ == "__main__":
    unittest.main()
