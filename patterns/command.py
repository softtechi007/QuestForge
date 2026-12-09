from abc import ABC, abstractmethod

from domain.exceptions import QuestForgeError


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
        self.damage_dealt = self.attacker.attack_power
        self.target.take_damage(self.damage_dealt)


    def undo(self) -> None:
        self.target.heal(self.damage_dealt)


class UseItemCommand(Command):
    def __init__(self, character, item_index, inventory):
        self.character = character
        self.item_index = item_index
        self.inventory = inventory

    def execute(self):
        if not self.character.is_alive:
            raise QuestForgeError(f"{self.character.name} is dead and cannot use items!")
        
        try:
            result = self.inventory.use(self.item_index, self.character)
            
            from patterns.observer import event_bus, GameEvent
            event_bus.publish(GameEvent("ITEM_USED", {
                "character": self.character.name,
                "result": result
            }))
        except Exception as e:
            raise QuestForgeError(f"Failed to use item: {e}")



class CommandHistory:
    def __init__(self):
        self._history: list[Command] = []


    def run(self, command: Command) -> None:
        command.execute()
        self._history.append(command)


    def undo_last(self) -> None:
        if self._history:
            self._history.pop().undo()