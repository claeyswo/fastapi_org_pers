from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable


class ResourceState(str, Enum):
    """Placeholder — define domain-specific states per model as needed."""
    ACTIVE = "active"
    ARCHIVED = "archived"


@dataclass(frozen=True)
class StateRule:
    state: ResourceState
    condition: Callable[[Any], bool]
    description: str
    priority: int = 0