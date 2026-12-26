//  Mensajes del algoritmo:
//     VERIFICACION : el detector comprueba si el coordinador responde.
//     ELECTION     : anuncia el inicio de una elección (a IDs superiores).
//     OK           : respuesta de un proceso activo a un mensaje ELECTION.
//     COORDINATOR  : el ganador anuncia quién es el nuevo coordinador.
// ============================================================================

import java.util.ArrayList;
import java.util.List;
import java.util.NoSuchElementException;
import java.util.Scanner;

public class SimuladorBully {

    /** Pausa (en milisegundos) que simula la latencia de red entre mensajes. */
    private static final int PAUSA_MS = 200;

    private List<Proceso> procesos = new ArrayList<Proceso>();
    private List<String> bitacora = new ArrayList<String>();

    private int mensajesElection = 0;
    private int mensajesOk = 0;
    private int mensajesCoordinator = 0;
    private int mensajesVerificacion = 0;

    private long t0 = 0;                    // momento de la detección (nanosegundos)
    private long tiempoConvergenciaMs = 0;  // tiempo total de la elección
    private Proceso ganador = null;         // coordinador electo
    private boolean verbose = true;         // false = modo silencioso (comparación)

    // ------------------------------------------------------------------
    //  Construcción del sistema distribuido
    // ------------------------------------------------------------------

    /** Crea N procesos: P1, P2, ..., PN (todos activos). */
    public void crearProcesos(int n) {
        procesos = new ArrayList<Proceso>();
        for (int i = 1; i <= n; i++) {
            procesos.add(new Proceso(i));
        }
    }

    /** Devuelve el proceso con el ID indicado (null si no existe). */
    public Proceso obtenerProceso(int id) {
        for (Proceso p : procesos) {
            if (p.getId() == id) {
                return p;
            }
        }
        return null;
    }

    /** Devuelve el proceso ACTIVO de mayor ID (el coordinador esperado). */
    public Proceso mayorActivo() {
        Proceso mayor = null;
        for (Proceso p : procesos) {
            if (p.isActivo() && (mayor == null || p.getId() > mayor.getId())) {
                mayor = p;
            }
        }
        return mayor;
    }

    // ------------------------------------------------------------------
    //  Bitácora de mensajes
    // ------------------------------------------------------------------

    private long msRelativos() {
        return (System.nanoTime() - t0) / 1000000L;
    }

    /** Registra un mensaje que SÍ llega a un proceso activo. */
    private void registrar(String tipo, Proceso de, Proceso para) {
        String linea = String.format("[%5d ms] %-3s --> %-3s : %-11s (recibido)",
                Long.valueOf(msRelativos()), de, para, tipo);
        bitacora.add(linea);
        if (verbose) {
            System.out.println("   " + linea);
        }
    }

    /** Registra un mensaje enviado a un proceso caído (no responde). */
    private void registrarSinRespuesta(String tipo, Proceso de, Proceso para) {
        String linea = String.format("[%5d ms] %-3s --> %-3s : %-11s *** %s NO responde (proceso INACTIVO) ***",
                Long.valueOf(msRelativos()), de, para, tipo, para);
        bitacora.add(linea);
        if (verbose) {
            System.out.println("   " + linea);
        }
    }

    /** Imprime un evento de la simulación (no es un mensaje: no va a la bitácora). */
    private void evento(String texto) {
        if (verbose) {
            System.out.println(texto);
        }
    }

