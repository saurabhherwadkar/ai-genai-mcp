# =============================================================================
# Token Bucket Rate Limiter Module
# =============================================================================
# This module implements a token bucket rate limiting algorithm to protect
# the server from excessive requests. Each client gets a separate bucket
# that refills at a configured rate per minute.

import time  # Time functions for token refill calculations
from dataclasses import (
    dataclass,  # Lightweight data containers
    field,  # Field configuration for dataclasses
)

from src.utils.exceptions import RateLimitError  # Rate limit exceeded exception
from src.utils.logger import get_logger  # Module-level logger factory

# Create a logger instance for this module
logger = get_logger(__name__)


@dataclass
class TokenBucket:
    """Represents a single client's token bucket state."""

    # Current number of available tokens
    tokens: float
    # Maximum tokens the bucket can hold
    max_tokens: float
    # Timestamp of the last token refill
    last_refill_time: float = field(default_factory=time.monotonic)


class TokenBucketRateLimiter:
    """Rate limiter using the token bucket algorithm for per-client throttling."""

    def __init__(self, max_requests_per_minute: int) -> None:
        """Initialize the rate limiter with the configured request limit."""
        # Store the maximum requests allowed per minute
        self._max_requests_per_minute = max_requests_per_minute
        # Calculate the token refill rate per second
        self._refill_rate_per_second = max_requests_per_minute / 60.0
        # Dictionary mapping client IDs to their token buckets
        self._buckets: dict[str, TokenBucket] = {}
        # Log the rate limiter initialization
        logger.info(
            "Rate limiter initialized: %d requests/minute",
            max_requests_per_minute,
        )

    def _get_or_create_bucket(self, client_id: str) -> TokenBucket:
        """Get an existing bucket or create a new one for the client."""
        # Check if this client already has a bucket
        if client_id not in self._buckets:
            # Create a new full bucket for the new client
            self._buckets[client_id] = TokenBucket(
                tokens=float(self._max_requests_per_minute),
                max_tokens=float(self._max_requests_per_minute),
            )
            # Log the creation of a new client bucket
            logger.debug("Created new rate limit bucket for client: %s", client_id)
        # Return the client's bucket
        return self._buckets[client_id]

    def _refill_tokens(self, bucket: TokenBucket) -> None:
        """Refill tokens in the bucket based on elapsed time."""
        # Get the current monotonic timestamp
        current_time = time.monotonic()
        # Calculate time elapsed since the last refill
        elapsed_seconds = current_time - bucket.last_refill_time
        # Calculate how many tokens to add based on elapsed time
        tokens_to_add = elapsed_seconds * self._refill_rate_per_second
        # Add tokens to the bucket without exceeding the maximum
        bucket.tokens = min(bucket.max_tokens, bucket.tokens + tokens_to_add)
        # Update the last refill timestamp to current time
        bucket.last_refill_time = current_time

    def acquire(self, client_id: str) -> bool:
        """Attempt to acquire a token for the given client."""
        # Get or create the token bucket for this client
        bucket = self._get_or_create_bucket(client_id)
        # Refill tokens based on elapsed time since last check
        self._refill_tokens(bucket)
        # Check if there are tokens available
        if bucket.tokens >= 1.0:
            # Consume one token from the bucket
            bucket.tokens -= 1.0
            # Log the successful token acquisition at debug level
            logger.debug("Token acquired for client '%s': %.1f remaining", client_id, bucket.tokens)
            # Return True indicating the request is allowed
            return True
        # Calculate seconds until next token is available
        retry_after = (1.0 - bucket.tokens) / self._refill_rate_per_second
        # Log the rate limit hit at warning level
        logger.warning("Rate limit exceeded for client '%s': retry after %.1fs", client_id, retry_after)
        # Raise the rate limit error with retry information
        raise RateLimitError(
            message="Rate limit exceeded",
            client_id=client_id,
            retry_after_seconds=retry_after,
        )

    def get_remaining_tokens(self, client_id: str) -> float:
        """Get the number of remaining tokens for a client."""
        # Get or create the token bucket for this client
        bucket = self._get_or_create_bucket(client_id)
        # Refill tokens based on elapsed time
        self._refill_tokens(bucket)
        # Return the current token count
        return bucket.tokens

    def reset(self, client_id: str) -> None:
        """Reset a client's token bucket to full capacity."""
        # Check if the client has an existing bucket
        if client_id in self._buckets:
            # Remove the client's bucket (will be recreated full on next access)
            del self._buckets[client_id]
            # Log the bucket reset
            logger.info("Rate limit bucket reset for client: %s", client_id)
