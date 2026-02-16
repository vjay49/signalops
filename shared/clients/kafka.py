import json
from confluent_kafka import Producer, Consumer
from typing import Callable

def make_producer(bootstrap: str) -> Producer:
    return Producer({"bootstrap.servers": bootstrap})

def make_consumer(bootstrap: str, group_id: str, topic: str) -> Consumer:
    c = Consumer({
        "bootstrap.servers": bootstrap,
        "group.id": group_id,
        "auto.offset.reset": "earliest",
        "enable.auto.commit": True,
    })
    c.subscribe([topic])
    return c

def produce_json(p: Producer, topic: str, key: str, obj: dict):
    p.produce(topic, key=key, value=json.dumps(obj).encode("utf-8"))
    p.poll(0)

def consume_loop(c: Consumer, handler: Callable[[dict], None]):
    try:
        while True:
            msg = c.poll(timeout=1.0)
            if msg is None:
                continue
            if msg.error():
                continue
            payload = json.loads(msg.value().decode("utf-8"))
            handler(payload)
    finally:
        c.close()