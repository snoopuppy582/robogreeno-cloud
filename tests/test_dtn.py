from simulator.core.greenhouse import Node
from simulator.core.spider import Spider
from simulator.dtn.epidemic import EpidemicRouter
from simulator.dtn.prophet import PRoPHETRouter
from simulator.dtn.spray_and_wait import SprayAndWaitRouter


def _spider(id_: str) -> Spider:
    return Spider(id=id_, node=Node(id="n0", x=0, y=0), storage_capacity=1_000_000)


def test_epidemic_propagates_both_ways():
    a, b = _spider("A"), _spider("B")
    a.message_buffer.append({"id": "m1", "dest": "server"})
    b.message_buffer.append({"id": "m2", "dest": "server"})
    EpidemicRouter().on_contact(a, b, tick=0)
    assert any(m["id"] == "m1" for m in b.message_buffer)
    assert any(m["id"] == "m2" for m in a.message_buffer)


def test_epidemic_no_duplicates():
    a, b = _spider("A"), _spider("B")
    msg = {"id": "m1", "dest": "server"}
    a.message_buffer.append(msg)
    b.message_buffer.append(dict(msg))
    EpidemicRouter().on_contact(a, b, tick=0)
    assert sum(1 for m in b.message_buffer if m["id"] == "m1") == 1


def test_spray_and_wait_halves_copies():
    a, b = _spider("A"), _spider("B")
    a.message_buffer.append({"id": "m1", "dest": "server", "copies_left": 4})
    SprayAndWaitRouter(copies=4).on_contact(a, b, tick=0)
    assert any(m["id"] == "m1" for m in b.message_buffer)
    assert a.message_buffer[0]["copies_left"] == 2
    assert b.message_buffer[0]["copies_left"] == 2


def test_spray_and_wait_no_forward_when_one_copy():
    a, b = _spider("A"), _spider("B")
    a.message_buffer.append({"id": "m1", "dest": "server", "copies_left": 1})
    SprayAndWaitRouter().on_contact(a, b, tick=0)
    assert not b.message_buffer


def test_prophet_updates_probability():
    a, b = _spider("A"), _spider("B")
    router = PRoPHETRouter()
    router.on_contact(a, b, tick=0)
    assert router._p["A"]["B"] > 0
    assert router._p["B"]["A"] > 0


def test_prophet_forwards_to_better_peer():
    a, b = _spider("A"), _spider("B")
    router = PRoPHETRouter()
    # Manually set B as very likely to reach "server"
    router._p["B"]["server"] = 0.9
    router._p["A"]["server"] = 0.1
    a.message_buffer.append({"id": "m1", "dest": "server"})
    router.on_contact(a, b, tick=0)
    assert any(m["id"] == "m1" for m in b.message_buffer)
