# from domain.character import Character
# from domain.classes import Warrior, Mage, Rogue, Cleric
# from domain.battle import run_special_round,total_party_damage
# from domain.items import Armor, HealthPotion, Weapon
# from domain.exceptions import QuestForgeError
# from patterns.creational import CharacterFactory, EnemyBuilder
# from patterns.singleton import GameManager
# from patterns.decorators import RageBuff, PoisonDebuff, ShieldBuff


# if __name__ == "__main__":
    
#     hero = Warrior("Bram")
#     print(f"Base attack: {hero.attack_power}")


#     # Wrap the hero in a RageBuff
#     raging_hero = RageBuff(hero)
#     print(f"Raging attack: {raging_hero.attack_power}")


#     # Wrap the raging hero in a PoisonDebuff (Stacking!)
#     poisoned_raging_hero = PoisonDebuff(raging_hero)
#     print(f"Still raging attack: {poisoned_raging_hero.attack_power}")
    
#     shielded_hero = ShieldBuff(hero)
#     print(f"Shielded hero defense: {shielded_hero.defense}")

#     # Trigger the poison
#     print(poisoned_raging_hero.tick())
#     print(f"HP after poison: {poisoned_raging_hero.health}")
    
#     print(f"hero is attack power: {hero.attack_power}")
    

# ==========================================
# LEVEL 12: FACADE & ADAPTER TESTING
# ==========================================
# from patterns.facade import QuestForgeAPI
# from infra.save_adapter import JsonFileAdapter, InMemoryAdapter
# from patterns.state import BattleState, BattleStateMachine


# print("\n--- Testing Facade with JsonFileAdapter (Hard Drive) ---")
# # 1. Create the Facade. We inject the JSON adapter via the constructor.
# json_api = QuestForgeAPI(save_adapter=JsonFileAdapter("my_save.json"))

# # 2. Start a new game. Notice we ONLY pass simple strings! 
# # The UI doesn't need to import Warrior or Mage anymore!
# json_api.new_game([
#     ("Warrior", "Bram"),
#     ("Mage", "Elara")
# ])

# # 3. Save the game. The Facade translates the objects to a dict, 
# # and the Adapter writes it to the disk.
# json_api.save()
# print("Game saved to disk! Check your folder for 'my_save.json'.")


# print("\n--- Testing Facade with InMemoryAdapter (RAM) ---")
# # 1. Create a SECOND Facade, but inject the RAM adapter instead.
# ram_api = QuestForgeAPI(save_adapter=InMemoryAdapter())

# # 2. Start a new game with different heroes.
# ram_api.new_game([
#     ("Rogue", "Shadow"),
#     ("Cleric", "Light")
# ])

# # 3. Save to RAM (No files are touched!)
# ram_api.save()

# # 4. Load from RAM to prove it worked.
# loaded_ram_data = ram_api.save_adapter.load()
# print(f"Loaded from RAM: {loaded_ram_data}")

# # ==========================================
# # LEVEL 13: STRATEGY & STATE TESTING
# # ==========================================


# print("\n--- Testing BattleStateMachine ---")

# # 1. Initialize the machine (starts in IDLE)
# machine = BattleStateMachine()
# print(f"1. Initial state: {machine.state.name}")

# # 2. Attempt an ILLEGAL transition: IDLE -> VICTORY
# print("2. Attempting illegal transition: IDLE -> VICTORY...")
# try:
#     machine.transition(BattleState.VICTORY)
#     print("   ❌ FAIL: The machine allowed an illegal transition!")
# except ValueError as e:
#     print(f"   ✅ SUCCESS: Caught expected error -> {e}")

# # 3. Attempt a LEGAL transition: IDLE -> PLAYER_TURN
# print("3. Attempting legal transition: IDLE -> PLAYER_TURN...")
# try:
#     machine.transition(BattleState.PLAYER_TURN)
#     print(f"   ✅ SUCCESS: State is now {machine.state.name}")
# except ValueError as e:
#     print(f"   ❌ FAIL: Unexpected error -> {e}")
    


# ==========================================
# LEVEL 14: OBSERVER & COMMAND TESTING
# ==========================================
from patterns.observer import EventBus, GameEvent, CombatLogger, AchievementTracker
from patterns.command import AttackCommand, CommandHistory
from domain.character import Character
from domain.classes import Warrior, Mage

print("\n" + "="*60)
print("LEVEL 14: OBSERVER & COMMAND PATTERNS")
print("="*60)

# ==========================================
# DEMO 1: Observer in isolation (no Character needed)
# ==========================================
print("\n--- Demo 1: EventBus with Observers ---")

bus = EventBus()
logger = CombatLogger()
achievements = AchievementTracker()

bus.subscribe(logger)
bus.subscribe(achievements)

print("\n1. Publishing DAMAGE_DEALT event:")
bus.publish(GameEvent("DAMAGE_DEALT", {"attacker": "Bram", "target": "Goblin", "damage": 15}))
# Expected: [LOG] DAMAGE_DEALT: {...}
# Achievement tracker ignores it (only cares about ENEMY_DEFEATED)