    private void pausa() {
        try {
            Thread.sleep(PAUSA_MS);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    // ------------------------------------------------------------------
    //  Algoritmo Bully
    // ------------------------------------------------------------------

    /**
     * 1) El proceso "detector" intenta comunicarse con el proceso "caido"
     *    y no recibe respuesta (detección de la falla).
     * 2) El detector inicia la elección del nuevo coordinador.
     */
    public void detectarFalla(Proceso detector, Proceso caido) {
        // Reiniciar los contadores de la corrida
        bitacora = new ArrayList<String>();
        mensajesElection = 0;
        mensajesOk = 0;
        mensajesCoordinator = 0;
        mensajesVerificacion = 0;
        ganador = null;
        t0 = System.nanoTime();

        evento("");
        evento("=== DETECCIÓN DE FALLA ===");
        evento(">>> " + detector + " intenta comunicarse con " + caido
                + " enviando un mensaje VERIFICACION...");
        boolean recibido = detector.enviarMensaje("VERIFICACION", caido);
        if (recibido) {
            registrar("VERIFICACION", detector, caido);
        } else {
            registrarSinRespuesta("VERIFICACION", detector, caido);
        }
        mensajesVerificacion++;
        pausa();
        evento(">>> " + detector + " DETECTA LA FALLA de " + caido
                + " e INICIA UNA ELECCIÓN.");

        ganador = iniciarEleccion(detector);

        tiempoConvergenciaMs = (System.nanoTime() - t0) / 1000000L;
        evento("");
        evento(">>> Elección FINALIZADA. Nuevo coordinador: " + ganador);
        evento(">>> Tiempo de convergencia: " + tiempoConvergenciaMs + " ms");
    }

    /**
     * Algoritmo Bully
     *  - El proceso envía ELECTION a todos los procesos con ID superior.
     *  - Los procesos activos responden OK.
     *  - El proceso ACTIVO de mayor ID que respondió inicia una nueva elección.
     *  - Si NADIE responde OK, el propio proceso es el activo de mayor ID:
     *    se proclama coordinador y envía COORDINATOR a los demás procesos activos.
     * Devuelve el coordinador electo.
     */
    private Proceso iniciarEleccion(Proceso candidato) {
        evento("");
        evento("--- " + candidato + " inicia ELECCIÓN: envía ELECTION a los procesos de ID superior ---");
        List<Proceso> respondieronOk = new ArrayList<Proceso>();

        for (Proceso p : procesos) {
            if (p.getId() > candidato.getId()) {
                boolean recibido = candidato.enviarMensaje("ELECTION", p);
                if (recibido) {
                    registrar("ELECTION", candidato, p);
                    mensajesElection++;
                    pausa();
                    registrar("OK", p, candidato);
                    mensajesOk++;
                    respondieronOk.add(p);
                    pausa();
                } else {
                    // El mensaje se envía igual, pero el proceso caído no responde
                    registrarSinRespuesta("ELECTION", candidato, p);
                    mensajesElection++;
                    pausa();
                }
            }
        }

        if (respondieronOk.isEmpty()) {
            evento("");
            evento(">>> " + candidato + " NO recibió ninguna respuesta OK:");
            evento("    es el proceso ACTIVO de mayor ID, por lo tanto SE PROCLAMA COORDINADOR.");
            anunciarCoordinador(candidato);
            return candidato;
        }

        // Proceso activo de mayor ID que respondió (la lista queda en orden de ID)
        Proceso siguiente = respondieronOk.get(respondieronOk.size() - 1);
        evento(">>> " + candidato + " recibió OK de: " + nombres(respondieronOk));
        evento("    El de mayor ID (" + siguiente + ") inicia una NUEVA elección.");
        return iniciarEleccion(siguiente);
    }

    /** El ganador envía COORDINATOR a todos los demás procesos activos. */
    private void anunciarCoordinador(Proceso nuevoCoordinador) {
        evento("");
        evento("--- " + nuevoCoordinador + " se proclama NUEVO COORDINADOR y envía COORDINATOR a los demás ---");
        for (Proceso p : procesos) {
            if (p != nuevoCoordinador && p.isActivo()) {
                registrar("COORDINATOR", nuevoCoordinador, p);
                mensajesCoordinator++;
                pausa();
            }
        }
    }

    // ------------------------------------------------------------------
    //  Salida por pantalla
    // ------------------------------------------------------------------

    /** Muestra el estado (ACTIVO / INACTIVO) de todos los procesos. */
    public void mostrarEstado(String titulo, Proceso coordinador) {
        evento("");
        evento("=== " + titulo + " ===");
        for (Proceso p : procesos) {
            String estado = p.isActivo() ? "ACTIVO" : "INACTIVO (CAÍDO)";
            String marca = (coordinador != null && p == coordinador) ? "   <== COORDINADOR" : "";
            evento("    " + p + " : " + estado + marca);
        }
    }

    /** Muestra el resumen de mensajes y la bitácora completa. */
    public void mostrarResumen() {
        int totalEleccion = mensajesElection + mensajesOk + mensajesCoordinator;
        int total = totalEleccion + mensajesVerificacion;

        evento("");
        evento("===================== RESUMEN DE LA ELECCIÓN =====================");
        evento("  Mensajes ELECTION                    : " + mensajesElection);
        evento("  Mensajes OK                          : " + mensajesOk);
        evento("  Mensajes COORDINATOR                 : " + mensajesCoordinator);
        evento("  Mensajes VERIFICACION                : " + mensajesVerificacion);
        evento("  ------------------------------------------------------------------");
        evento("  Mensajes de elección (ELEC+OK+COORD) : " + totalEleccion);
        evento("  TOTAL de mensajes intercambiados      : " + total);
        evento("  Nuevo coordinador                     : " + ganador);
        evento("  Tiempo de convergencia                : " + tiempoConvergenciaMs + " ms");
        evento("===================================================================");
        evento("");
        evento("--- BITÁCORA COMPLETA DE MENSAJES (en orden cronológico) ---");
        int n = 1;
        for (String linea : bitacora) {
            evento(String.format("  %2d. %s", Integer.valueOf(n), linea));
            n++;
        }
    }

    /** Lista los nombres de un conjunto de procesos, por ejemplo: P3, P4 */
    private String nombres(List<Proceso> lista) {
        StringBuilder sb = new StringBuilder();
        for (Proceso p : lista) {
            if (sb.length() > 0) {
                sb.append(", ");
            }
            sb.append(p);
        }
        return sb.toString();
    }

    // ------------------------------------------------------------------
    //  Getters (usados por el modo comparación)
    // ------------------------------------------------------------------

    public int getMensajesElection()      { return mensajesElection; }
    public int getMensajesOk()            { return mensajesOk; }
    public int getMensajesCoordinator()   { return mensajesCoordinator; }
    public int getMensajesVerificacion()  { return mensajesVerificacion; }
    public int getTotalMensajes()         { return mensajesElection + mensajesOk + mensajesCoordinator + mensajesVerificacion; }
    public long getTiempoConvergenciaMs() { return tiempoConvergenciaMs; }
    public Proceso getGanador()           { return ganador; }
    public void setVerbose(boolean v)     { this.verbose = v; }

    // ------------------------------------------------------------------
    //  Menú principal
    // ------------------------------------------------------------------

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.println("=================================================================");
        System.out.println("   PRÁCTICA 10 - SISTEMAS DISTRIBUIDOS");
        System.out.println("   ALGORITMO DE ELECCIÓN DE COORDINADOR (BULLY ALGORITHM)");
        System.out.println("=================================================================");

        int opcion = -1;
        do {
            System.out.println();
            System.out.println("------------------- MENÚ PRINCIPAL -------------------");
            System.out.println("  1. Escenario P1-P5, falla de P5, detecta P2");
            System.out.println("  2. Escenario personalizado");
            System.out.println("  3. Comparación con N = 3, 5 y 8 procesos");
            System.out.println("  0. Salir");
            System.out.println("------------------------------------------------------");
            opcion = leerEntero(sc, "  Seleccione una opción: ", 0, 3);

            switch (opcion) {
                case 1:
                    escenarioGuia();
                    break;
                case 2:
                    escenarioPersonalizado(sc);
                    break;
                case 3:
                    compararEscenarios();
                    break;
                case 0:
                    System.out.println("  ¡Hasta luego! Práctica finalizada.");
                    break;
                default:
                    break;
            }
        } while (opcion != 0);
        sc.close();
    }

    /** Lee un entero entre min y max, validando la entrada del usuario. */
    private static int leerEntero(Scanner sc, String mensaje, int min, int max) {
        while (true) {
            System.out.print(mensaje);
            String token;
            try {
                token = sc.next().trim();
            } catch (NoSuchElementException e) {
                System.out.println();
                System.out.println("Entrada terminada. El programa finaliza.");
                System.exit(0);
                return -1;
            }
            try {
                int valor = Integer.parseInt(token);
                if (valor >= min && valor <= max) {
                    return valor;
                }
                System.out.println("  Valor fuera de rango (" + min + " a " + max + "). Intente de nuevo.");
            } catch (NumberFormatException e) {
                System.out.println("  Entrada no válida: escriba un número entero.");
            }
        }
    }

    // ------------------------------------------------------------------
    //  Opción 1: escenario exacto de la guía de la práctica
    // ------------------------------------------------------------------

    private static void escenarioGuia() {
        System.out.println();
        System.out.println("############## ESCENARIO DE LA GUÍA (P1 - P5) ##############");
        SimuladorBully sim = new SimuladorBully();

        // Parte 2 de la guía: lista de procesos P1..P5, coordinador inicial P5
        sim.crearProcesos(5);
        sim.mostrarEstado("ESTADO INICIAL (coordinador definido: P5)", sim.obtenerProceso(5));

        // Parte 3 de la guía: se desactiva el proceso coordinador (P5)
        System.out.println();
        System.out.println(">>> Se SIMULA LA FALLA del coordinador P5 (se desactiva) <<<");
        sim.obtenerProceso(5).desactivar();
        sim.mostrarEstado("ESTADO TRAS LA FALLA (el sistema queda SIN coordinador)", null);

        // P2 detecta la falla y se ejecuta el procedimiento de elección
        sim.detectarFalla(sim.obtenerProceso(2), sim.obtenerProceso(5));

        // Parte 4 de la guía: análisis de resultados
        sim.mostrarEstado("ESTADO FINAL (nuevo coordinador electo)", sim.getGanador());
        sim.mostrarResumen();
    }

    // ------------------------------------------------------------------
    //  Opción 2: escenario personalizado
    // ------------------------------------------------------------------

    private static void escenarioPersonalizado(Scanner sc) {
        System.out.println();
        System.out.println("############### ESCENARIO PERSONALIZADO ###############");
        int n = leerEntero(sc, "  Número de procesos (2 a 10): ", 2, 10);

        SimuladorBully sim = new SimuladorBully();
        sim.crearProcesos(n);
        sim.mostrarEstado("ESTADO INICIAL (coordinador: proceso de mayor ID)", sim.mayorActivo());

        System.out.print("  IDs de los procesos que FALLAN (separados por coma, ej. 5 o 4,5): ");
        String linea = sc.next().trim();
        String[] tokens = linea.split(",");
        for (int i = 0; i < tokens.length; i++) {
            try {
                int id = Integer.parseInt(tokens[i].trim());
                Proceso p = sim.obtenerProceso(id);
                if (p != null) {
                    p.desactivar();
                } else {
                    System.out.println("  (P" + id + " no existe y se ignora)");
                }
            } catch (NumberFormatException e) {
                System.out.println("  (\"" + tokens[i] + "\" no es un ID válido y se ignora)");
            }
        }

        // El detector intenta comunicarse con el proceso caído de mayor ID
        Proceso caido = null;
        for (Proceso p : sim.procesos) {
            if (!p.isActivo() && (caido == null || p.getId() > caido.getId())) {
                caido = p;
            }
        }
        if (caido == null) {
            System.out.println("  No se desactivó ningún proceso: no hay falla que detectar.");
            return;
        }
        if (sim.mayorActivo() == null) {
            System.out.println("  TODOS los procesos cayeron: no es posible elegir coordinador.");
            return;
        }

        sim.mostrarEstado("ESTADO TRAS LA FALLA (el sistema queda SIN coordinador)", null);

        int idDetector = 0;
        boolean activo = false;
        while (!activo) {
            idDetector = leerEntero(sc, "  ID del proceso que DETECTA la falla: ", 1, n);
            activo = sim.obtenerProceso(idDetector).isActivo();
            if (!activo) {
                System.out.println("  Ese proceso está caído: elija un proceso ACTIVO.");
            }
        }

        sim.detectarFalla(sim.obtenerProceso(idDetector), caido);
        sim.mostrarEstado("ESTADO FINAL (nuevo coordinador electo)", sim.getGanador());
        sim.mostrarResumen();
    }

    // ------------------------------------------------------------------
    //  Opción 3: comparación con diferente número de procesos
    // ------------------------------------------------------------------

    private static void compararEscenarios() {
        System.out.println();
        System.out.println("########## COMPARACIÓN CON DIFERENTE NÚMERO DE PROCESOS ##########");
        System.out.println("En cada caso cae el coordinador (proceso de mayor ID) y lo detecta P2.");
        System.out.println();

        int[] tamanos = {3, 5, 8};
        String formato = "  %-3s | %-8s | %-4s | %-6s | %-6s | %-5s | %-5s | %-6s%n";
        System.out.printf(formato, "N", "ELECTION", "OK", "COORD.", "VERIF.", "TOTAL", "Coord", "ms");
        System.out.println("  -----+----------+------+--------+--------+-------+-------+-------");
        for (int i = 0; i < tamanos.length; i++) {
            int n = tamanos[i];
            SimuladorBully sim = new SimuladorBully();
            sim.setVerbose(false);              // modo silencioso: solo estadísticas
            sim.crearProcesos(n);
            Proceso coordinador = sim.obtenerProceso(n);
            coordinador.desactivar();           // falla el coordinador
            sim.detectarFalla(sim.obtenerProceso(2), coordinador);
            System.out.printf("  %-3d | %-8d | %-4d | %-6d | %-6d | %-5d | %-5s | %-6d%n",
                    Integer.valueOf(n),
                    Integer.valueOf(sim.getMensajesElection()),
                    Integer.valueOf(sim.getMensajesOk()),
                    Integer.valueOf(sim.getMensajesCoordinator()),
                    Integer.valueOf(sim.getMensajesVerificacion()),
                    Integer.valueOf(sim.getTotalMensajes()),
                    String.valueOf(sim.getGanador()),
                    Long.valueOf(sim.getTiempoConvergenciaMs()));
        }
        System.out.println();
        System.out.println("  CONCLUSIÓN: al aumentar el número de procesos (N), la cantidad de");
        System.out.println("  mensajes intercambiados crece de forma aproximadamente lineal");
        System.out.println("  (en este escenario, unos 3N - 6 mensajes de elección), por lo que el");
        System.out.println("  Algoritmo Bully genera mucho tráfico de comunicación en sistemas");
        System.out.println("  con muchos nodos.");
    }
} 