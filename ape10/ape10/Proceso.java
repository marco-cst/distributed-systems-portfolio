/**
 * Representa un proceso de un sistema distribuido.
 * Cada proceso tiene un ID único y un estado (activo / inactivo).
 */
public class Proceso {

    private final int id;        // ID único del proceso
    private boolean activo;      // Estado: true = activo, false = caído (inactivo)

    /** Crea un proceso activo con el ID indicado. */
    public Proceso(int id) {
        this.id = id;
        this.activo = true;
    }

    /** Devuelve el ID único del proceso. */
    public int getId() {
        return id;
    }

    /** Indica si el proceso está activo o caído. */
    public boolean isActivo() {
        return activo;
    }

    /** Simula la caída (falla) del proceso. */
    public void desactivar() {
        this.activo = false;
    }

    /** Reactiva el proceso. */
    public void activar() {
        this.activo = true;
    }

    /**
     * Función para enviar mensajes: El mensaje se envía siempre, pero solo lo RECIBE
     * el destino si está activo.
     * Devuelve true si el destino lo recibió, false si está caído.
     */
    public boolean enviarMensaje(String tipo, Proceso destino) {
        return destino.isActivo();
    }

    @Override
    public String toString() {
        return "P" + id;
    }
} 