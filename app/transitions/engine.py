from dataclasses import dataclass
from typing import Callable, List, Optional


@dataclass(frozen=True)
class TransitionRule:
    from_state: Optional[str]
    to_state: Optional[str]
    description: str
    task: Optional[Callable] = None
    side_effect: Optional[Callable] = None

    def matches(self, from_state: str, to_state: str) -> bool:
        if self.from_state is not None and self.from_state != from_state:
            return False
        if self.to_state is not None and self.to_state != to_state:
            return False
        return True


def get_triggered_rules(
    from_state: str, to_state: str, rules: List[TransitionRule]
) -> List[TransitionRule]:
    return [r for r in rules if r.matches(from_state, to_state)]


def apply_side_effects(resource, rules: List[TransitionRule]):
    for rule in rules:
        if rule.side_effect is not None:
            rule.side_effect(resource)


def queue_tasks(resource_id: int, rules: List[TransitionRule]):
    for rule in rules:
        if rule.task is not None:
            rule.task(resource_id=resource_id)