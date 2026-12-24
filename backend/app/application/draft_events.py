"""Coalesce committed draft changes. SQLite remains authoritative across processes."""
import asyncio
from contextlib import contextmanager, suppress
from threading import Lock

RECHECK = 0.5
_lock = Lock()
_feeds = {}


class _Feed:
    def __init__(self, loop):
        self.loop = loop
        self.users = 0
        self.queued = False
        self.changed = asyncio.Event()
        self.reading = asyncio.Lock()
        self.expires = 0.0

    def wake(self):
        with _lock:
            self.queued = False
        self.changed.set()

    async def snapshot(self, read):
        # One query per refresh for all tabs on this loop. Install the new
        # event before reading so a concurrent commit cannot be lost.
        async with self.reading:
            if self.changed.is_set() or self.loop.time() >= self.expires:
                self.changed = asyncio.Event()
                self.expires = 0  # A cancelled or failed refresh must not revive the old state.
                self.latest = await asyncio.to_thread(read)
                self.expires = self.loop.time() + RECHECK
            return self.latest, self.changed, self.expires


@contextmanager
def subscribe(key, uid):
    loop = asyncio.get_running_loop()
    index = (key, uid, loop)
    with _lock:
        feed = _feeds.get(index)
        if feed is None:
            _feeds[index] = feed = _Feed(loop)
        feed.users += 1
    feed.changed.set()  # Always re-read after registering, even when joining another tab.
    try:
        yield feed
    finally:
        with _lock:
            feed.users -= 1
            if not feed.users:
                del _feeds[index]


def committed(key):
    with _lock:
        for (target, _, loop), feed in _feeds.items():
            if target == key and not feed.queued:
                feed.queued = True
                with suppress(RuntimeError):  # The ASGI loop may already be closing.
                    loop.call_soon_threadsafe(feed.wake)
