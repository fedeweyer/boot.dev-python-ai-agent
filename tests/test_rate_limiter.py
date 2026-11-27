"""Tests for RateLimiter."""

import time

from rate_limiter import RateLimiter


def test_rate_limiter_allows_calls_within_limit():
    """Test that calls within the limit are allowed immediately."""
    limiter = RateLimiter(max_calls=5, period=1.0)

    start = time.time()
    for _ in range(5):
        limiter.wait_if_needed()
    elapsed = time.time() - start

    # Should be fast since we're within the limit
    assert elapsed < 0.5


def test_rate_limiter_blocks_excess_calls():
    """Test that calls exceeding the limit are blocked."""
    limiter = RateLimiter(max_calls=2, period=1.0)

    # Use up the limit
    limiter.wait_if_needed()
    limiter.wait_if_needed()

    # Third call should block
    start = time.time()
    limiter.wait_if_needed()
    elapsed = time.time() - start

    # Should wait approximately 1 second
    assert elapsed >= 0.8


def test_rate_limiter_get_current_usage():
    """Test getting current usage count."""
    limiter = RateLimiter(max_calls=5, period=1.0)

    assert limiter.get_current_usage() == 0

    limiter.wait_if_needed()
    assert limiter.get_current_usage() == 1

    limiter.wait_if_needed()
    assert limiter.get_current_usage() == 2


def test_rate_limiter_reset():
    """Test resetting the rate limiter."""
    limiter = RateLimiter(max_calls=2, period=1.0)

    limiter.wait_if_needed()
    limiter.wait_if_needed()

    limiter.reset()
    assert limiter.get_current_usage() == 0

    # Should be able to make calls again immediately
    limiter.wait_if_needed()
    assert limiter.get_current_usage() == 1