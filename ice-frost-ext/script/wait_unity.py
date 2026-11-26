"""Waits for ICE Teach (the Unity app) on Kafka, then exits: the frost-ext container runs it before the line.

Why: ICE Teach reads the topics from their END (a new consumer group at every start), so whatever the line
publishes before ICE Teach is connected, ICE Teach never sees.

  1. create the topics the real line does not have (TOPICS). ICE Teach's FrostTwin must find
     ice_data_conveyor_twin already there when it starts;
  2. wait until a consumer group of ICE Teach (name starting with UNITY_GROUP) is "Stable": connected and
     reading;
  3. wait 5 s more (FrostTwin takes its partition just after) and exit.

It never gives up, otherwise the container would end and the line never start: if Kafka is not up yet or
the connection drops, it tries again with a new client.
"""
import asyncio
import logging
import os

from aiokafka.admin import AIOKafkaAdminClient, NewTopic

UNITY_GROUP = "unity-digitalshadow-"
TOPICS = (
    "ice_data_conveyor_twin",   # pallet motion for ICE Teach (src/motore/conveyor_twin.py)
    "ice_data_qc_image",        # quality-control photo, written by ICE Teach
    "fabbrica",                 # the students' events (src/motore/semplice.py)
)

# Groups of earlier ICE Teach runs stay on Kafka and aiokafka cannot read some of them: it logs a traceback.
# Those groups are skipped below, so their tracebacks are only noise.
logging.getLogger("aiokafka").setLevel(logging.CRITICAL)


def log(text):
    print(text, flush=True)


def kafka_admin():
    return AIOKafkaAdminClient(
        bootstrap_servers=os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "localhost:9093"),
        security_protocol="SASL_PLAINTEXT",
        sasl_mechanism="SCRAM-SHA-512",
        sasl_plain_username=os.environ["KAFKA_CLIENT_USER"],
        sasl_plain_password=os.environ["KAFKA_CLIENT_PASSWORD"],
    )


async def create_missing_topics(admin):
    existing = set(await admin.list_topics())
    missing = [topic for topic in TOPICS if topic not in existing]
    if missing:
        # one partition: the messages stay in order
        await admin.create_topics([NewTopic(topic, num_partitions=1, replication_factor=1) for topic in missing])
        log("created topics " + ", ".join(missing))


async def connected_unity_groups(admin):
    """The ICE Teach consumer groups that are reading now (state "Stable")."""
    all_groups = await admin.list_consumer_groups()   # tuples, the group id first
    names = [group[0] for group in all_groups if group[0].startswith(UNITY_GROUP)]
    connected = []
    for name in names:   # one at a time: a group aiokafka cannot read must not hide the others
        try:
            responses = await admin.describe_consumer_groups([name])
        except Exception:
            continue   # an old group from an earlier run: not the ICE Teach of now
        for response in responses:
            for _error, group_id, state, *_rest in response.groups:
                if state == "Stable":
                    connected.append(group_id)
    return connected


async def wait_for_unity(admin):
    await create_missing_topics(admin)
    while True:
        groups = await connected_unity_groups(admin)
        if groups:
            log(f"ICE Teach connected ({', '.join(groups)}), starting the Frost line")
            return
        await asyncio.sleep(2)


async def main():
    log("waiting for ICE Teach (Unity) on Kafka: open it / press Play")
    while True:
        admin = None
        try:
            admin = kafka_admin()
            await admin.start()
            await wait_for_unity(admin)
            await asyncio.sleep(5)   # FrostTwin takes its partition just after its group is Stable
            return
        except Exception as e:
            log(f"Kafka not ready ({type(e).__name__}), retrying")
            await asyncio.sleep(3)
        finally:
            if admin is not None:
                try:
                    await admin.close()
                except Exception:
                    pass


asyncio.run(main())
