"""Kafka producer of KafkaBridge.lf, on an asyncio loop in a thread.

The LF reactions never block on the network: publish() queues. Without a broker (offline runs) the
bus logs once and does nothing. Settings from the environment (docker-compose.yml).
"""

import asyncio
import collections
import json
import logging
import os
import threading

log = logging.getLogger("kafka_bridge")
# "Topic ... not found in cluster metadata" at the first message of each topic (Kafka creates it then): noise in
# the frost-ext log the students read
logging.getLogger("aiokafka.cluster").setLevel(logging.CRITICAL)


def _env(name, default):
    return os.environ.get(name, default)


async def _reachable(host: str, port: int) -> bool:
    try:
        _, w = await asyncio.wait_for(asyncio.open_connection(host, port), 2)
        w.close()
        return True
    except (OSError, asyncio.TimeoutError):
        return False


def _delivered(future, topic):
    if not future.cancelled() and future.exception() is not None:
        log.error("Kafka delivery to %s failed: %r", topic, future.exception())


class Bus:
    def __init__(self):
        self.kafka = None
        self._out = collections.deque()      # (topic, value)
        self._wake = None
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._loop.run_forever, name="kafka_bridge", daemon=True)

    # --- reactor side -----------------------------------------------------------------------------

    def start(self) -> bool:
        """True if publishing on Kafka."""
        self._thread.start()
        asyncio.run_coroutine_threadsafe(self._start(), self._loop).result()
        return self.kafka is not None

    def publish(self, topic: str, value: str):
        if self.kafka is not None:
            self._out.append((topic, value))
            self._loop.call_soon_threadsafe(self._wake.set)

    def stop(self):
        if self._thread.is_alive():
            asyncio.run_coroutine_threadsafe(self._stop(), self._loop).result(10)
            self._loop.call_soon_threadsafe(self._loop.stop)

    # --- loop side --------------------------------------------------------------------------------

    async def _start(self):
        from aiokafka import AIOKafkaProducer
        servers = _env("KAFKA_BOOTSTRAP_SERVERS", "localhost:9093")
        host, _, port = servers.split(",")[0].rpartition(":")
        if await _reachable(host, int(port)):
            producer = AIOKafkaProducer(
                bootstrap_servers=servers,
                security_protocol=_env("KAFKA_SECURITY_PROTOCOL", "SASL_PLAINTEXT"),
                sasl_mechanism=_env("KAFKA_SASL_MECHANISM", "SCRAM-SHA-512"),
                sasl_plain_username=_env("KAFKA_CLIENT_USER", ""),
                sasl_plain_password=_env("KAFKA_CLIENT_PASSWORD", ""))
            try:
                await producer.start()
                self.kafka = producer
                self._wake = asyncio.Event()
                asyncio.ensure_future(self._sender())
            except Exception as e:
                await producer.stop()
                log.warning("Kafka at %s refused the producer, not publishing: %r", servers, e)
        else:
            log.warning("Kafka not reachable at %s, not publishing", servers)


    async def _sender(self):
        # one coroutine sends in order (per topic order matters: FIFO slots, twin commands)
        while True:
            await self._wake.wait()
            self._wake.clear()
            while self._out:
                topic, value = self._out.popleft()
                try:   # send() only queues: the delivery is checked by _delivered
                    sent = await self.kafka.send(topic, value.encode("utf-8"))
                    sent.add_done_callback(lambda f, t=topic: _delivered(f, t))
                except Exception as e:  # keep the bridge alive, the next message may go through
                    log.error("Kafka send to %s failed: %r", topic, e)


    async def _stop(self):
        if self.kafka is not None:
            while self._out:  # flush what the run produced last
                await asyncio.sleep(0.05)
            await self.kafka.stop()
            self.kafka = None
