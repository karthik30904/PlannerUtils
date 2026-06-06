from __future__ import annotations

import abc

from planner_component.models.schemas import Plan


class BasePlannerStrategy(abc.ABC):
    @abc.abstractmethod
    def create_plan(self, objective: str) -> Plan:
        """Create a plan from an objective."""
