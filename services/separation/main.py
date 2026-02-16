import os
import numpy as np
from sklearn.decomposition import FastICA
from shared.clients.kafka import make_consumer, make_producer, produce_json, consume_loop
from shared.schemas.topics import RAW_TOPIC, SEP_TOPIC
from shared.schemas.events import IQRawEvent, SeparatedEvent

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:19092")

def separate_sources(iq):
    arr = np.array(iq, dtype=np.float32)
    ica = FastICA(n_components=2, random_state=0, max_iter=500)
    S = ica.fit_transform(arr)
    # Create two "sources" as IQ pairs with Q=0 placeholder (upgrade late
    src1 = [[float(S[k,0]), 0.0] for k in range(S.shape[0])]
    src2 = [[float(S[k,1]), 0.0] for k in range(S.shape[0])]
    return [src1, src2], {"ica_iter": float(getattr(ica, "n_iter_", 0))}

def handle(payload):
    raw = IQRawEvent(**payload)
    sources, q = separate_sources(raw.iq)
    out = SeparatedEvent(
        event_id = raw.event_id,
        device_id = raw.device_id,
        ts_ms = raw.ts_ms,
        separated_sources = sources,
        sep_quality = q,
        meta = raw.meta
    )
    produce_json(p, SEP_TOPIC, raw.device_id, out.model_dump())
    print("separated", raw.event_id)

if __name__ == "__main__":
    c = make_consumer(BOOTSTRAP, "separator", RAW_TOPIC)
    p = make_producer(BOOTSTRAP)
    consume_loop(c, handle)