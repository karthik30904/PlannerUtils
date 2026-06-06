from __future__ import annotations

import json
import logging
from typing import Any


def get_logger(name: str = "planner_component") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


class StructuredLogger:
    def __init__(self, name: str = "planner_component") -> None:
        self.logger = get_logger(name)

    def info(self, event: str, **fields: Any) -> None:
        self.logger.info(json.dumps({"event": event, **fields}, default=str, sort_keys=True))
