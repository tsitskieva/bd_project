from __future__ import annotations

import json
from pathlib import Path
from kafka import KafkaConsumer

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / 'data' / 'lake' / 'bronze_stream' / 'kafka_market_events.jsonl'
TOPIC = 'webtech_market_events'


def main(max_messages: int = 500, bootstrap_servers: str = 'localhost:9092') -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=bootstrap_servers,
        auto_offset_reset='earliest',
        enable_auto_commit=True,
        group_id='webtech-market-consumer',
        value_deserializer=lambda x: json.loads(x.decode('utf-8')),
        consumer_timeout_ms=8000,
    )
    count = 0
    with OUT_PATH.open('a', encoding='utf-8') as f:
        for message in consumer:
            f.write(json.dumps(message.value, ensure_ascii=False) + '\n')
            count += 1
            if count >= max_messages:
                break
    consumer.close()
    print(f'Сохранено Kafka-событий в bronze_stream: {count}')


if __name__ == '__main__':
    main()
