"""Carrier → AgCloud MQTT publisher (runs on carrier RPi or in integration tests)."""
from __future__ import annotations

import json

import paho.mqtt.client as mqtt


class CarrierPublisher:
    def __init__(self, host: str, port: int = 1883, topic_prefix: str = "robogreeno/carrier"):
        self._prefix = topic_prefix
        self._client = mqtt.Client()
        self._client.connect(host, port)
        self._client.loop_start()

    def publish_telemetry(self, carrier_id: str, payload: dict) -> None:
        self._client.publish(f"{self._prefix}/{carrier_id}/telemetry", json.dumps(payload), qos=1)

    def publish_dump_header(self, carrier_id: str, header: dict) -> None:
        self._client.publish(f"{self._prefix}/{carrier_id}/dump", json.dumps(header), qos=1)

    def close(self) -> None:
        self._client.loop_stop()
        self._client.disconnect()
