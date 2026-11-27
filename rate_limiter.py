"""Rate limiter to limit calls to a maximum per period."""

import asyncio
import time
from collections import deque
from contextlib import asynccontextmanager
from threading import Lock
from typing import Optional


class RateLimiter:
    """A sliding window rate limiter with both sync and async support."""

    def __init__(self, max_calls: int, period: float = 1.0):
        """
        Initialize the rate limiter.

        Args:
            max_calls: Maximum number of calls allowed in the period.
            period: Time period in seconds (default 1 second).
        """
        self.max_calls = max_calls
        self.period = period
        self.calls = deque()
        self._lock = Lock()
        self._async_lock: Optional[asyncio.Lock] = None

    def _get_async_lock(self) -> asyncio.Lock:
        """Get or create the async lock."""
        if self._async_lock is None:
            self._async_lock = asyncio.Lock()
        return self._async_lock

    def _cleanup_old_calls(self, now: float) -> None:
        """Remove timestamps older than the period."""
        while self.calls and self.calls[0] <= now - self.period:
            self.calls.popleft()

    def wait_if_needed(self) -> None:
        """Block until a call can be made without exceeding the rate limit."""
        with self._lock:
            now = time.time()
            self._cleanup_old_calls(now)

            if len(self.calls) >= self.max_calls:
                oldest = self.calls[0]
                wait_time = oldest + self.period - now
                if wait_time > 0:
                    time.sleep(wait_time)
                now = time.time()
                self._cleanup_old_calls(now)

            self.calls.append(now)

    async def wait_if_needed_async(self) -> None:
        """Async version for use with async OpenAI client."""
        async with self._get_async_lock():
            now = time.time()
            self._cleanup_old_calls(now)

            if len(self.calls) >= self.max_calls:
                oldest = self.calls[0]
                wait_time = oldest + self.period - now
                if wait_time > 0:
                    await asyncio.sleep(wait_time)
                now = time.time()
                self._cleanup_old_calls(now)

            self.calls.append(now)

    @asynccontextmanager
    async def limit(self):
        """Context manager for rate-limited async operations."""
        await self.wait_if_needed_async()
        try:
            yield
        finally:
            pass

    def get_current_usage(self) -> int:
        """Return current calls in window without waiting."""
        now = time.time()
        self._cleanup_old_calls(now)
        return len(self.calls)

    def reset(self) -> None:
        """Reset the rate limiter state."""
        with self._lock:
            self.calls.clear()