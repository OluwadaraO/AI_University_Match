import logging
import time

from copy import deepcopy
from threading import RLock
from typing import Generic, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


class TTLCache(Generic[T]):

    def __init__(
        self,
        ttl_seconds: int = 86400,
        max_entries: int = 200,
    ):
        self.ttl_seconds = ttl_seconds
        self.max_entries = max_entries
        self._entries: dict = {}
        self._lock = RLock()

    def get(self, key: tuple) -> T | None:

        with self._lock:

            entry = self._entries.get(key)

            if entry is None:
                return None

            expires_at, value = entry

            if time.monotonic() >= expires_at:
                del self._entries[key]
                return None

            return deepcopy(value)

    def set(self, key: tuple, value: T):

        with self._lock:

            now = time.monotonic()

            expired_keys = [
                entry_key
                for entry_key, (expires_at, _) 
                in self._entries.items()
                if expires_at <= now
            ]

            for entry_key in expired_keys:
                del self._entries[entry_key]

            if (
                key not in self._entries
                and len(self._entries) >= self.max_entries
            ):
                oldest_key = min(
                    self._entries,
                    key=lambda k: self._entries[k][0],
                )

                del self._entries[oldest_key]

            self._entries[key] = (
                now + self.ttl_seconds,
                deepcopy(value),
            )

    def clear(self):

        with self._lock:
            self._entries.clear()

    def __len__(self):

        with self._lock:
            return len(self._entries)