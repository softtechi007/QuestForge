from domain.character import Character
from domain.classes import Warrior, CHARACTER_CLASSES
from domain.exceptions import InvalidActionError


class CharacterFactory:
    """Simple Factory for creating playable characters."""

    @staticmethod
    def create(class_type: str, name: str) -> Character:
        cls = CHARACTER_CLASSES.get(class_type.lower())
        if cls is None:
            raise InvalidActionError(f"Unknown class type: {class_type}")
        return cls(name)


class EnemyBuilder:
    """Builder pattern for constructing complex enemies."""

    def __init__(self, name: str):
        # We use a generic Warrior class for enemies for now
        self._enemy = Warrior(name)

    def with_health(self, health: int) -> "EnemyBuilder":
        self._enemy._health = health
        self._enemy._max_health = health
        return self

    def with_attack(self, attack: int) -> "EnemyBuilder":
        self._enemy.attack_power = attack
        return self

    def with_loot(self, items: list) -> "EnemyBuilder":
        for item in items:
            self._enemy.inventory.add(item)
        return self

    def build(self) -> Character:
        return self._enemy