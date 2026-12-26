# APE 08 · Sincronización de relojes

[← Volver al portafolio](../README.md) · [Informe PDF](APE8_SD_C_Marco.docx.pdf) · [Código y capturas](ape8_/)

Cristian y Berkeley estiman ajustes para relojes físicos; Lamport y los vectores
registran relaciones causales mediante relojes lógicos. Las capturas `.pcap`
son evidencias de red de la práctica original y pueden abrirse con Wireshark.

## Requisitos y seguridad

Python 3 y sus bibliotecas estándar; Linux/WSL para la demostración local con
direcciones loopback `127.0.0.1`, `.2` y `.3`. Los puertos TCP 5001/5002 y UDP
5003/5004 deben estar libres. Los ajustes de Cristian y Berkeley son **simulados
por defecto**: no modifican la hora del equipo. `--aplicar-reloj` cambia el reloj
real y requiere permisos; úselo solo en máquinas de laboratorio autorizadas.

No necesita dependencias externas ni compilación previa. En **cada terminal
nueva**, desde la raíz del portafolio, ejecute primero:

```bash
cd ape8/ape8_
```

Todos los comandos de los algoritmos que siguen parten de esa carpeta. Detenga
servidores y participantes con `Ctrl+C`; en los nodos con menú use `0` para salir.

## Cristian

```bash
# Terminal 1
python3 cristian/servidor.py
```

```bash
# Terminal 2
python3 cristian/cliente.py Nodo-B --servidor 127.0.0.1
```

El cliente muestra RTT, offset y hora estimada, sin alterar el reloj físico.

## Berkeley

```bash
# Terminal 1
python3 berkeley/participante.py Nodo-B --escuchar 127.0.0.2 --desfase -60
```

```bash
# Terminal 2
python3 berkeley/participante.py Nodo-C --escuchar 127.0.0.3 --desfase 60
```

```bash
# Terminal 3: pulse Enter para iniciar la ronda
NODO_B_IP=127.0.0.2 NODO_C_IP=127.0.0.3 python3 berkeley/coordinador.py
```

El coordinador consulta a ambos nodos, calcula un promedio y distribuye los
ajustes. Los desfases son virtuales y solo existen mientras corren los procesos.

## Lamport y vectores

En cada una de dos terminales configure las direcciones y arranque un nodo:

```bash
export NODO_A_IP=127.0.0.1 NODO_B_IP=127.0.0.2 NODO_C_IP=127.0.0.3
python3 -u lamport/nodo.py Nodo-A  # en la otra terminal: Nodo-B
```

En el menú de A elija `1`, escriba `Nodo-B` y un mensaje; B muestra cómo
actualiza su contador. Para vectores, repita sustituyendo `lamport/nodo.py` por
`vectores/nodo.py`: B combina los componentes y aumenta el suyo. Use `0` para
salir. En una LAN real configure las IP de los tres nodos en cada equipo.

## Pruebas

Desde la raíz del repositorio:

```bash
python3 -m unittest discover -s ape8 -p 'test*.py' -v
```

Las pruebas cubren ambos relojes físicos en modo simulado y el intercambio UDP
de los dos relojes lógicos. No alteran el reloj del sistema ni reemplazan la
comprobación con las máquinas virtuales y capturas de red del informe.
