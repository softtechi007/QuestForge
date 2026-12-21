from abc import ABC, abstractmethod
import random


def _alive(characters: list) -> list:
    return [c for c in characters if c.is_alive]


class AIStrategy(ABC):
    @abstractmethod
    def choose_target(self, allies: list, enemies: list):
        ...


class AggressiveAI(AIStrategy):
    def choose_target(self, allies: list, enemies: list):
        # Living opponent with the lowest health
        return min(_alive(enemies), key=lambda c: c.health)


class RandomAI(AIStrategy):
    def choose_target(self, allies: list, enemies: list):
        return random.choice(_alive(enemies))


class DefensiveAI(AIStrategy):
    def choose_target(self, allies: list, enemies: list):
        # A living ally below 30% HP comes first (to be healed)
        critical = [a for a in _alive(allies) if a.health < a.max_health * 0.3]
        if critical:
            return min(critical, key=lambda c: c.health)
        return min(_alive(enemies), key=lambda c: c.health)