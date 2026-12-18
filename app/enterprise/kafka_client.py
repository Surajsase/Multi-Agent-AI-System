import json
import asyncio
from config import settings

FAIL_SAFE_MODE = True

class KafkaEventBus:
    """Enterprise Kafka Event Bus for asynchronous microservice communication."""
    
    def __init__(self):
        self.bootstrap_servers = getattr(settings, "KAFKA_BROKER_URL", "localhost:9092")
        self.producer = None
        
    async def connect(self):
        if FAIL_SAFE_MODE:
            return
        try:
            from aiokafka import AIOKafkaProducer
            self.producer = AIOKafkaProducer(bootstrap_servers=self.bootstrap_servers)
            await self.producer.start()
        except ImportError:
            print("Warning: aiokafka not installed.")
        except Exception as e:
            print(f"Warning: Failed to connect to Kafka at {self.bootstrap_servers}: {e}")

    async def emit_event(self, topic: str, event_type: str, payload: dict):
        """Publish a structured event to a Kafka topic."""
        event = {
            "event_type": event_type,
            "data": payload
        }
        event_bytes = json.dumps(event).encode('utf-8')
        
        if FAIL_SAFE_MODE or not self.producer:
            # Dev-mode: Print to console instead of crashing
            print(f"[KAFKA FAKE BUS] Topic: {topic} | Event: {event_type} | Data: {str(payload)[:100]}...")
            return
            
        try:
            await self.producer.send_and_wait(topic, event_bytes)
        except Exception as e:
            print(f"Failed to publish to Kafka: {e}")

    async def disconnect(self):
        if self.producer:
            await self.producer.stop()

event_bus = KafkaEventBus()
