import os, random
from shared.clients.kafka import make_consumer, make_producer, produce_json, consume_loop
from shared.schemas.topics import SEP_TOPIC, MOD_TOPIC
from shared.schemas.events import SeparatedEvent, ModulationPrediction

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:19092")
LABELS = ["BPSK","QPSK","8PSK","16QAM","FM","AM"]

def handle(payload):
    ev = SeparatedEvent(**payload)
    # placeholder inference: random label
    lab = random.choice(LABELS)
    conf = random.random()
    out = ModulationPrediction(
        event_id = ev.event_id,
        device_id = ev.device_id,
        ts_ms = ev.ts_ms,
        modulation = lab,
        confidence = conf,
        probs = {lab: conf},
        embedding = None,
        meta = ev.meta
    )
    produce_json(p, MOD_TOPIC, ev.device_id, out.model_dump())
    print("modulated", ev.event_id, lab, conf)

if __name__ == "__main__":
    c = make_consumer(BOOTSTRAP, "mod-classifier", SEP_TOPIC)
    p = make_producer(BOOTSTRAP)
    consume_loop(c, handle)