import os
import numpy as np
import redis
from shared.clients.kafka import make_consumer, make_producer, produce_json, consume_loop
from shared.schemas.topics import RAW_TOPIC, FEAT_TOPIC
from shared.schemas.events import IQRawEvent, FeatureEvent

BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "localhost:19092")
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6380/0")

r = redis.Redis.from_url(REDIS_URL, decode_responses=True)

def extract_features(iq):
    arr = np.array(iq, dtype=np.float32)
    i = arr[:, 0]
    q = arr[:, 1]
    mag = np.sqrt(i**2 + q**2)
    return {
        "mag_mean": float(mag.mean()),
        "mag_std": float(mag.std()),
        "i_mean": float(i.mean()),
        "q_mean": float(q.mean()),
        "energy": float((i**2 + q**2).mean())
    }

def handle(payload):
    raw = IQRawEvent(**payload)
    feats = extract_features(raw.iq)
    out = FeatureEvent(
        event_id = raw.event_id,
        device_id = raw.device_id,
        ts_ms = raw.ts_ms,
        features = feats, 
        meta = raw.meta
    )

    print("feats:", feats, "len:", len(feats), "types:", {k: type(v) for k,v in feats.items()})
    if not feats:
        print("WARNING: empty feats for", raw.event_id)
        return

    #cache latest features per device
    key = f"latest:features:{raw.device_id}"
    flat = []
    for k, v in feats.items():
        flat.extend([k, str(v)])
    r.execute_command("HSET", key, *flat)
    produce_json(p, FEAT_TOPIC, raw.device_id, out.model_dump())
    print("features", raw.event_id)

if __name__ == "__main__":
    c = make_consumer(BOOTSTRAP, "feature-extractor", RAW_TOPIC)
    p = make_producer(BOOTSTRAP)
    consume_loop(c, handle)

