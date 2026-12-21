from domain.classes import Warrior
from domain.items import HealthPotion
from infra.save_adapter import InMemoryAdapter
from patterns.command import AttackCommand, CommandHistory, UseItemCommand
from patterns.creational import EnemyBuilder
from patterns.decorators import RageBuff, ShieldBuff
from patterns.facade import QuestForgeAPI
from patterns.strategy import AggressiveAI, RandomAI, DefensiveAI


def test_ai_ignores_dead_characters():
    dead, alive = Warrior("Dead"), Warrior("Alive")
    dead.take_damage(999)
    for ai in (AggressiveAI(), RandomAI(), DefensiveAI()):
        assert ai.choose_target([dead], [dead, alive]) is alive


def test_undo_blocked_attack_adds_no_health():
    target = Warrior("T")
    target.take_damage(20)
    target.add_defense(1)
    history = CommandHistory()
    history.run(AttackCommand(Warrior("A"), target))
    history.undo_last()
    assert target.health == 100


def test_use_item_and_undo():
    hero = Warrior("H")
    hero.take_damage(60)
    hero.inventory.add(HealthPotion())
    history = CommandHistory()
    history.run(UseItemCommand(hero, 0, hero.inventory))
    assert hero.health == 85
    history.undo_last()
    assert hero.health == 60
    assert hero.inventory.list_items() == ["HealthPotion"]


def test_buffs_change_the_real_character():
    hero = Warrior("H")
    RageBuff(hero).take_damage(30)
    assert hero.health == 90
    shielded = ShieldBuff(hero)
    shielded.take_damage(30)
    assert shielded.health == 90


def test_enemy_builder_sets_max_health():
    assert EnemyBuilder("Orc").with_health(150).build().max_health == 150


def test_cleric_save_and_load():
    api = QuestForgeAPI(InMemoryAdapter())
    api.new_game([("cleric", "C")])
    api.save()
    api.load()
    assert type(api.manager.party[0]).__name__ == "Cleric"