from confluent_kafka import Producer, Consumer, KafkaError
import json
from app.core.config import settings

def delivery_report(err, msg):
    if err is not None:
        print(f"Message delivery failed: {err}")
    else:
        print(f"Message delivered to {msg.topic()} [{msg.partition()}]")

class KafkaService:
    def __init__(self):
        self.producer = Producer({'bootstrap.servers': settings.KAFKA_BOOTSTRAP_SERVERS})
        self.consumer = Consumer({
            'bootstrap.servers': settings.KAFKA_BOOTSTRAP_SERVERS,
            'group.id': 'trading_group',
            'auto.offset.reset': 'earliest'
        })
        self.consumer.subscribe([settings.KAFKA_TOPIC])

    def produce(self, message: dict):
        self.producer.produce(
            settings.KAFKA_TOPIC,
            json.dumps(message).encode('utf-8'),
            callback=delivery_report
        )
        self.producer.poll(0)
    
    def flush(self):
        self.producer.flush()

    def consume(self):
        msg = self.consumer.poll(1.0)
        if msg is None:
            return None
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                return None
            else:
                print(f"Consumer error: {msg.error()}")
                return None
        
        return json.loads(msg.value().decode('utf-8'))
