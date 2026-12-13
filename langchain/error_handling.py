import random
import time


class TransientAPIError(Exception):
    pass


class PermanentAPIError(Exception):
    pass


def call_with_resilience(
    providers: list[callable],
    payload: str,
    max_attempts_per_provider: int = 3,
    base_delay: float = 0.5,
) -> str:
    """Try primary provider with exponential backoff + jitter, then fail over."""
    last_exc: Exception | None = None

    for provider_idx, invoke in enumerate(providers):
        for attempt in range(max_attempts_per_provider):
            try:
                return invoke(payload)
            except TransientAPIError as exc:
                last_exc = exc
                if attempt == max_attempts_per_provider - 1:
                    break
                sleep_for = base_delay * (2**attempt) + random.uniform(0, 0.25)
                time.sleep(sleep_for)
            except PermanentAPIError as exc:
                # Bad API key, invalid model, or policy block: do not retry same provider
                last_exc = exc
                break

        print(f"Provider #{provider_idx + 1} unavailable; moving to next option.")

    raise RuntimeError("All LLM providers failed") from last_exc