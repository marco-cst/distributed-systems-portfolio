"""Declaración idempotente de exchanges, colas y bindings en RabbitMQ."""

from config import (
    COLA_ALERTAS,
    COLA_FALLIDAS,
    EXCHANGE_ALERTAS,
    EXCHANGE_DLX,
    ROUTING_KEY_FALLIDA,
)


def declarar_topologia(canal) -> None:
    """Crea la topología de alertas con exchange principal y cola de fallidas."""
    canal.exchange_declare(
        exchange=EXCHANGE_ALERTAS,
        exchange_type="topic",
        durable=True,
    )
    canal.exchange_declare(
        exchange=EXCHANGE_DLX,
        exchange_type="direct",
        durable=True,
    )
    canal.queue_declare(
        queue=COLA_ALERTAS,
        durable=True,
        arguments={
            "x-dead-letter-exchange": EXCHANGE_DLX,
            "x-dead-letter-routing-key": ROUTING_KEY_FALLIDA,
        },
    )
    canal.queue_declare(queue=COLA_FALLIDAS, durable=True)
    canal.queue_bind(
        exchange=EXCHANGE_ALERTAS,
        queue=COLA_ALERTAS,
        routing_key="alerta.#",
    )
    canal.queue_bind(
        exchange=EXCHANGE_DLX,
        queue=COLA_FALLIDAS,
        routing_key=ROUTING_KEY_FALLIDA,
    )