print("\n2. Publishing ENEMY_DEFEATED event (first kill):")
bus.publish(GameEvent("ENEMY_DEFEATED", {"victim": "Goblin", "killer": "Bram"}))
# Expected: [LOG] + 🏆 Achievement unlocked: First Blood!

print("\n3. Publishing ENEMY_DEFEATED event (second kill):")
bus.publish(GameEvent("ENEMY_DEFEATED", {"victim": "Orc", "killer": "Bram"}))
# Expected: [LOG] only, NO second trophy (idempotency guard works)

print("\n✅ Demo 1 complete. Notice:")
print("   - CombatLogger reacts to ALL events")
print("   - AchievementTracker filters and is idempotent")
print("   - Combat code (bus.publish) doesn't know who's listening")

# ==========================================
# DEMO 2: Command + Undo (simple case, no death)
# ==========================================
print("\n--- Demo 2: Command Pattern with Undo ---")

hero = Warrior("Bram")
enemy = Mage("Zar")  # Mages have low HP, high attack

print(f"Initial: {enemy.name} has {enemy.health} HP")

history = CommandHistory()

# Attack 1
print("\n1. Executing AttackCommand #1...")
cmd1 = AttackCommand(hero, enemy)
history.run(cmd1)
print(f"   After attack: {enemy.name} has {enemy.health} HP")

# Attack 2
print("\n2. Executing AttackCommand #2...")
cmd2 = AttackCommand(hero, enemy)
history.run(cmd2)
print(f"   After attack: {enemy.name} has {enemy.health} HP")

# Attack 3
print("\n3. Executing AttackCommand #3...")
cmd3 = AttackCommand(hero, enemy)
history.run(cmd3)
print(f"   After attack: {enemy.name} has {enemy.health} HP")

# Undo last two
print("\n4. Undoing last attack...")
history.undo_last()
print(f"   After undo: {enemy.name} has {enemy.health} HP")

print("\n5. Undoing second-to-last attack...")
history.undo_last()
print(f"   After undo: {enemy.name} has {enemy.health} HP")

print(f"\n✅ Demo 2 complete. HP restored correctly (delta-based undo works when no death/clamping)")

# ==========================================
# DEMO 3: The Death + Undo Trap
# ==========================================
print("\n--- Demo 3: Death + Undo Trap (THE LIMITATION) ---")

hero2 = Warrior("Elara")
weak_enemy = Warrior("Goblin")  # Warrior has 100 HP, but let's damage it to near-death

# Manually set enemy to low HP for the demo
weak_enemy._health = 10  # Bypassing setter, just for demo
weak_enemy.__max_health = 100  # Also need to set max (name-mangled)

print(f"Initial: {weak_enemy.name} has {weak_enemy.health} HP (max: 100)")

history2 = CommandHistory()

print("\n1. Executing attack that will kill...")
kill_cmd = AttackCommand(hero2, weak_enemy)
history2.run(kill_cmd)
print(f"   After attack: {weak_enemy.name} has {weak_enemy.health} HP")
print(f"   is_alive: {weak_enemy.is_alive}")

print("\n2. Attempting to undo the killing blow...")
history2.undo_last()
print(f"   After undo: {weak_enemy.name} has {weak_enemy.health} HP")
print(f"   is_alive: {weak_enemy.is_alive}")

print("\n🔴 TRAP OBSERVED:")
print("   - Enemy took 50 damage (hero attack_power)")
print("   - HP clamped to 0 (dead)")
print("   - Undo called heal(50)")
print("   - But heal() has 'if not self.is_alive: return' guard")
print("   - So heal() did NOTHING")
print("   - Enemy stays dead!")
print("\n💡 This is why real undo systems use Memento pattern (state snapshots),")
print("   not just inverse operations. Delta-based undo breaks at boundaries.")

# ==========================================
# DEMO 4: Wiring EventBus into Character (Option A from lesson)
# ==========================================
print("\n--- Demo 4: EventBus wired into Character ---")

# Create a new bus for this demo
battle_bus = EventBus()
battle_bus.subscribe(CombatLogger())
battle_bus.subscribe(AchievementTracker())

# Create characters with the bus injected
# Note: This requires modifying Character.__init__ to accept event_bus=None
# For now, we'll simulate by manually publishing after take_damage

hero3 = Warrior("Thorin")
enemy3 = Mage("Vex")

print(f"\n1. {hero3.name} attacks {enemy3.name}...")
msg = hero3.attack(enemy3)
print(f"   {msg}")

# Manually publish the event (in real code, this would be inside take_damage)
if not enemy3.is_alive:
    battle_bus.publish(GameEvent("ENEMY_DEFEATED", {"victim": enemy3.name, "killer": hero3.name}))

print("\n✅ Demo 4 complete. In production, Character.take_damage() would publish")
print("   the event automatically when HP <= 0, but that requires modifying")
print("   the domain class to accept an optional event_bus parameter.")

print("\n" + "="*60)
print("LEVEL 14 COMPLETE")
print("="*60)
print("\nKey takeaways:")
print("1. Observer: decouples 'something happened' from 'what to do'")
print("2. Command: turns actions into objects (undoable, queueable, loggable)")
print("3. Delta-based undo has limitations at state boundaries")
print("4. Real systems use Memento (snapshots) for robust undo")