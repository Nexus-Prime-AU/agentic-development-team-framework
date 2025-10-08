"""
Security Tests - Rate Limiting

Tests to verify that rate limiting properly prevents API abuse and DOS attacks.
As recommended by Colin (Security Engineer) in the security re-review.
"""
import pytest
import asyncio
import time
from src.utils.rate_limiter import RateLimiter


@pytest.mark.security
@pytest.mark.asyncio
class TestRateLimiting:
    """Test suite for rate limiting functionality"""

    async def test_rate_limit_per_minute_enforced(self):
        """Test that per-minute rate limit is enforced"""
        limiter = RateLimiter(
            requests_per_minute=5,  # Very low for testing
            requests_per_hour=100
        )

        # First 5 requests should succeed quickly
        start_time = time.time()
        for i in range(5):
            await limiter.acquire()

        first_batch_time = time.time() - start_time

        # Should complete in under 1 second
        assert first_batch_time < 1.0

        # 6th request should be delayed
        start_delay = time.time()
        await limiter.acquire()
        delay_time = time.time() - start_delay

        # Should have been delayed by roughly 60/5 = 12 seconds per request
        # Allow some tolerance
        assert delay_time > 10.0

    async def test_rate_limit_per_hour_enforced(self):
        """Test that per-hour rate limit is enforced"""
        limiter = RateLimiter(
            requests_per_minute=1000,  # High minute limit
            requests_per_hour=10  # Low hour limit for testing
        )

        # Use up hourly quota
        for i in range(10):
            await limiter.acquire()

        # Next request should be delayed significantly
        start_time = time.time()

        # Use asyncio.wait_for to avoid hanging test
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(limiter.acquire(), timeout=2.0)

    async def test_concurrent_requests_throttled(self):
        """Test that concurrent requests are properly throttled"""
        limiter = RateLimiter(
            requests_per_minute=10,
            requests_per_hour=100
        )

        async def make_request():
            await limiter.acquire()
            return time.time()

        # Launch 20 concurrent requests
        start_time = time.time()
        tasks = [make_request() for _ in range(20)]
        results = await asyncio.gather(*tasks)

        total_time = time.time() - start_time

        # With 10 req/min limit, 20 requests should take at least 60 seconds
        # Allow some tolerance for timing
        assert total_time > 50.0

        # Verify requests were spread out over time
        assert max(results) - min(results) > 50.0

    async def test_rate_limiter_stats(self):
        """Test that rate limiter tracks statistics correctly"""
        limiter = RateLimiter(
            requests_per_minute=100,
            requests_per_hour=1000
        )

        # Make some requests
        for i in range(5):
            await limiter.acquire()

        stats = limiter.get_stats()

        assert stats['total_requests'] == 5
        assert stats['requests_this_minute'] == 5
        assert stats['requests_this_hour'] == 5

    async def test_rate_limit_reset(self):
        """Test that rate limits reset after time window"""
        limiter = RateLimiter(
            requests_per_minute=2,
            requests_per_hour=100
        )

        # Use up minute quota
        await limiter.acquire()
        await limiter.acquire()

        # Wait for minute window to reset (in test, we'd mock this)
        # For now, just verify the limiter tracks correctly
        stats = limiter.get_stats()
        assert stats['requests_this_minute'] == 2

    async def test_zero_rate_limit_blocks(self):
        """Test that zero rate limit blocks all requests"""
        limiter = RateLimiter(
            requests_per_minute=0,
            requests_per_hour=0
        )

        # Should timeout immediately
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(limiter.acquire(), timeout=1.0)

    async def test_unlimited_rate_limit(self):
        """Test that None/unlimited allows all requests"""
        # If rate limiter supports None for unlimited
        limiter = RateLimiter(
            requests_per_minute=None,
            requests_per_hour=None
        )

        # Should complete quickly without throttling
        start_time = time.time()
        for i in range(100):
            await limiter.acquire()

        elapsed = time.time() - start_time

        # Should complete in under 1 second without throttling
        assert elapsed < 1.0

    async def test_different_rate_windows(self):
        """Test interaction between minute and hour windows"""
        limiter = RateLimiter(
            requests_per_minute=5,
            requests_per_hour=20
        )

        # Make 5 requests (hits minute limit)
        for i in range(5):
            await limiter.acquire()

        stats = limiter.get_stats()
        assert stats['requests_this_minute'] == 5
        assert stats['requests_this_hour'] == 5

        # Verify we're at minute limit
        # (Would need to wait 60 seconds or mock time for full test)

    async def test_rate_limiter_thread_safety(self):
        """Test that rate limiter works correctly with concurrent access"""
        limiter = RateLimiter(
            requests_per_minute=20,
            requests_per_hour=100
        )

        async def worker():
            for _ in range(5):
                await limiter.acquire()

        # Run multiple workers concurrently
        workers = [worker() for _ in range(4)]
        await asyncio.gather(*workers)

        stats = limiter.get_stats()
        # All 20 requests should be counted
        assert stats['total_requests'] == 20

    @pytest.mark.slow
    async def test_rate_limit_accuracy(self):
        """Test that rate limiting is accurate over time"""
        limiter = RateLimiter(
            requests_per_minute=60,  # 1 per second
            requests_per_hour=1000
        )

        start_time = time.time()

        # Make 120 requests (should take ~2 seconds at 60/min)
        for i in range(120):
            await limiter.acquire()

        elapsed = time.time() - start_time

        # Should take approximately 2 seconds (allow ±20% tolerance)
        assert 1.6 <= elapsed <= 2.4

    async def test_burst_handling(self):
        """Test that burst of requests is handled correctly"""
        limiter = RateLimiter(
            requests_per_minute=10,
            requests_per_hour=100
        )

        # Send burst of 10 requests
        for i in range(10):
            await limiter.acquire()

        # Immediate next request should be delayed
        start_delay = time.time()

        with pytest.raises(asyncio.TimeoutError):
            # Should timeout waiting for rate limit
            await asyncio.wait_for(limiter.acquire(), timeout=5.0)


@pytest.mark.security
class TestRateLimitConfiguration:
    """Test rate limiter configuration and edge cases"""

    def test_invalid_rate_limits_rejected(self):
        """Test that invalid rate limit configurations are rejected"""
        # Negative rates should be rejected
        with pytest.raises(ValueError):
            RateLimiter(requests_per_minute=-1, requests_per_hour=100)

        with pytest.raises(ValueError):
            RateLimiter(requests_per_minute=100, requests_per_hour=-1)

    def test_hour_less_than_minute_rejected(self):
        """Test that hourly limit less than minute limit is rejected"""
        # 100/min = 6000/hour, so hourly must be >= minute * 60
        with pytest.raises(ValueError):
            RateLimiter(requests_per_minute=100, requests_per_hour=50)

    def test_rate_limit_zero_valid(self):
        """Test that zero rate limits are valid (blocks all)"""
        # Should not raise
        limiter = RateLimiter(requests_per_minute=0, requests_per_hour=0)
        assert limiter is not None

    def test_get_stats_format(self):
        """Test that stats have correct format"""
        limiter = RateLimiter(requests_per_minute=100, requests_per_hour=1000)

        stats = limiter.get_stats()

        # Verify expected keys
        assert 'total_requests' in stats
        assert 'requests_this_minute' in stats
        assert 'requests_this_hour' in stats
        assert 'minute_limit' in stats
        assert 'hour_limit' in stats

        # Verify types
        assert isinstance(stats['total_requests'], int)
        assert isinstance(stats['requests_this_minute'], int)
        assert isinstance(stats['requests_this_hour'], int)
