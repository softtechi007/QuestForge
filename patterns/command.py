from abc import ABC, abstractmethod

from domain.exceptions import QuestForgeError, DeadCharacterError
from patterns.observer import GameEvent


class Command(ABC):
    @abstractmethod
    def execute(self) -> None: ...
    @abstractmethod
    def undo(self) -> None: ...


class AttackCommand(Command):
    def __init__(self, attacker, target):
        self.attacker = attacker
        self.target = target
        self.damage_dealt = 0

    def execute(self) -> None:
        if not self.attacker.is_alive:
            raise DeadCharacterError(f"{self.attacker.name} is dead and cannot act")
        before = self.target.health
        self.target.take_damage(self.attacker.attack_power)
        self.damage_dealt = before - self.target.health

    def undo(self) -> None:
        self.target.heal(self.damage_dealt)


class UseItemCommand(Command):
    def __init__(self, character, item_index, inventory, bus=None):
        self.character = character
        self.item_index = item_index
        self.inventory, self.bus = inventory, bus

    def execute(self):
        if not self.character.is_alive:
            raise DeadCharacterError(f"{self.character.name} is dead")
        self.hp_before = self.character.health
        self.item = self.inventory.get(self.item_index)
        result = self.inventory.use(self.item_index, self.character)
        if self.bus:
            self.bus.publish(GameEvent("ITEM_USED", {"result": result}))

    def undo(self):
        self.character._health = self.hp_before
        self.inventory.add(self.item)


class CommandHistory:
    def __init__(self):
        self._history: list[Command] = []


    def run(self, command: Command) -> None:
        command.execute()
        self._history.append(command)


    def undo_last(self) -> None:
        if self._history:
            self._history.pop().undo()