"""
Application-layer message schema for spider ↔ carrier ↔ server communication.

Transport layer (BLE/Wi-Fi/MQTT) is separate — these dataclasses define
what is transmitted, not how. The Embedded team implements the BLE transport;
this module is the shared contract.
"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field


def _uid() -> str:
    return str(uuid.uuid4())


@dataclass
class TelemetryMessage:
    """Small-volume heartbeat sent via BLE DTN (spider → carrier → server)."""
    spider_id: str
    battery: float           # 0.0–1.0
    storage_ratio: float     # 0.0–1.0
    node_id: str
    timestamp: float = field(default_factory=time.time)
    id: str = field(default_factory=_uid)
    dest: str = "server"


@dataclass
class CarrierCallMessage:
    """Broadcast when spider storage > 60%. Forwarded by DTN until a carrier receives it."""
    spider_id: str
    node_id: str
    storage_ratio: float
    timestamp: float = field(default_factory=time.time)
    id: str = field(default_factory=_uid)
    dest: str = "carrier"
    copies_left: int = 4     # Spray-and-Wait copy budget


@dataclass
class DataDumpHeader:
    """Sent over Wi-Fi before the bulk payload to let the carrier pre-allocate."""
    spider_id: str
    carrier_id: str
    payload_bytes: int
    checksum: str = ""
    timestamp: float = field(default_factory=time.time)
    id: str = field(default_factory=_uid)
