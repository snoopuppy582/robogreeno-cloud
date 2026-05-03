# Tutorial 2 — Add a DTN Algorithm

This tutorial walks through adding **MaxProp** as a fourth routing option.
The same steps apply to any new algorithm.

## Step 1 — Create the module

```python
# simulator/dtn/maxprop.py
from __future__ import annotations
from collections import defaultdict
from .base import DTNRouter


class MaxPropRouter(DTNRouter):
    """
    MaxProp: prioritise forwarding messages whose destinations have been
    least frequently delivered to (approximated by encounter count).
    """

    def __init__(self):
        self._encounter_count: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))

    def on_contact(self, agent_a, agent_b, tick: int) -> None:
        a, b = agent_a.id, agent_b.id
        self._encounter_count[a][b] += 1
        self._encounter_count[b][a] += 1

        # Forward messages sorted by ascending encounter count for their destination
        b_ids = {m["id"] for m in agent_b.message_buffer}
        candidates = [m for m in agent_a.message_buffer if m["id"] not in b_ids]
        candidates.sort(key=lambda m: self._encounter_count[b].get(m.get("dest", ""), 0))

        for msg in candidates:
            agent_b.message_buffer.append(dict(msg))
```

## Step 2 — Register it

In `simulator/__main__.py`, add one line to `_ROUTERS`:

```python
from .dtn.maxprop import MaxPropRouter

_ROUTERS = {
    "epidemic":       lambda cfg: EpidemicRouter(),
    "prophet":        lambda cfg: PRoPHETRouter(),
    "spray_and_wait": lambda cfg: SprayAndWaitRouter(...),
    "maxprop":        lambda cfg: MaxPropRouter(),   # ← add this
}
```

## Step 3 — Use it

```yaml
# simulator/config/default.yaml
dtn:
  algorithm: maxprop
```

## Step 4 — Write tests

Add to `tests/test_dtn.py`:

```python
from simulator.dtn.maxprop import MaxPropRouter

def test_maxprop_forwards_on_contact():
    a, b = _spider("A"), _spider("B")
    a.message_buffer.append({"id": "m1", "dest": "server"})
    MaxPropRouter().on_contact(a, b, tick=0)
    assert any(m["id"] == "m1" for m in b.message_buffer)
```

Run `pytest tests/test_dtn.py` to verify.
