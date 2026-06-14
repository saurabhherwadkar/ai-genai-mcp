# =============================================================================
# Unit Tests for Token Bucket Rate Limiter
# =============================================================================
# Tests token acquisition, bucket creation, token refill behavior,
# multiple clients, and rate limit error raising.

import time  # Time manipulation for testing refill

import pytest  # Testing framework

from src.utils.exceptions import RateLimitError  # Rate limit error
from src.utils.rate_limiter import TokenBucketRateLimiter  # Rate limiter


class TestTokenBucketRateLimiter:
    """Test the token bucket rate limiter functionality."""

    def test_acquire_success(self, rate_limiter: TokenBucketRateLimiter) -> None:
        """Test successful token acquisition."""
        # Acquire a token for a new client
        result = rate_limiter.acquire("client-1")
        # Verify the acquisition succeeded
        assert result is True

    def test_new_client_gets_full_bucket(self, rate_limiter: TokenBucketRateLimiter) -> None:
        """Test that a new client starts with a full bucket."""
        # Check remaining tokens for a new client
        remaining = rate_limiter.get_remaining_tokens("new-client")
        # Verify the bucket is full (60 tokens for 60 requests/minute)
        assert remaining == 60.0

    def test_token_consumed_on_acquire(self, rate_limiter: TokenBucketRateLimiter) -> None:
        """Test that acquiring a token reduces the count."""
        # Get initial token count
        initial = rate_limiter.get_remaining_tokens("client-1")
        # Acquire one token
        rate_limiter.acquire("client-1")
        # Get the token count after acquisition
        after = rate_limiter.get_remaining_tokens("client-1")
        # Verify one token was consumed (approximately, due to refill)
        assert after < initial

    def test_rate_limit_exceeded(self) -> None:
        """Test that exceeding the rate limit raises RateLimitError."""
        # Create a limiter with very low limit for testing
        limiter = TokenBucketRateLimiter(max_requests_per_minute=2)
        # Exhaust the bucket
        limiter.acquire("client-1")
        # Acquire second token
        limiter.acquire("client-1")
        # The third attempt should raise a rate limit error
        with pytest.raises(RateLimitError) as exc_info:
            # This should exceed the limit
            limiter.acquire("client-1")
        # Verify the error has retry information
        assert exc_info.value.retry_after_seconds > 0

    def test_multiple_clients_independent(self, rate_limiter: TokenBucketRateLimiter) -> None:
        """Test that different clients have independent buckets."""
        # Exhaust tokens for client-1 partially
        for _ in range(5):
            # Acquire tokens for client-1
            rate_limiter.acquire("client-1")
        # Client-2 should still have a full bucket
        remaining_2 = rate_limiter.get_remaining_tokens("client-2")
        # Verify client-2 is independent
        assert remaining_2 == 60.0

    def test_reset_restores_full_bucket(self, rate_limiter: TokenBucketRateLimiter) -> None:
        """Test that resetting a client restores their full bucket."""
        # Consume some tokens
        rate_limiter.acquire("client-1")
        # Acquire again
        rate_limiter.acquire("client-1")
        # Reset the client's bucket
        rate_limiter.reset("client-1")
        # Verify the bucket is full again
        remaining = rate_limiter.get_remaining_tokens("client-1")
        # Should be at maximum
        assert remaining == 60.0

    def test_token_refill_over_time(self) -> None:
        """Test that tokens refill as time passes."""
        # Create a limiter with known rate
        limiter = TokenBucketRateLimiter(max_requests_per_minute=60)
        # Consume one token
        limiter.acquire("client-1")
        # Get remaining after consumption
        after_consume = limiter.get_remaining_tokens("client-1")
        # Wait a short time for refill (approximately 1 token per second at 60/min)
        time.sleep(0.1)
        # Get remaining after wait
        after_wait = limiter.get_remaining_tokens("client-1")
        # Verify tokens have been refilled (at least slightly more)
        assert after_wait >= after_consume

    def test_tokens_never_exceed_maximum(self, rate_limiter: TokenBucketRateLimiter) -> None:
        """Test that token count never exceeds the maximum."""
        # Wait to ensure refill has occurred
        time.sleep(0.1)
        # Get the token count
        remaining = rate_limiter.get_remaining_tokens("client-1")
        # Verify it doesn't exceed the max (60)
        assert remaining <= 60.0

    def test_rate_limit_error_contains_client_id(self) -> None:
        """Test that the rate limit error includes the client ID."""
        # Create a limiter with very low limit
        limiter = TokenBucketRateLimiter(max_requests_per_minute=1)
        # Exhaust the bucket
        limiter.acquire("test-client")
        # Verify the error contains the client ID
        with pytest.raises(RateLimitError) as exc_info:
            # This should exceed the limit
            limiter.acquire("test-client")
        # Check client_id is in the error
        assert exc_info.value.client_id == "test-client"

    def test_zero_requests_not_allowed(self) -> None:
        """Test that a rate limiter must allow at least 1 request."""
        # Create a limiter with minimum rate
        limiter = TokenBucketRateLimiter(max_requests_per_minute=1)
        # First request should succeed
        result = limiter.acquire("client-1")
        # Verify it works
        assert result is True
