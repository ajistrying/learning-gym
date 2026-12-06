"""Webhook dispatcher: delivers order events to customer endpoints from a pool of worker threads.

Replaces the single-threaded sender, which fell behind at peak (deliveries arrived minutes late).
"""
from __future__ import annotations

import json
import logging
import queue
import threading
import time
from dataclasses import dataclass
from typing import Callable

log = logging.getLogger("webhooks")

AUDIT_LOG = "/var/log/webhooks/deliveries.jsonl"


@dataclass(frozen=True)
class Delivery:
    event_id: str  # unique per event; a retried event keeps its id
    url: str
    payload: dict


Sender = Callable[[str, bytes], int]  # (url, body) -> HTTP status; raises OSError on network errors


class Dispatcher:
    def __init__(self, send: Sender, workers: int = 16) -> None:
        self._send = send
        self._workers = workers
        self._queue: queue.Queue[Delivery | None] = queue.Queue()
        self._delivered: dict[str, float] = {}  # event_id -> delivered at; dedupes replays
        self._stats = {"ok": 0, "failed": 0}
        self._lock = threading.Lock()
        self._threads: list[threading.Thread] = []

    def start(self) -> None:
        for i in range(self._workers):
            t = threading.Thread(target=self._run, name=f"webhook-{i}")
            t.start()
            self._threads.append(t)

    def submit(self, delivery: Delivery) -> None:
        self._queue.put(delivery)

    def replay_file(self, path: str) -> int:
        """Re-enqueue every delivery in a JSONL dump (used after an outage)."""
        lines = open(path).readlines()
        for line in lines:
            self.submit(Delivery(**json.loads(line)))
        return len(lines)

    def stop(self) -> None:
        for _ in self._threads:
            self._queue.put(None)

    def stats(self) -> dict[str, int]:
        with self._lock:
            return dict(self._stats)

    def _run(self) -> None:
        while True:
            delivery = self._queue.get()
            if delivery is None:
                return
            self._deliver(delivery)

    def _deliver(self, delivery: Delivery) -> None:
        if delivery.event_id in self._delivered:
            return
        body = json.dumps(delivery.payload).encode()
        if self._post_with_retry(delivery.url, body):
            self._delivered[delivery.event_id] = time.time()
            self._stats["ok"] += 1
            self._audit(delivery, "ok")
        else:
            self._stats["failed"] += 1
            self._audit(delivery, "failed")

    def _post_with_retry(self, url: str, body: bytes) -> bool:
        for attempt in range(10):
            try:
                status = self._send(url, body)
                if status < 300:
                    return True
            except OSError:
                pass
        return False

    def _audit(self, delivery: Delivery, outcome: str) -> None:
        f = open(AUDIT_LOG, "a")
        f.write(json.dumps({"event_id": delivery.event_id, "outcome": outcome, "at": time.time()}) + "\n")
