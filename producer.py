from kafka import KafkaProducer
import json

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

urls = ["https://example.com", "https://example.org"]

for url in urls:
    producer.send('scrape-topic', {"url": url})
    print(f"Sent: {url}")

producer.flush()
