from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class GameEvent:
    type: str
    payload: dict


class Observer(ABC):
    @abstractmethod
    def on_event(self, event: GameEvent) -> None: ...

class EventBus:
    def __init__(self):
        self._observers: list[Observer] = []


    def subscribe(self, observer: Observer) -> None:
        self._observers.append(observer)


    def publish(self, event: GameEvent) -> None:
        for obs in self._observers:
            obs.on_event(event)


class CombatLogger(Observer):
    def on_event(self, event: GameEvent):
        if event.type == "ENEMY_DEFEATED":
            print(f"[LOG] ENEMY_DEFEATED: {event.payload}")
        elif event.type == "ATTACK":
            print(f"[LOG] {event.payload['attacker']} attacks {event.payload['target']} for {event.payload['damage']} damage!")
        elif event.type == "ITEM_USED":
            print(f"[LOG] {event.payload['result']}")  # Print the result message from the item


class AchievementTracker(Observer):
    def __init__(self):
        self.unlocked: set[str] = set()


    def on_event(self, event: GameEvent):  # Make sure this is 'on_event', not 'update'
        if event.type == "ENEMY_DEFEATED":
            self.unlocked.add("First Blood")