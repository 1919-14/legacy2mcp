# Message queues adapter (`type: queue`)

Peeks at and, when allowed, publishes to configured RabbitMQ, IBM MQ, Kafka, Amazon SQS and MSMQ queues.

Read-only by default: anything that can change the backend stays hidden unless the config sets `allow_write_operations: true`, and every call is audit-logged.

## Files

| File | What it is |
| --- | --- |
| [`adapter.py`](adapter.py) | the adapter: discovers tools and runs calls |
| [`settings.py`](settings.py) | its config model (what's allowed under `config:`), re-exported from `legacy2mcp.config` |

## Tests

In [`tests/adapters/queue/`](../../../../tests/adapters/queue/):

- [`test_queue_adapter.py`](../../../../tests/adapters/queue/test_queue_adapter.py)
- [`test_queue_adapter_ibmmq.py`](../../../../tests/adapters/queue/test_queue_adapter_ibmmq.py)
- [`test_queue_adapter_ibmmq_live.py`](../../../../tests/adapters/queue/test_queue_adapter_ibmmq_live.py)
- [`test_queue_adapter_kafka.py`](../../../../tests/adapters/queue/test_queue_adapter_kafka.py)
- [`test_queue_adapter_kafka_live.py`](../../../../tests/adapters/queue/test_queue_adapter_kafka_live.py)
- [`test_queue_adapter_live.py`](../../../../tests/adapters/queue/test_queue_adapter_live.py)
- [`test_queue_adapter_msmq.py`](../../../../tests/adapters/queue/test_queue_adapter_msmq.py)
- [`test_queue_adapter_msmq_live.py`](../../../../tests/adapters/queue/test_queue_adapter_msmq_live.py)
- [`test_queue_adapter_sqs.py`](../../../../tests/adapters/queue/test_queue_adapter_sqs.py)

## Example configs

- [`examples/queue/`](../../../../examples/queue/)
- [`examples/ibmmq/`](../../../../examples/ibmmq/)
- [`examples/kafka/`](../../../../examples/kafka/)
- [`examples/sqs/`](../../../../examples/sqs/)
- [`examples/msmq/`](../../../../examples/msmq/)

## Docs

- Setup: [Point it at a RabbitMQ queue](../../../../docs/configuration.md#point-it-at-a-rabbitmq-queue)
- Setup: [Point it at an IBM MQ queue](../../../../docs/configuration.md#point-it-at-an-ibm-mq-queue)
- Setup: [Point it at a Kafka topic](../../../../docs/configuration.md#point-it-at-a-kafka-topic)
- Setup: [Point it at an Amazon SQS queue](../../../../docs/configuration.md#point-it-at-an-amazon-sqs-queue)
- Setup: [Point it at a Microsoft Message Queuing (MSMQ) queue](../../../../docs/configuration.md#point-it-at-a-microsoft-message-queuing-msmq-queue)
- Security: [Queue adapter (RabbitMQ)](../../../../docs/security.md#queue-adapter-rabbitmq)
- Security: [Queue adapter (IBM MQ)](../../../../docs/security.md#queue-adapter-ibm-mq)
- Security: [Queue adapter (Kafka)](../../../../docs/security.md#queue-adapter-kafka)
- Security: [Queue adapter (Amazon SQS)](../../../../docs/security.md#queue-adapter-amazon-sqs)
- Security: [Queue adapter (MSMQ)](../../../../docs/security.md#queue-adapter-msmq)
- Adding or changing an adapter: [docs/adding-an-adapter.md](../../../../docs/adding-an-adapter.md)
