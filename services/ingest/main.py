import os, uuid, time, random
import numpy as np
from shared.clients.kafka import make_producer, produce_json
from shared.schemas.events import IQRawEvent
from shared.schemas.topics import RAW_TOPIC

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:19092")

def gen_iq(n=2048):
    # placeholder for actual IQ generation (mod + interference)
    t = np.arange(n)
    i = np.sin(2*np.pi*0.01*t) + 0.05*np.random.randn(n)
    q = np.cos(2*np.pi*0.01*t) + 0.05*np.random.randn(n)
    return [[float(i[k]), float(q[k])] for k in range(n)]

if __name__ == "__main__":
    p = make_producer(BOOTSTRAP)
    while True:
        ev = IQRawEvent(
            event_id=str(uuid.uuid4()),
            device_id=f"dev-{random.randint(1,3)}",
            sample_rate_hz=1_000_000,
            center_freq_hz=915e6,
            iq=gen_iq(),
            meta={"source": "sim"}
        )
        produce_json(p, RAW_TOPIC, ev.event_id, ev.model_dump())
        print("published", ev.event_id)
        time.sleep(0.5)