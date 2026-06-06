from __future__ import annotations

import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def retry(call: Callable[[], T], *, attempts: int = 3, delay_seconds: float = 0.25) -> T:
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return call()
        except Exception as exc:  # pragma: no cover - final branch is exercised by callers.
            last_error = exc
            if attempt < attempts - 1:
                time.sleep(delay_seconds * (attempt + 1))
    if last_error is None:
        raise RuntimeError("Retry call failed without an exception.")
    raise last_error
