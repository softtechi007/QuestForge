# QuestForge — Architecture Overview
 
## System Summary
 
QuestForge is a turn-based RPG battle engine written in Python. A party of characters fights AI-controlled enemies, uses items, and can save its progress. It has a command-line interface and uses design patterns to keep game rules separate from storage and output.
 
## Component Diagram
 
```text
                        play.py  (CLI, composition root, battle loop)
                           |
      +--------------------+---------------------------+
      |                    |                           |
      v                    v                           v
 QuestForgeAPI        Battle helpers              EnemyBuilder
   (Facade)            BattleStateMachine (State)   (Builder)
      |                AggressiveAI (Strategy)
      |                CommandHistory (Command)
      |                EventBus (Observer)
      |                  +-- CombatLogger
      |                  +-- AchievementTracker
      |
      +--> GameManager (Singleton)       party and turn count
      +--> CharacterFactory              creates the party
      +--> serializer                    objects <-> dictionaries
      +--> SaveAdapter (Adapter)
             +-- JsonFileAdapter
             +-- InMemoryAdapter
 
 Character (abstract)
   +-- Warrior   (also used for enemies)
   +-- Mage
   +-- Rogue
   +-- Cleric
   +-- CharacterBuff (Decorator, wraps a Character)
         +-- RageBuff, PoisonDebuff, ShieldBuff
 
 Character has-a Inventory, which holds items
   Usable     <- HealthPotion
   Equippable <- Weapon, Armor
```
 
## Project Structure
 
| Folder | Contents |
|---|---|
| `domain/` | Characters, items, inventory, exceptions |
| `patterns/` | Pattern implementations |
| `infra/` | Serialization and save adapters |
| `tests/` | pytest suite |
| `play.py` | Entry point |
 
## How a Battle Works
 
Pseudocode:
 
```text
state = PLAYER_TURN
while state is not VICTORY or DEFEAT:
    PLAYER_TURN:  each living member drinks a potion if below half HP,
                  then attacks the first living enemy
    ENEMY_TURN:   each living enemy asks its AI for a target and attacks
    RESOLUTION:   decide VICTORY, DEFEAT or another PLAYER_TURN
save the party
```
 
Each attack is a command. In Python:
 
```python
command = AttackCommand(attacker, target)
history.run(command)
bus.publish(GameEvent("ATTACK", {
    "attacker": attacker.name,
    "target": target.name,
    "damage": command.damage_dealt,
}))
```
 
## Design Pattern Index
 
| Pattern | Where Used | Problem Solved |
|---|---|---|
| Simple Factory | `CharacterFactory` | Creates characters from a class name |
| Builder | `EnemyBuilder` | Configures enemies step by step |
| Singleton | `GameManager` | One shared record of the session |
| Decorator | `RageBuff`, `PoisonDebuff`, `ShieldBuff` | Adds effects without changing character classes |
| Adapter | `JsonFileAdapter`, `InMemoryAdapter` | Swaps storage behind one interface |
| Facade | `QuestForgeAPI` | One entry point for new game, save and load |
| Strategy | `AggressiveAI`, `RandomAI`, `DefensiveAI` | Swappable target selection |
| State | `BattleStateMachine` | Rejects illegal battle phase changes |
| Observer | `EventBus` and its observers | Separates game events from reactions to them |
| Command | `AttackCommand`, `UseItemCommand`, `CommandHistory` | Records actions so they can be undone |
 
The state machine is an enum with a transition table, a lighter form than one class per state.
 
## SOLID Notes
 
- **Single responsibility:** `Character` manages stats, the serializer converts data, and adapters store it.
- **Open/closed:** New observers, AI strategies and save adapters can be added without editing existing ones.
- **Liskov substitution:** Character subclasses and buffs can be used wherever a `Character` is expected.
- **Interface segregation:** Items are split into `Usable` and `Equippable`.
- **Dependency inversion:** `QuestForgeAPI` receives a `SaveAdapter` instead of creating a file adapter itself.
 
## Key Trade-offs
 
- **Singleton:** `GameManager` is easy to reach from anywhere, but its state is shared between tests.
- **Composition over inheritance:** Inventory and items avoid classes such as `WarriorWithFireSword`.
- **Enemies reuse `Warrior`:** This is simple, but enemies should get their own class if their behavior grows.
- **Battle loop in `play.py`:** Game rules are in separate modules, but a graphical UI would need the loop moved into an engine class.
 
## How to Extend
 
- **Character class:** In `domain/classes.py`, subclass `Character`, implement `special_ability`, and add the class to `CHARACTER_CLASSES`.
- **Buff:** Subclass `CharacterBuff` and override the behavior to change.
- **Save backend:** Implement `SaveAdapter` and pass it to `QuestForgeAPI`.
- **AI behavior:** Implement `AIStrategy.choose_target` and assign it to an enemy.
- **Reaction to events:** Implement `Observer.on_event` and subscribe it to the `EventBus`.
 
## Running and Testing
 
```bash
python play.py
python -m pytest -v
```
 
The suite has 13 tests covering characters, patterns and save/load.
 
## Known Limitations
 
- Saves keep class, name, HP, attack and turn count. Inventory, mana, shields and enemies are not saved.
- Undoing an attack restores HP but not a used shield charge.
- The battle does not use buffs, special abilities, weapons, armor or `DefensiveAI`.
- `DefensiveAI` can return an ally to heal, which the battle loop would attack.
- A `RageBuff` raises normal attack damage but not special ability damage.
 