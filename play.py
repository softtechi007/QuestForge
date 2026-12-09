from patterns.facade import QuestForgeAPI
from infra.save_adapter import JsonFileAdapter
from patterns.state import BattleStateMachine, BattleState
from patterns.strategy import AggressiveAI
from patterns.command import AttackCommand, CommandHistory, UseItemCommand
from patterns.observer import EventBus, CombatLogger, AchievementTracker, GameEvent
from patterns.creational import EnemyBuilder
from domain.exceptions import QuestForgeError


def main():
    api = QuestForgeAPI(JsonFileAdapter())
    api.new_game([("warrior", "Bram"), ("mage", "Sylla")])

    enemy1 = (EnemyBuilder("Orc Chief").with_health(150)
              .with_attack(20).with_loot(["GreatAxe"]).build())
    enemy1.ai_strategy = AggressiveAI()

    enemy2 = (EnemyBuilder("Goblin Scout").with_health(50)
              .with_attack(10).with_loot(["Dagger"]).build())
    enemy2.ai_strategy = AggressiveAI()

    enemies = [enemy1, enemy2]

    bus = EventBus()
    bus.subscribe(CombatLogger())
    tracker = AchievementTracker()
    bus.subscribe(tracker)

    history = CommandHistory()
    battle = BattleStateMachine()
    battle.transition(BattleState.PLAYER_TURN)

    party = api.manager.party
    round_num = 0

    while battle.state not in (BattleState.VICTORY, BattleState.DEFEAT):
        round_num += 1
        print(f"\n--- Round {round_num} ---")
        
        if battle.state == BattleState.PLAYER_TURN:
            # Auto-use health potion if HP < 50%
            for member in party:
                if member.is_alive and member.health < (member.max_health * 0.5):
                    try:
                        potion_index = next((i for i, item in enumerate(member.inventory.list_items()) if item == "HealthPotion"), None)
                        if potion_index is not None:
                            history.run(UseItemCommand(member, potion_index, member.inventory))
                    except QuestForgeError:
                        pass
            
            # Attack phase
            for member in party:
                target = next((e for e in enemies if e.is_alive), None)
                if not target:
                    break
                
                try:
                    history.run(AttackCommand(member, target))
                except QuestForgeError as e:
                    print(f"Action failed: {e}")
                
                if not target.is_alive:
                    bus.publish(GameEvent("ENEMY_DEFEATED", {"name": target.name}))
            
            # ALWAYS transition to ENEMY_TURN (NO early exit to VICTORY!)
            battle.transition(BattleState.ENEMY_TURN)

        elif battle.state == BattleState.ENEMY_TURN:
            for current_enemy in enemies:
                if current_enemy.is_alive:
                    target = current_enemy.ai_strategy.choose_target([], party)
                    history.run(AttackCommand(current_enemy, target))
            battle.transition(BattleState.RESOLUTION)

        elif battle.state == BattleState.RESOLUTION:
            if all(not p.is_alive for p in party):
                battle.transition(BattleState.DEFEAT)
            elif all(not e.is_alive for e in enemies):
                battle.transition(BattleState.VICTORY)
            else:
                battle.transition(BattleState.PLAYER_TURN)
        
        print(f"Party: {[f'{p.name} (HP: {p.health}, ATK: {p.attack_power})' for p in party]}")
        for enemy in enemies:
            print(f"Enemy: {enemy.name} (HP: {enemy.health}, ATK: {enemy.attack_power})")

    print("\nVICTORY!" if battle.state == BattleState.VICTORY else "\nDEFEAT...")
    api.save()
    print(f"Game saved. Achievements: {tracker.unlocked}")


if __name__ == "__main__":
    main()