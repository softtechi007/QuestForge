from domain.exceptions import QuestForgeError
from domain.items import HealthPotion
from infra.save_adapter import JsonFileAdapter
from patterns.command import AttackCommand, CommandHistory, UseItemCommand
from patterns.creational import EnemyBuilder
from patterns.facade import QuestForgeAPI
from patterns.observer import EventBus, CombatLogger, AchievementTracker, GameEvent
from patterns.state import BattleStateMachine, BattleState
from patterns.strategy import AggressiveAI


def build_enemy(name, health, attack):
    enemy = EnemyBuilder(name).with_health(health).with_attack(attack).build()
    enemy.ai_strategy = AggressiveAI()
    return enemy


def attack(history, bus, attacker, target):
    command = AttackCommand(attacker, target)
    try:
        history.run(command)
    except QuestForgeError as e:
        print(f"Action failed: {e}")
        return
    bus.publish(GameEvent("ATTACK", {
        "attacker": attacker.name,
        "target": target.name,
        "damage": command.damage_dealt,
    }))


def main():
    api = QuestForgeAPI(JsonFileAdapter())
    api.new_game([("warrior", "Bram"), ("mage", "Sylla")])
    party = api.manager.party
    for member in party:
        member.inventory.add(HealthPotion())

    enemies = [build_enemy("Orc Chief", 150, 20), build_enemy("Goblin Scout", 50, 10)]

    bus = EventBus()
    bus.subscribe(CombatLogger())
    tracker = AchievementTracker()
    bus.subscribe(tracker)

    history = CommandHistory()
    battle = BattleStateMachine()
    battle.transition(BattleState.PLAYER_TURN)

    while battle.state not in (BattleState.VICTORY, BattleState.DEFEAT):
        if battle.state == BattleState.PLAYER_TURN:
            print(f"\n--- Round {api.manager.next_turn()} ---")
            for member in party:
                if not member.is_alive:
                    continue
                potions = member.inventory.list_items()
                if member.health < member.max_health * 0.5 and "HealthPotion" in potions:
                    index = potions.index("HealthPotion")
                    history.run(UseItemCommand(member, index, member.inventory, bus))

                target = next((e for e in enemies if e.is_alive), None)
                if target is None:
                    break
                attack(history, bus, member, target)
                if not target.is_alive:
                    bus.publish(GameEvent("ENEMY_DEFEATED", {"name": target.name}))
            battle.transition(BattleState.ENEMY_TURN)

        elif battle.state == BattleState.ENEMY_TURN:
            for enemy in enemies:
                if enemy.is_alive and any(p.is_alive for p in party):
                    target = enemy.ai_strategy.choose_target([], party)
                    attack(history, bus, enemy, target)
            battle.transition(BattleState.RESOLUTION)

        elif battle.state == BattleState.RESOLUTION:
            for c in party + enemies:
                print(f"{c.name}: {c.health}/{c.max_health} HP")
            if all(not p.is_alive for p in party):
                battle.transition(BattleState.DEFEAT)
            elif all(not e.is_alive for e in enemies):
                battle.transition(BattleState.VICTORY)
            else:
                battle.transition(BattleState.PLAYER_TURN)

    print("\nVICTORY!" if battle.state == BattleState.VICTORY else "\nDEFEAT...")
    api.save()
    print(f"Game saved. Achievements: {tracker.unlocked}")


if __name__ == "__main__":
    main()