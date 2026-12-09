from abc import ABC, abstractmethod
from domain.inventory import Inventory
from domain.exceptions import DeadCharacterError

class Character(ABC):
    def __init__(self, name: str, health: int, attack_power: int):
        self.name = name
        self._health = health
        self._max_health = health  # PROTECTED (single underscore)
        self.attack_power = attack_power
        self.inventory = Inventory()
        self._defense = 0

    @property
    def health(self) -> int:
        return self._health
    
    @property
    def max_health(self) -> int:  # READ-ONLY PUBLIC ACCESS
        """External code can READ this, but not WRITE to it."""
        return self._max_health
    
    @property
    def is_alive(self) -> bool:
        return self._health > 0
    
    @property
    def defense(self) -> int:
        return self._defense
    
    def describe(self) -> str:
        return f"{self.name} has {self.health} HP and {self.attack_power} ATK."
    
    def take_damage(self, amount: int) -> str:
        if amount < 0:
            raise ValueError("Damage amount cannot be negative.")
        
        if self._defense > 0:
            self._defense -= 1
            return f"{self.name}'s shield blocks the attack! ({self._defense} charges left)"
        
        self._health = max(0, self._health - amount)
        return f"{self.name} takes {amount} damage! (HP: {self._health})"

    def heal(self, amount):
        """Controlled way to heal - respects max_health."""
        self._health = min(self._health + amount, self._max_health)
    
    def attack(self, target: 'Character') -> str:
        if not self.is_alive:
            raise DeadCharacterError(f"{self.name} is dead and cannot act")
        if not target.is_alive:
            return f"{target.name} is already dead."
        target.take_damage(self.attack_power)
        return f"{self.name} attacks {target.name} for {self.attack_power} damage!"
    
    def add_defense(self, amount):
        """Controlled way to add defense."""
        if not hasattr(self, '_defense'):
            self._defense = 0
        self._defense += amount
    
    @abstractmethod
    def special_ability(self, target: 'Character') -> str:
        raise NotImplementedError