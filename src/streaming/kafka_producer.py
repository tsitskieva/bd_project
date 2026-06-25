from __future__ import annotations

import json
import time
from pathlib import Path
import pandas as pd
from kafka import KafkaProducer

ROOT = Path(__file__).resolve().parents[2]
RAW_EVENTS_PATH = ROOT / 'data' / 'raw' / 'web_tech_market_raw.csv'
TOPIC = 'webtech_market_events'


def main(limit: int = 500, bootstrap_servers: str = 'localhost:9092') -> None:
    df = pd.read_csv(RAW_EVENTS_PATH).tail(limit)
    producer = KafkaProducer(
        bootstrap_servers=bootstrap_servers,
        value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode('utf-8'),
        key_serializer=lambda v: str(v).encode('utf-8'),
    )
    for _, row in df.iterrows():
        event = row.to_dict()
        key = f"{event['region']}::{event['technology']}::{event['date']}"
        producer.send(TOPIC, key=key, value=event)
        time.sleep(0.01)
    producer.flush()
    producer.close()
    print(f'Отправлено событий в Kafka topic {TOPIC}: {len(df)}')


if __name__ == '__main__':
    main()
