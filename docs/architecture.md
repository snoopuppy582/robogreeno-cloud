# Architecture

## System context

```
Small spiders (RPi + sensors)
        │  BLE  (application protocol TBD — see comms/protocol/)
        ▼
Carrier spiders (larger battery + storage)
        │  Wi-Fi  ← bulk image/data dump when in range
        │  BLE    ← telemetry + carrier-call forwarding
        ▼
    MQTT broker (Mosquitto)
        │
    AgCloud Kafka pipeline  (see ../AgCloud/)
        │
    PostgreSQL + MinIO + ML services
```

## Simulation architecture

The simulator is a discrete-time, event-driven model. One call to `World.step()` advances time by one tick.

```
World.step()
  ├── _move_agents()       random walk along greenhouse graph edges
  ├── _accumulate_data()   stochastic data growth per spider (hotspot multiplier)
  ├── _run_ble_exchanges()  for every pair in BLE range → router.on_contact()
  ├── _run_wifi_dumps()    carrier pulls all data from in-range spiders above 60% SD
  ├── _drain_battery()     flat cost per tick for movement
  └── metrics.record()
```

## DTN routing

All algorithms implement `DTNRouter.on_contact(agent_a, agent_b, tick)`.
The interface is intentionally minimal: the router sees two agents and may mutate their
`message_buffer` lists. Agents carry their own state; the router carries algorithm state
(e.g. PRoPHET's delivery-probability table).

| Algorithm | Strategy | Tradeoff |
|---|---|---|
| Epidemic | Flood on every contact | Max delivery ratio, high buffer cost |
| Spray-and-Wait | L copies, binary split | Bounded replication, slower convergence |
| PRoPHET | Forward to peer with higher P(dest) | Efficient but needs encounter history |

## Communication layers

| Layer | Technology | Owner |
|---|---|---|
| Physical transport | BLE / Wi-Fi | Embedded team |
| Application protocol | `comms/protocol/messages.py` | Cloud team (this repo) |
| Carrier → server | MQTT (`comms/mqtt_carrier/`) | Cloud team |

`BLETransport` in `comms/ble_sim/transport.py` is the interface boundary.
The simulator uses `InMemoryBLE`; the Embedded team provides the RPi implementation.

## Storage on spiders

Spider SD card usage is managed by `storage/eviction/`.
Two policies are provided: `LRUEviction` (evict oldest) and `PriorityEviction`
(evict old data from healthy spiders first — they can re-collect it).
Both implement `EvictionPolicy.evict(items, free_bytes) → items_to_delete`.

## AgCloud integration

`server/` will contain the continuation of the AgCloud server from the previous bootcamp.
The integration point is the MQTT topic `robogreeno/carrier/{id}/dump` consumed by
a Kafka Connect source connector (same pattern as `AgCloud/mqtt_and_kafka/`).
